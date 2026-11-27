"""Tiny Modrinth API helper (stdlib only)."""
import json
import urllib.parse
import urllib.request

API = "https://api.modrinth.com/v2"
UA = "PenguinClient-packbuilder/1.0 (modpack build script)"


def get_json(path, **params):
    q = {k: (json.dumps(v) if isinstance(v, (list, dict)) else v) for k, v in params.items()}
    url = f"{API}{path}" + (("?" + urllib.parse.urlencode(q)) if q else "")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def best_version(project, mc, loader="fabric"):
    """Newest release (else beta/alpha) of `project` for `mc` + `loader`, or None."""
    try:
        versions = get_json(f"/project/{project}/version", game_versions=[mc], loaders=[loader])
    except Exception:
        return None
    if not versions:
        return None
    rank = {"release": 0, "beta": 1, "alpha": 2}
    versions.sort(key=lambda v: (rank.get(v["version_type"], 3), _neg(v["date_published"])))
    return versions[0]


def _neg(s):
    # newest first inside a rank: invert the ISO timestamp lexicographically
    return "".join(chr(0x10FFFF - ord(c)) for c in s)


def find_slug(name, mc, loader="fabric"):
    """Fallback when a slug is wrong: search by title with the right version/loader facets."""
    try:
        res = get_json("/search", query=name, limit=5,
                       facets=[[f"versions:{mc}"], [f"categories:{loader}"], ["project_type:mod"]])
    except Exception:
        return None
    for hit in res.get("hits", []):
        if hit["title"].lower() == name.lower():
            return hit["slug"]
    return res["hits"][0]["slug"] if res.get("hits") else None


def primary_file(version):
    files = version["files"]
    return next((f for f in files if f.get("primary")), files[0])
