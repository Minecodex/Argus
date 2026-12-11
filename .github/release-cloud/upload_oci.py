import argparse
import hashlib
import ipaddress
import json
import re
import socket
import subprocess
import tarfile
import time
from pathlib import Path
from urllib.parse import urljoin, urlsplit

import requests

ROOT = Path(__file__).resolve().parent
BUILD = json.loads((ROOT / "build.json").read_text(encoding="utf-8"))
BASE = "https://registry-1.docker.io"
AUTH = "https://auth.docker.io/token"
AUTH_PROXY = None
DOCKER_KEY = "https://index.docker.io/v1/"
ACCEPT = ", ".join((
    "application/vnd.oci.image.manifest.v1+json",
    "application/vnd.oci.image.index.v1+json",
    "application/vnd.docker.distribution.manifest.v2+json",
    "application/vnd.docker.distribution.manifest.list.v2+json",
))


def session_for(repository, proxy, mount_from):
    import os
    token = os.environ["ARGUS_V002_DOCKER_TOKEN"]
    assert token
    session = requests.Session()
    session.trust_env = False
    session.headers["Authorization"] = "Bearer " + token
    return session


def check(response, statuses, purpose):
    if response.status_code not in statuses:
        try:
            codes = ",".join(x["code"] for x in response.json().get("errors", []))
        except (ValueError, KeyError, TypeError):
            codes = ""
        raise RuntimeError(f"{purpose}: HTTP {response.status_code} {codes}")


def next_location(repo_path, response):
    result = urljoin(BASE, response.headers["Location"])
    parsed = urlsplit(result)
    assert parsed.scheme == "https" and parsed.netloc in {"registry-1.docker.io", "registry.hub.docker.com", "index.docker.io"}
    assert parsed.path.startswith(repo_path.removeprefix(BASE) + "/blobs/uploads/")
    return result


def blob_member(digest):
    assert re.fullmatch(r"sha256:[0-9a-f]{64}", digest)
    return "blobs/sha256/" + digest[7:]


def upload_blob(session, repo_path, archive, desc, chunk_size, log_name, mount_from):
    digest = desc["digest"]
    path = f"{repo_path}/blobs/{digest}"
    response = session.head(path, timeout=(12, 25), allow_redirects=False)
    if response.status_code in {200, 307}:
        return
    check(response, {404}, "check existing blob")
    mount = {"mount": digest, "from": mount_from[0]} if mount_from else None
    response = session.post(f"{repo_path}/blobs/uploads/", params=mount, data=b"", timeout=(12, 25), allow_redirects=False)
    if response.status_code == 201:
        return
    check(response, {202}, "open layer upload")
    print(f"{log_name}: opened layer {digest[:19]} ({desc['size']} bytes)", flush=True)
    location = next_location(repo_path, response)
    with archive.extractfile(blob_member(digest)) as stream:
        offset = 0
        next_progress = 0
        while offset < desc["size"]:
            buffer = stream.read(chunk_size)
            assert buffer
            end = offset + len(buffer) - 1
            for attempt in range(1, 5):
                try:
                    response = session.patch(location, data=buffer,
                                             headers={"Content-Type": "application/octet-stream", "Content-Range": f"{offset}-{end}"},
                                             timeout=(12, 45), allow_redirects=False)
                    break
                except requests.exceptions.Timeout:
                    if attempt == 4:
                        raise
                    status = session.get(location, timeout=(12, 25), allow_redirects=False)
                    check(status, {204}, "recover upload offset")
                    location = next_location(repo_path, status)
                    reported = int(status.headers.get("Range", "0-0").split("-")[-1])
                    if reported == end:
                        response = status
                        break
                    assert reported == max(0, offset - 1), "unexpected upload offset"
            check(response, {202, 204}, f"upload layer at {offset}")
            location = next_location(repo_path, response)
            offset += len(buffer)
            if offset >= next_progress:
                print(f"{log_name}: {digest[:19]} {offset}/{desc['size']}", flush=True)
                next_progress = offset + 16 * 2**20
    response = session.put(
        location,
        params={"digest": digest},
        headers={"Content-Type": "application/octet-stream"},
        data=b"",
        timeout=(12, 35),
        allow_redirects=False,
    )
    check(response, {201}, "commit layer digest")
    assert response.headers.get("Docker-Content-Digest") == digest


def upload_image(args, name):
    repository = BUILD["registry"].removeprefix("docker.io/") + "/" + name
    repo_path = f"{BASE}/v2/{repository}"
    with tarfile.open(ROOT / "oci" / f"{name}.tar") as archive:
        index = json.load(archive.extractfile("index.json"))
        assert len(index["manifests"]) == 1
        info = index["manifests"][0]
        raw_manifest = archive.extractfile(blob_member(info["digest"])).read()
        assert "sha256:" + hashlib.sha256(raw_manifest).hexdigest() == info["digest"]
        manifest = json.loads(raw_manifest)
        config_blob = json.load(archive.extractfile(blob_member(manifest["config"]["digest"])))
        assert config_blob["config"]["Labels"]["org.opencontainers.image.revision"] == BUILD["commit"]
        assert config_blob["config"]["Labels"]["org.opencontainers.image.version"] == BUILD["tag"]
        assert config_blob["os"] + "/" + config_blob["architecture"] == BUILD["platform"]
        with session_for(repository, args.proxy, args.mount_from) as session:
            if args.probe:
                desc = max(manifest["layers"], key=lambda part: part["size"])
                print(f"Checking layer {desc['digest']}", flush=True)
                upload_blob(session, repo_path, archive, desc, args.chunk, name, args.mount_from)
                print("Layer committed", flush=True)
                return
            target = f"{repo_path}/manifests/{BUILD['tag']}"
            response = session.get(target, headers={"Accept": ACCEPT}, timeout=(12, 25))
            check(response, {200, 404}, "check existing release tag")
            if response.status_code == 200:
                assert "sha256:" + hashlib.sha256(response.content).hexdigest() == info["digest"], f"{name}: existing tag points to a different image"
            else:
                for desc in (manifest["config"], *manifest["layers"]):
                    upload_blob(session, repo_path, archive, desc, args.chunk, name, args.mount_from)
                response = session.put(target, data=raw_manifest, headers={"Content-Type": info["mediaType"]}, timeout=(12, 35))
                check(response, {201}, "publish manifest")
                assert response.headers.get("Docker-Content-Digest") == info["digest"]
    (ROOT / "logs" / f"push-{name}.log").write_text(f"{BUILD['tag']}: digest: {info['digest']}\n", encoding="utf-8")
    print(f"{name} published {info['digest']}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("images", nargs="+")
    parser.add_argument("--proxy")
    parser.add_argument("--auth-proxy")
    parser.add_argument("--endpoint", default="registry-1.docker.io", choices=["registry-1.docker.io", "registry.hub.docker.com", "index.docker.io"])
    parser.add_argument("--host-ip")
    parser.add_argument("--mount-from", action="append", default=[])
    parser.add_argument("--chunk", type=int, default=1024*1024)
    parser.add_argument("--probe", action="store_true")
    args = parser.parse_args()
    BASE = f"https://{args.endpoint}"
    AUTH_PROXY = args.auth_proxy
    if args.host_ip:
        ip = ipaddress.ip_address(args.host_ip)
        assert ip.is_global
        original_dns = socket.getaddrinfo
        def resolve(host, *params, **kwargs):
            return original_dns(str(ip) if host == args.endpoint else host, *params, **kwargs)
        socket.getaddrinfo = resolve
    for name in args.images:
        try:
            upload_image(args, name)
        except requests.exceptions.RequestException as exc:
            raise SystemExit(f"{name}: transport {type(exc).__name__}")

