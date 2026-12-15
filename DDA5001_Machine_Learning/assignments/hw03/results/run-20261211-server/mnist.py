import hashlib
import json
import sys
import urllib.request
from pathlib import Path

root = Path("src/p3/data/mnist/MNIST/raw")
root.mkdir(parents=True, exist_ok=True)
expected = json.loads(Path("original-inputs.json").read_text())
for path, record in expected.items():
    target = Path(path)
    if target.parent != root or target.suffix != ".gz":
        continue
    if not target.exists():
        url = "https://ossci-datasets.s3.amazonaws.com/mnist/" + target.name
        temporary = target.with_suffix(".partial")
        with urllib.request.urlopen(url, timeout=25) as response:
            temporary.write_bytes(response.read())
        assert hashlib.sha256(temporary.read_bytes()).hexdigest() == record["sha256"], target.name
        temporary.replace(target)
    assert hashlib.sha256(target.read_bytes()).hexdigest() == record["sha256"], target.name
    print(target.name, record["sha256"], flush=True)
if "--download-only" in sys.argv:
    sys.exit()

import numpy as np
from torchvision.datasets import MNIST
sys.path.insert(0, str(Path("src/p3").resolve()))
import p3

train = MNIST(str(p3.DATA_ROOT), train=True, download=True)
test = MNIST(str(p3.DATA_ROOT), train=False, download=True)
indices = p3.make_splits(train.targets.numpy(), test.targets.numpy())
hashes = {name: hashlib.sha256(rows.tobytes()).hexdigest() for name, rows in indices.items()}
assert hashes == json.loads(Path("original-p3.json").read_text())["split_sha256"]
p3.SPLIT_FILE.parent.mkdir(parents=True, exist_ok=True)
np.savez(p3.SPLIT_FILE, **indices)
digest = hashlib.sha256(p3.SPLIT_FILE.read_bytes()).hexdigest()
print(json.dumps({"split_sha256": hashes, "npz_sha256": digest,
    "matches_teacher_npz": digest == expected["src/p3/data/p3/mnist_split_indices.npz"]["sha256"]}, indent=2))
