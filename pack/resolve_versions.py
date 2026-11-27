#!/usr/bin/env python3
"""Writes the latest Fabric loader + Fabric API for the pack's Minecraft version into mod/gradle.properties."""
import json
import re
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import modrinth as mr  # noqa: E402

root = Path(__file__).parent.parent
cfg = json.loads((Path(__file__).parent / "mods.json").read_text())
mc = cfg["minecraft"]

api = mr.best_version("fabric-api", mc, "fabric")
if api is None:
    sys.exit(f"No Fabric API build found for Minecraft {mc}")

with urllib.request.urlopen(urllib.request.Request(
        "https://meta.fabricmc.net/v2/versions/loader", headers={"User-Agent": mr.UA}), timeout=30) as r:
    loader = next(l["version"] for l in json.load(r) if l.get("stable"))

props = root / "mod" / "gradle.properties"
text = props.read_text()
text = re.sub(r"^minecraft_version=.*$", f"minecraft_version={mc}", text, flags=re.M)
text = re.sub(r"^loader_version=.*$", f"loader_version={loader}", text, flags=re.M)
text = re.sub(r"^fabric_api_version=.*$", f"fabric_api_version={api['version_number']}", text, flags=re.M)
props.write_text(text)
print(f"minecraft {mc} | loader {loader} | fabric-api {api['version_number']}")
