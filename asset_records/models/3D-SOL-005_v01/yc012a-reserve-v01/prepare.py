import hashlib
import json
import shutil
import sys
from pathlib import Path

previous, stage, output, official = map(Path, sys.argv[1:])
assert stage.resolve().drive.upper() == 'D:'
assert not stage.exists()
record = json.loads(official.read_text(encoding='utf-8'))
checks = record['game_files'] | record['candidate_files']
base = Path('tasks/YC-012A')
for relative, digest in checks.items():
    assert hashlib.sha256((previous / base / relative).read_bytes()).hexdigest() == digest, relative
for relative in checks:
    target = stage / base / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(previous / base / relative, target)
(stage / 'capture').mkdir()
(output / 'INPUTS.json').write_bytes(official.read_bytes())
print(f'{len(checks)} fixed inputs staged and matched')
