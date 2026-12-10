#!/usr/bin/env python3
"""consistency_score.py - numeric consistency check for AI-generated images.

Compares candidate images against reference images:
  * face identity : InsightFace buffalo_l (ArcFace 512-d) cosine similarity
  * style/content : CLIP ViT-B/32 image-image cosine similarity (HF transformers)
  * palette       : mean distance (Lab) between k-means dominant colours (numpy/cv2 only)

Usage:
  python3 consistency_score.py --refs ref1.png ref2.png --cands c1.png c2.png [--json out.json]
  python3 consistency_score.py --selftest

Install: pip install insightface onnxruntime torch transformers opencv-python pillow numpy
Models auto-download on first run (insightface buffalo_l from GitHub releases, CLIP from HF).

Heuristic thresholds (starting points, calibrate on your own character; see research/08):
  ArcFace cosine (same person, different pose/light): >=0.50 pass, 0.35-0.50 review, <0.35 fail
  CLIP image-image cosine (same style/scene family): >=0.80 pass, 0.65-0.80 review, <0.65 fail
  Palette deltaE76 between dominant colours: <=15 pass, 15-25 review, >25 fail
"""
import argparse, json, sys
import numpy as np
from PIL import Image

FACE_PASS, FACE_REVIEW = 0.50, 0.35
CLIP_PASS, CLIP_REVIEW = 0.80, 0.65
PAL_PASS, PAL_REVIEW = 15.0, 25.0

_face_app = None
_clip = None


def _load_face():
    global _face_app
    if _face_app is None:
        from insightface.app import FaceAnalysis
        _face_app = FaceAnalysis(name="buffalo_l", providers=["CPUExecutionProvider"])
        _face_app.prepare(ctx_id=-1, det_size=(640, 640))
    return _face_app


def face_embedding(path):
    """Largest face's L2-normalised ArcFace embedding, or None if no face found."""
    import cv2
    img = cv2.imread(path)
    if img is None:
        raise FileNotFoundError(path)
    faces = _load_face().get(img)
    if not faces:
        return None
    f = max(faces, key=lambda x: (x.bbox[2] - x.bbox[0]) * (x.bbox[3] - x.bbox[1]))
    e = f.normed_embedding
    return e / np.linalg.norm(e)


def _load_clip():
    global _clip
    if _clip is None:
        import torch
        from transformers import CLIPModel, CLIPProcessor
        name = "openai/clip-vit-base-patch32"
        _clip = (CLIPModel.from_pretrained(name).eval(), CLIPProcessor.from_pretrained(name), torch)
    return _clip


def clip_embedding(path):
    model, proc, torch = _load_clip()
    inp = proc(images=Image.open(path).convert("RGB"), return_tensors="pt")
    with torch.no_grad():
        out = model.get_image_features(**inp)
    if not hasattr(out, "shape"):  # newer transformers may return a ModelOutput
        out = getattr(out, "pooler_output", out[0])
    v = out[0].numpy()
    return v / np.linalg.norm(v)


def dominant_lab(path, k=5):
    import cv2
    im = cv2.imread(path)
    im = cv2.resize(im, (128, 128), interpolation=cv2.INTER_AREA)
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).reshape(-1, 3).astype(np.float32)
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
    _, labels, centers = cv2.kmeans(lab, k, None, crit, 3, cv2.KMEANS_PP_CENTERS)
    w = np.bincount(labels.flatten(), minlength=k) / len(labels)
    # OpenCV 8-bit Lab -> real Lab
    centers = centers * np.array([100 / 255, 1, 1]) - np.array([0, 128, 128])
    return centers, w


def palette_distance(a, b):
    """Weighted mean nearest-colour deltaE76 from palette a to b and back (symmetric)."""
    ca, wa = dominant_lab(a)
    cb, wb = dominant_lab(b)
    d = np.linalg.norm(ca[:, None, :] - cb[None, :, :], axis=2)
    return float(0.5 * (np.sum(wa * d.min(1)) + np.sum(wb * d.min(0))))


def verdict(v, pass_t, review_t, higher_better=True):
    if v is None:
        return "n/a"
    if higher_better:
        return "pass" if v >= pass_t else ("review" if v >= review_t else "fail")
    return "pass" if v <= pass_t else ("review" if v <= review_t else "fail")


def score(refs, cands, use_face=True, use_clip=True):
    ref_face = [face_embedding(r) for r in refs] if use_face else []
    ref_face = [e for e in ref_face if e is not None]
    ref_clip = [clip_embedding(r) for r in refs] if use_clip else []
    rows = []
    for c in cands:
        row = {"image": c}
        if use_face:
            e = face_embedding(c)
            if e is None or not ref_face:
                row["face_cos"] = None
            else:
                sims = [float(e @ r) for r in ref_face]
                row["face_cos"] = max(sims)       # best match
                row["face_cos_mean"] = float(np.mean(sims))
            row["face_verdict"] = verdict(row["face_cos"], FACE_PASS, FACE_REVIEW)
        if use_clip:
            e = clip_embedding(c)
            sims = [float(e @ r) for r in ref_clip]
            row["clip_cos"] = float(np.mean(sims))
            row["clip_verdict"] = verdict(row["clip_cos"], CLIP_PASS, CLIP_REVIEW)
        row["palette_de"] = float(np.mean([palette_distance(c, r) for r in refs]))
        row["palette_verdict"] = verdict(row["palette_de"], PAL_PASS, PAL_REVIEW, higher_better=False)
        rows.append(row)
    return rows


def selftest():
    """Build test images from scikit-image's astronaut portrait (face) + transformed variants."""
    import tempfile, os
    import skimage.data as sd
    import cv2
    d = tempfile.mkdtemp()
    base = Image.fromarray(sd.astronaut())
    p_ref = os.path.join(d, "ref.png"); base.save(p_ref)
    # same person: crop+rescale+brightness shift (different framing/light)
    same = base.crop((80, 0, 420, 360)).resize((512, 512))
    arr = np.clip(np.asarray(same).astype(np.float32) * 1.15 + 10, 0, 255).astype(np.uint8)
    p_same = os.path.join(d, "same.png"); Image.fromarray(arr).save(p_same)
    # different content: a coffee photo (no face)
    p_other = os.path.join(d, "other.png"); Image.fromarray(sd.coffee()).save(p_other)
    # different colourway of same image
    inv = np.asarray(base)[:, :, ::-1]
    p_color = os.path.join(d, "recolor.png"); Image.fromarray(np.ascontiguousarray(inv)).save(p_color)
    rows = score([p_ref], [p_same, p_other, p_color])
    for r in rows:
        print(json.dumps(r, indent=1))
    by = {os.path.basename(r["image"]): r for r in rows}
    ok = (by["same.png"]["face_cos"] is not None and by["same.png"]["face_cos"] > 0.5
          and by["other.png"]["face_cos"] is None
          and by["same.png"]["clip_cos"] > by["other.png"]["clip_cos"]
          and by["same.png"]["palette_de"] < by["recolor.png"]["palette_de"])
    print("SELFTEST", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--refs", nargs="+")
    ap.add_argument("--cands", nargs="+")
    ap.add_argument("--json")
    ap.add_argument("--no-face", action="store_true")
    ap.add_argument("--no-clip", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(selftest())
    if not a.refs or not a.cands:
        ap.error("--refs and --cands required")
    rows = score(a.refs, a.cands, not a.no_face, not a.no_clip)
    out = json.dumps(rows, indent=2)
    print(out)
    if a.json:
        open(a.json, "w").write(out)


if __name__ == "__main__":
    main()
