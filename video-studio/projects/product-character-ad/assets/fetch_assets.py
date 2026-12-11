"""Fetch the CC0 Poly Haven assets this project uses (textures 2k, models glTF).
Re-runnable: skips files whose md5 already matches. Usage: python3 fetch_assets.py"""
import hashlib, json, os, sys, urllib.request

UA = {"User-Agent": "video-studio-asset-fetch/1.0"}

ROOT = os.path.dirname(os.path.abspath(__file__))
TEXTURES = ["oak_veneer_01", "white_plaster_02", "plastered_wall_04", "terrazzo_tiles", "american_walnut_veneer", "natural_walnut_veneer", "teak_veneer", "white_oak_veneer", "painted_plaster_wall"]
MODELS = {"potted_plant_02": "2k", "ceramic_vase_03": "1k", "ceramic_pot": "1k"}


FONTS = {}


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
