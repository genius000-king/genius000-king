"""Fetch the CC0 Poly Haven assets this project uses (textures 2k, models glTF).
Re-runnable: skips files whose md5 already matches. Usage: python3 fetch_assets.py"""
import hashlib, json, os, sys, urllib.request

UA = {"User-Agent": "video-studio-asset-fetch/1.0"}

ROOT = os.path.dirname(os.path.abspath(__file__))
TEXTURES = ["large_sandstone_blocks", "old_sandstone_02", "sandy_gravel_02", "cliff_side", "aerial_sand", "sand_01", "rough_wood"]
MODELS = {  # id: resolution
    "namaqualand_boulder_02": "2k", "namaqualand_boulder_04": "1k", "namaqualand_rocks_01": "1k",
    "namaqualand_stones_01": "2k", "sand_rocks_small_01": "1k", "dead_tree_trunk": "1k",
    "wooden_hammer_01": "1k", "jug_01": "1k", "antique_ceramic_vase_01": "1k", "dry_branches_medium_01": "1k",
}


FONTS = {  # OFL, Google Fonts static TTF (gstatic)
    "ReadexPro-500.ttf": "https://fonts.gstatic.com/s/readexpro/v27/SLXnc1bJ7HE5YDoGPuzj_dh8uc7wUy8ZQQyX2KY8TL0kGZN6blTC00Smgg.ttf",
    "ReadexPro-700.ttf": "https://fonts.gstatic.com/s/readexpro/v27/SLXnc1bJ7HE5YDoGPuzj_dh8uc7wUy8ZQQyX2KY8TL0kGZN6blTCBkOmgg.ttf",
    "Alexandria-800.ttf": "https://fonts.gstatic.com/s/alexandria/v6/UMBCrPdDqW66y0Y2usFeQCH18mulUxBvI9p7SabH.ttf",
    "NotoSansEgyptianHieroglyphs.ttf": "https://fonts.gstatic.com/s/notosansegyptianhieroglyphs/v30/vEF42-tODB8RrNDvZSUmRhcQHzx1s7y_F9-j3qSzEcbEYindSQ.ttf",
}


def get_json(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return json.load(r)


def fetch(url, dst, md5=None):
    if os.path.exists(dst) and md5 and hashlib.md5(open(dst, "rb").read()).hexdigest() == md5:
        return
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300) as r, open(dst, "wb") as f:
        f.write(r.read())


def main():
    for t in TEXTURES:
        files = get_json(f"https://api.polyhaven.com/files/{t}")
        for key, kind in (("Diffuse", "diff"), ("nor_gl", "nor_gl"), ("Rough", "rough"), ("arm", "arm"), ("AO", "ao"), ("Displacement", "disp")):
            if key in files and "2k" in files[key]:
                f = files[key]["2k"]["jpg"]
                fetch(f["url"], f"{ROOT}/tex/{t}/{t}/{t}_{kind}_2k.jpg", f.get("md5"))
        print("tex", t)
    for name, url in FONTS.items():
        fetch(url, f"{ROOT}/fonts/{name}")
    print("fonts", len(FONTS))
    for m, res in MODELS.items():
        g = get_json(f"https://api.polyhaven.com/files/{m}")["gltf"][res]["gltf"]
        fetch(g["url"], f"{ROOT}/models/{m}/{m}.gltf", g.get("md5"))
        for rel, f in g.get("include", {}).items():
            fetch(f["url"], f"{ROOT}/models/{m}/{rel}", f.get("md5"))
        print("model", m)


if __name__ == "__main__":
    sys.exit(main())
