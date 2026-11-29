"""Build a source-only ZIP and verify unchanged starter files byte for byte."""
from pathlib import Path
import hashlib
import json
import zipfile
from datetime import datetime, timezone

root = Path(__file__).resolve().parents[1]
source = root / 'src'
changed = {'rpc_lib/c/src/rpc_connection.c', 'rpc_lib/c/src/rpc_server_stub.c',
           'rpc_lib/python/rpc_client_stub.py', 'server_app/main.c'}
with zipfile.ZipFile(root / 'requirement/Assignment-5.zip') as original:
    names = [n for n in original.namelist() if not n.endswith('/') and n != 'Assignment-5/README.md']
    assert len(names) == 15, names
    for name in names:
        assert (source / name).is_file(), name
        if name.removeprefix('Assignment-5/') not in changed:
            assert (source / name).read_bytes() == original.read(name), name
stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
output = root / 'submission/226040255_hw5.zip'
output.parent.mkdir(exist_ok=True)
if output.exists():
    history = root / 'results/submission-history' / stamp
    history.mkdir(parents=True)
    (history / output.name).write_bytes(output.read_bytes())
with zipfile.ZipFile(output, 'w', zipfile.ZIP_DEFLATED) as archive:
    for name in sorted(names):
        archive.write(source / name, name)
with zipfile.ZipFile(output) as archive:
    assert archive.testzip() is None
    assert sorted(archive.namelist()) == sorted(names)
    hashes = {name: hashlib.sha256(archive.read(name)).hexdigest() for name in sorted(names)}
manifest = {'executor': '/root', 'created_utc': stamp, 'archive': str(output.relative_to(root)),
            'sha256': hashlib.sha256(output.read_bytes()).hexdigest(), 'files': hashes}
manifest_path = root / 'results' / ('package-' + stamp + '.json')
manifest_path.parent.mkdir(exist_ok=True)
manifest_path.write_text(json.dumps(manifest, indent=2) + '\n')
print(json.dumps({'archive': str(output), 'files': len(names), 'sha256': manifest['sha256'],
                  'manifest': str(manifest_path)}, indent=2))
