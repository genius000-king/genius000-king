#!/usr/bin/env python3
"""Poly Haven asset fetcher (CC0 models, HDRIs, PBR textures) for the studio pipeline.

Usage:
  polyhaven.py search  <type> [query]        # type: models | hdris | textures
  polyhaven.py get     <asset_id> <out_dir> [--res 2k] [--fmt gltf|blend]
  polyhaven.py hdri    <asset_id> <out_dir> [--res 2k]       # .exr/.hdr
  polyhaven.py texture <asset_id> <out_dir> [--res 2k]       # diffuse/rough/normal(gl)/ao/disp

All assets are CC0 (no attribution required). API docs: https://api.polyhaven.com
"""
import json
import os
import sys
import urllib.request

API = "https://api.polyhaven.com"
UA = {"User-Agent": "studio-pipeline/1.0"}


def _get(url, tries=5):
    import time
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(2 ** i)


def _json(path):
    return json.loads(_get(API + path))


def _download(url, dest):
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return dest
    data = _get(url)
    with open(dest, "wb") as f:
        f.write(data)
    return dest


def search(kind, query=""):
    assets = _json(f"/assets?type={kind}")
    q = query.lower()
    out = []
    for aid, meta in assets.items():
        hay = " ".join([aid, meta.get("name", "")] + meta.get("tags", []) + meta.get("categories", [])).lower()
        if not q or all(w in hay for w in q.split()):
            out.append((aid, meta.get("name", ""), ",".join(meta.get("categories", [])[:4])))
    return out


def get_model(aid, out_dir, res="2k", fmt="gltf"):
    """Some assets ship only some formats/resolutions -> fall back gracefully (gltf -> blend -> fbx)."""
    files = _json(f"/files/{aid}")
    for f in [fmt] + [x for x in ("gltf", "blend", "fbx") if x != fmt]:
        if f in files:
            fmt = f
            break
    else:
        raise KeyError(f"{aid}: no gltf/blend/fbx files")
    if res not in files[fmt]:
        res = sorted(files[fmt], key=lambda r: abs(int(r[:-1]) - int(res[:-1])))[0]
    entry = files[fmt][res][fmt]
    main = os.path.join(out_dir, aid, os.path.basename(entry["url"]))
    _download(entry["url"], main)
    # gltf/blend reference sidecar textures via "include"
    for rel, inc in entry.get("include", {}).items():
        _download(inc["url"], os.path.join(out_dir, aid, rel))
    return main


def get_hdri(aid, out_dir, res="2k"):
    files = _json(f"/files/{aid}")["hdri"][res]
    ext = "exr" if "exr" in files else "hdr"
    url = files[ext]["url"]
    return _download(url, os.path.join(out_dir, os.path.basename(url)))


def get_texture(aid, out_dir, res="2k"):
    files = _json(f"/files/{aid}")
    maps = {"Diffuse": "diffuse", "Rough": "rough", "nor_gl": "normal", "AO": "ao", "Displacement": "disp", "arm": "arm"}
    got = {}
    for key, name in maps.items():
        if key in files and res in files[key]:
            fm = files[key][res]
            ext = "jpg" if "jpg" in fm else ("png" if "png" in fm else list(fm)[0])
            url = fm[ext]["url"]
            got[name] = _download(url, os.path.join(out_dir, aid, os.path.basename(url)))
    return got


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 1
    cmd = argv[1]
    res = argv[argv.index("--res") + 1] if "--res" in argv else "2k"
    fmt = argv[argv.index("--fmt") + 1] if "--fmt" in argv else "gltf"
    if cmd == "search":
        for row in search(argv[2], " ".join(a for a in argv[3:] if not a.startswith("--"))):
            print("\t".join(row))
    elif cmd == "get":
        print(get_model(argv[2], argv[3], res, fmt))
    elif cmd == "hdri":
        print(get_hdri(argv[2], argv[3], res))
    elif cmd == "texture":
        print(json.dumps(get_texture(argv[2], argv[3], res), indent=1))
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
