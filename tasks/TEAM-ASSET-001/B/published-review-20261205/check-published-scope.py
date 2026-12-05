"""Read B's published Git objects and classify a possible move to the current main."""
from collections import defaultdict
from hashlib import sha256
import io
import json
from pathlib import Path, PurePosixPath
import re
import struct
import subprocess
import sys

from PIL import Image


def main(repo, output):
    main_ref = "941f7d2aff16e2e1220f3275f335c1162150edbf"
    task_ref = "1267dda47ffafc1d818ca4b6ad879ea945aa2d56"

    def git(*arguments):
        return subprocess.check_output(["git", "-C", str(repo), *arguments])

    base, = git("merge-base", main_ref, task_ref).decode().split()
    main_sha, task_sha = git("rev-parse", main_ref, task_ref).decode().split()
    asset_table = git("show", f"{task_sha}:tasks/TEAM-ASSET-001/B/ASSETS.md").decode()
    priority = dict(re.findall(r"\|\s*\[\x60(3D-[A-Z]+-\d+)\x60\].*?\|\s*P(\d)\s*·", asset_table))
    assert len(priority) == 26

    def tree(commit):
        entries = {}
        for record in git("ls-tree", "-r", "-z", commit).split(b"\0"):
            if not record:
                continue
            info, relative = record.split(b"\t", 1)
            mode, kind, oid = info.decode().split()
            entries[PurePosixPath(relative.decode())] = (mode, kind, oid)
        return entries

    old, main_tree, task = [tree(commit) for commit in (base, main_sha, task_sha)]
    touched = sorted(path for path in old.keys() | task.keys() if old.get(path) != task.get(path))
    assert len(touched) == 270 and not any(p in old for p in touched)
    stem = PurePosixPath("asset_records/models")
    docs = PurePosixPath("tasks/TEAM-ASSET-001/B")
    assert all(p.is_relative_to(stem) or p.is_relative_to(docs) for p in touched)
    collisions = [str(p) for p in touched if p in main_tree and main_tree[p] != task[p]]
    reused = [str(p) for p in touched if p in main_tree and main_tree[p] == task[p]]
    assert not collisions and not reused
    combined_hash = git("merge-tree", "--write-tree", main_sha, task_sha).decode().splitlines()[0]
    combined = tree(combined_hash)
    unchanged_main = all(combined.get(path) == entry for path, entry in main_tree.items())
    additions = set(combined) - set(main_tree)
    assert unchanged_main and additions == set(touched)
    assert all(combined[path] == task[path] for path in touched)
    data = {}
    groups = defaultdict(list)
    model_rows = defaultdict(lambda: {"glb": [], "bbmodel": [], "reference_png": []})
    png_count = 0
    for path in touched:
        mode, kind, digest = task[path]
        assert mode == "100644" and kind == "blob"
        data[path] = git("cat-file", "blob", digest)
        if path.is_relative_to(stem):
            asset = path.relative_to(stem).parts[0].split("_", 1)[0]
            assert asset in priority
            groups[asset].append(path)
        else:
            continue
        if path.suffix == ".glb":
            magic, version, size = struct.unpack_from("<4sII", data[path])
            json_length, tag = struct.unpack_from("<I4s", data[path],12)
            assert magic == b"glTF" and version == 2 and size == len(data[path]) and tag == b"JSON", path
            j = json.loads(data[path][20:20+json_length])
            blob = data[path][28+json_length:]
            assert j["scenes"] and j["meshes"]
            assert len(blob) >= j["buffers"][0]["byteLength"]
            for embedded in j.get("images", []):
                assert "bufferView" in embedded and "uri" not in embedded
                view = j["bufferViews"][embedded["bufferView"]]
                offset = view.get("byteOffset",0)
                with Image.open(io.BytesIO(blob[offset:offset+view["byteLength"]])) as img:
                    img.verify()
            model_rows[asset]["glb"].append({"file": str(path), "joints": [len(s["joints"]) for s in j.get("skins", [])],
                                                 "animations": [a["name"] for a in j.get("animations", [])]})
        elif path.suffix == ".bbmodel":
            j = json.loads(data[path])
            assert j.get("meta") and j.get("elements") and j.get("outliner"), path
            model_rows[asset]["bbmodel"].append(str(path))
        elif path.suffix == ".png":
            with Image.open(io.BytesIO(data[path])) as img:
                img.verify()
            png_count += 1
            if path.name.startswith("REFERENCE_"):
                model_rows[asset]["reference_png"].append(str(path))
    checks = 0
    problems = []
    for path, content in data.items():
        if path.name != "SHA256.txt":
            continue
        for line in content.decode("utf-8-sig").splitlines():
            match = re.fullmatch(r"([0-9a-fA-F]{64})\s+\*?(.+)", line.strip())
            if not match:
                if line.strip():
                    problems.append({"manifest": str(path), "line": line})
                continue
            expected, target = match.groups()
            reference = PurePosixPath(target.replace("\\","/"))
            roots = (path.parent, stem / path.relative_to(stem).parts[0])
            resolved = {root / reference for root in roots if root / reference in task}
            if len(resolved) > 1:
                problems.append({"manifest": str(path), "line": line, "status":"ambiguous path"})
                continue
            target = next(iter(resolved), path.parent / reference)
            body = data.get(target)
            if body is None and target in task:
                body = git("cat-file", "blob", task[target][2])
            checks += 1
            if body is None or sha256(body).hexdigest() != expected.lower():
                problems.append({"manifest": str(path), "target": str(target), "status": "missing" if body is None else "mismatch"})
    assets = {}
    for name, level in priority.items():
        rows = groups.get(name, [])
        model = model_rows[name]
        sources = [str(path) for path in rows if path.name == "SOURCE_REFERENCES.md"]
        assets[name] = {"priority": int(level), "remote_files": len(rows), "reference_records": sources,
                        **model, "local_has_report": (repo/stem/f"{name}_v01"/"REPORT.md").is_file()}
    result = {"main": main_sha, "published_b": task_sha, "merge_base": base,
              "published_added_paths": len(touched), "path_collisions_with_main": collisions,
              "verified_combined_tree": combined_hash, "main_files_preserved": len(main_tree),
              "would_reuse_identical_main_paths": reused, "asset_count": len(groups),
              "assets_with_glb": sum(bool(a["glb"]) for a in assets.values()),
              "assets_with_reuse_record_only": sum(bool(a["reference_records"]) and not a["glb"] for a in assets.values()),
              "glb_files": sum(len(a["glb"]) for a in assets.values()),
              "bbmodel_files_including_modules": sum(len(a["bbmodel"]) for a in assets.values()),
              "reference_png": sum(len(a["reference_png"]) for a in assets.values()), "asset_png_files": png_count,
              "manifest_rows_checked": checks, "manifest_issues": problems,
              "assets": assets}
    (output/"PUBLISHED_SCOPE.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({k:v for k,v in result.items() if k!="assets"},indent=2))
    for asset, a in assets.items():
        print(asset, a["priority"], a["remote_files"], len(a["glb"]), len(a["bbmodel"]), a["local_has_report"])


if __name__ == "__main__":
    main(*map(Path,sys.argv[1:]))
