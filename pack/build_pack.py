#!/usr/bin/env python3
"""Builds PenguinClient.mrpack (Modrinth modpack format) from pack/mods.json + the compiled Penguin mod jar.

    python pack/build_pack.py --jar mod/build/libs/PenguinClient-1.0.0.jar [--out PenguinClient.mrpack]

For every mod it asks Modrinth for the newest Fabric build for the pack's Minecraft version, records the download
URL + sha1/sha512, and recursively adds required dependencies. Optional mods with no matching build are skipped and
listed in the report. The Penguin jar itself is placed in overrides/mods/.
"""
import argparse
import json
import sys
import urllib.request
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import modrinth as mr  # noqa: E402

PACK_NAME = "Penguin Client"
PACK_VERSION = "1.0.0"


def latest_loader():
    req = urllib.request.Request("https://meta.fabricmc.net/v2/versions/loader",
                                 headers={"User-Agent": mr.UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        loaders = json.load(r)
    return next(l["version"] for l in loaders if l.get("stable"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jar", required=True, help="compiled Penguin Client mod jar")
    ap.add_argument("--out", default="PenguinClient.mrpack")
    ap.add_argument("--mods", default=str(Path(__file__).parent / "mods.json"))
    args = ap.parse_args()

    cfg = json.loads(Path(args.mods).read_text())
    mc, loader = cfg["minecraft"], cfg["loader"]

    chosen = {}      # project_id -> (title, version)
    skipped, failed = [], []

    def title_of(project):
        try:
            return mr.get_json(f"/project/{project}")["title"]
        except Exception:
            return str(project)

    def add(project, label, required, via=None):
        v = mr.best_version(project, mc, loader)
        if v is None:
            if via:
                # A dependency with no matching build: skip it (many are optional/bundled/other-loader) and report it.
                skipped.append(f"{title_of(project)} (dependency of {via}) - no {mc} Fabric build")
            elif required:
                failed.append(label)
            else:
                skipped.append(f"{label} - no {mc} Fabric build")
            return
        pid = v["project_id"]
        if pid in chosen:
            return
        chosen[pid] = (label, v)
        for dep in v.get("dependencies", []):
            if dep.get("dependency_type") == "required" and dep.get("project_id"):
                add(dep["project_id"], title_of(dep["project_id"]), False, via=label)

    for m in cfg["mods"]:
        slug = m["slug"]
        if mr.best_version(slug, mc, loader) is None:
            alt = mr.find_slug(m["name"], mc, loader)
            if alt:
                slug = alt
        add(slug, m["name"], m["required"])

    if failed:
        print("ERROR - no Fabric %s build found for required mods:" % mc, *failed, sep="\n  ", file=sys.stderr)
        sys.exit(1)

    files = []
    for pid, (label, v) in chosen.items():
        f = mr.primary_file(v)
        files.append({
            "path": f"mods/{f['filename']}",
            "hashes": {"sha1": f["hashes"]["sha1"], "sha512": f["hashes"]["sha512"]},
            "env": {"client": "required", "server": "optional"},
            "downloads": [f["url"]],
            "fileSize": f["size"],
        })

    index = {
        "formatVersion": 1,
        "game": "minecraft",
        "versionId": PACK_VERSION,
        "name": PACK_NAME,
        "summary": "Purple/galaxy PvP + performance pack. Press Right Shift in game for the Penguin menu.",
        "files": sorted(files, key=lambda x: x["path"]),
        "dependencies": {"minecraft": mc, "fabric-loader": latest_loader()},
    }

    jar = Path(args.jar)
    if not jar.is_file():
        sys.exit(f"Penguin jar not found: {jar}")

    with zipfile.ZipFile(args.out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("modrinth.index.json", json.dumps(index, indent=2))
        z.write(jar, f"overrides/mods/{jar.name}")

    print(f"\nWrote {args.out}: {len(files)} downloaded mods + {jar.name}")
    for pid, (label, v) in sorted(chosen.items(), key=lambda kv: kv[1][0].lower()):
        print(f"  + {label:32} {v['version_number']}")
    if skipped:
        print("\nSkipped:", *skipped, sep="\n  - ")


if __name__ == "__main__":
    main()
