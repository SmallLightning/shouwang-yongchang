"""Store staged native TGA sequences losslessly; retain readback timestamps for re-encoding."""
import csv
import hashlib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parent
for take in sorted((ROOT / "evidence").glob("v3Film-*")):
    if take.parent.resolve() != (ROOT / "evidence").resolve():
        raise RuntimeError("Unexpected capture directory")
    index = take / "frames.csv"
    if not index.exists():
        continue
    with index.open(encoding="utf-8-sig") as stream:
        rows = list(csv.DictReader(stream))
    names = [f"f{int(row['frame']):05d}.tga" for row in rows]
    archive = take / "native-frames.zip"
    if not any((take / name).exists() for name in names):
        if not archive.exists():
            raise FileNotFoundError(archive)
        continue
    timing = take / "capture-timing.csv"
    if not timing.exists():
        with timing.open("x", encoding="ascii", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["frame","readback_unix_ns"])
            writer.writerows((row["frame"],(take/name).stat().st_mtime_ns) for row,name in zip(rows,names))
    if not archive.exists():
        partial = take / "native-frames.partial"
        with ZipFile(partial, "w", ZIP_DEFLATED, compresslevel=1) as store:
            for name in names:
                store.write(take / name, name)
        partial.replace(archive)
    with ZipFile(archive) as store:
        assert store.namelist()==names
        for name in names:
            source = take / name
            if source.exists():
                if source.resolve().parent != take.resolve():
                    raise RuntimeError(source)
                with source.open("rb") as original, store.open(name) as packed:
                    assert hashlib.file_digest(original,"sha256").digest()==hashlib.file_digest(packed,"sha256").digest(),name
        # Only the verified loose frame copies are removed. Named stills and PCM are retained.
        for name in names:
            source=take / name
            if source.exists():
                source.unlink()
    print(take.name, len(names), archive.stat().st_size)
