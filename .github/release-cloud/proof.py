import argparse, hashlib, json, os, pathlib, subprocess, tarfile
parser=argparse.ArgumentParser()
parser.add_argument('archive'); parser.add_argument('output'); parser.add_argument('--compare')
parser.add_argument('--image',default='argus-backend')
args=parser.parse_args()
source='d19de73103698afceab426838eac8489d729dcfd'
def blob(value): return 'blobs/sha256/'+value.removeprefix('sha256:')
with tarfile.open(args.archive) as archive:
    descriptor,=json.load(archive.extractfile('index.json'))['manifests']
    raw=archive.extractfile(blob(descriptor['digest'])).read()
    assert 'sha256:'+hashlib.sha256(raw).hexdigest()==descriptor['digest']
    manifest=json.loads(raw)
    config_raw=archive.extractfile(blob(manifest['config']['digest'])).read()
    assert 'sha256:'+hashlib.sha256(config_raw).hexdigest()==manifest['config']['digest']
    config=json.loads(config_raw)
    assert config['architecture']=='amd64' and config['os']=='linux'
    labels=config['config']['Labels']
    assert labels['org.opencontainers.image.revision']==source
    assert labels['org.opencontainers.image.version']=='v0.0.2-beta'
    checked_binary=False
    for layer in manifest['layers']:
        with archive.extractfile(blob(layer['digest'])) as file:
            assert 'sha256:'+hashlib.file_digest(file,'sha256').hexdigest()==layer['digest']
        if not args.compare and args.image=='argus-backend':
            with tarfile.open(fileobj=archive.extractfile(blob(layer['digest'])),mode='r:*') as payload:
                names={member.name:member for member in payload.getmembers()}
                executable=next((name for name in names if name.lstrip('./')=='usr/local/bin/argusctl'),None)
                if executable:
                    target=pathlib.Path(os.environ['RUNNER_TEMP'])/'backend-cli-smoke'
                    target.write_bytes(payload.extractfile(executable).read()); target.chmod(0o755)
                    version=subprocess.check_output([str(target),'version'],text=True)
                    assert source in version and 'v0.0.2-beta' in version
                    checked_binary=True
    if not args.compare and args.image=='argus-backend': assert checked_binary
with open(args.archive,'rb') as file: sha=hashlib.file_digest(file,'sha256').hexdigest()
result={'image':args.image,'source_commit':source,'tag':'v0.0.2-beta','platform':'linux/amd64','platform_digest':descriptor['digest'],'config_digest':manifest['config']['digest'],'archive_sha256':sha,'binary_smoke':'passed' if args.image=='argus-backend' else 'build_completed'}
if args.compare: assert result==json.load(open(args.compare))
pathlib.Path(args.output).write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
