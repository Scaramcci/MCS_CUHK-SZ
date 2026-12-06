"""Cache exact public Linux/Python-3.12 wheels and verify PyPI SHA-256."""
import concurrent.futures
import hashlib
import json
from pathlib import Path
import re
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "local_artifacts/wheels"
OUT.mkdir(parents=True, exist_ok=True)


def metadata(name, version):
    with urllib.request.urlopen(f"https://pypi.org/pypi/{name}/{version}/json", timeout=60) as r:
        return json.load(r)


def fetch(item):
    name, version = item
    meta = metadata(name, version)
    candidates = [f for f in meta["urls"] if f["filename"].endswith(".whl")
                  and "x86_64" in f["filename"] and "manylinux" in f["filename"]
                  and ("py3-none" in f["filename"] or "cp312-cp312" in f["filename"]
                       or "cp38-abi3" in f["filename"])]
    if len(candidates) != 1:
        raise ValueError((name, version, [f["filename"] for f in candidates]))
    entry = candidates[0]
    path = OUT / entry["filename"]
    if not path.exists():
        partial = path.with_suffix(".partial")
        h = hashlib.sha256()
        with urllib.request.urlopen(entry["url"], timeout=180) as r, partial.open("wb") as target:
            while chunk := r.read(4 * 1024 * 1024):
                h.update(chunk)
                target.write(chunk)
        if h.hexdigest() != entry["digests"]["sha256"]:
            raise ValueError(f"SHA-256 mismatch for {path.name}")
        partial.rename(path)
    else:
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != entry["digests"]["sha256"]:
                raise ValueError(f"SHA-256 mismatch for {path.name}")
    print(f"Verified {path.name}", flush=True)
    return {"filename": path.name, "sha256": entry["digests"]["sha256"], "url": entry["url"]}


if __name__ == "__main__":
    packages = {("torch", "2.9.1"), ("torch", "2.9.0"), ("vllm", "0.12.0")}
    for version in ("2.9.0", "2.9.1"):
        for requirement in metadata("torch", version)["info"]["requires_dist"]:
            match = re.match(r"(nvidia-[\w-]+)==([\w.]+)", requirement)
            if match:
                packages.add(match.groups())
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        records = list(pool.map(fetch, sorted(packages)))
    (OUT / "manifest.json").write_text(json.dumps(records, indent=2) + "\n")
