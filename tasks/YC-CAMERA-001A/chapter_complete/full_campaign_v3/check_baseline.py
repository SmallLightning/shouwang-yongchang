"""Verify the read-only campaign inputs against the pre-work snapshot."""
import csv
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
def main():
    with (ROOT / "BASELINE_SHA256.csv").open(encoding="utf8") as stream:
        hashes = dict(csv.reader(stream))
    names = {
        p.relative_to(ROOT.parent).as_posix() for p in ROOT.parent.rglob("*")
        if p.is_file() and not set(p.relative_to(ROOT.parent).parts) & {"_runtime","__pycache__",ROOT.name}
    }
    if names != set(hashes):
        raise RuntimeError(f"Protected paths changed: {names.symmetric_difference(hashes)}")
    for name, expected in hashes.items():
        with (ROOT.parent / name).open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                raise RuntimeError(f"Protected content changed: {name}")
    result = f"PASS {len(hashes)} protected files"
    (ROOT / "baseline-check.txt").write_text(result,encoding="utf8")
    print(result)

if __name__ == "__main__":
    main()
