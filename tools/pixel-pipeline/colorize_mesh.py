"""يلوّن مجسماً بلا ألوان من صورتين: أمامية وخلفية (إسقاط عمودي)، ويخفّف عدد أوجهه.

  python3 colorize_mesh.py shape.glb front.png back.png out.glb --faces 30000

الأمام = الاتجاه الذي تنظر إليه الشخصية في الصورة الأمامية. الوجه الذي يواجه الكاميرا
يأخذ لون الصورة الأمامية، والذي يدير ظهره يأخذ لون الخلفية، والجوانب خليط بينهما.
النتيجة GLB بألوان على الرؤوس (COLOR_0)، تكفي للعرض بكسلياً بطول ~150 بكسل.
"""
import argparse

import numpy as np
import trimesh
from PIL import Image


def load_mask(path):
    im = np.array(Image.open(path).convert("RGBA"))
    return im[:, :, :3].astype(np.float32), im[:, :, 3] > 0


def sample(img, mask, u, v):
    """u,v في [0,1] (u يمين، v أسفل). يرجع أقرب لون داخل الشخصية."""
    h, w = mask.shape
    x = np.clip((u * (w - 1)).round().astype(int), 0, w - 1)
    y = np.clip((v * (h - 1)).round().astype(int), 0, h - 1)
    col = img[y, x]
    bad = ~mask[y, x]
    if bad.any():  # خارج الصورة: خذ أقرب بكسل داخلها
        ys, xs = np.nonzero(mask)
        for i in np.nonzero(bad)[0]:
            j = np.argmin((xs - x[i]) ** 2 + (ys - y[i]) ** 2)
            col[i] = img[ys[j], xs[j]]
    return col


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("shape"); ap.add_argument("front"); ap.add_argument("back"); ap.add_argument("out")
    ap.add_argument("--faces", type=int, default=30000)
    ap.add_argument("--flip", action="store_true", help="إذا كان المجسم ينظر للاتجاه المعاكس")
    a = ap.parse_args()

    mesh = trimesh.load(a.shape, force="mesh")
    if len(mesh.faces) > a.faces:
        mesh = mesh.simplify_quadric_decimation(face_count=a.faces)

    v = mesh.vertices  # glTF: Y أعلى. الوجه الأمامي نحو +Z (أو -Z مع --flip)
    n = mesh.vertex_normals
    fz = -1.0 if a.flip else 1.0
    lo, hi = v.min(0), v.max(0)
    u = (v[:, 0] - lo[0]) / (hi[0] - lo[0])
    t = 1.0 - (v[:, 1] - lo[1]) / (hi[1] - lo[1])

    fimg, fmask = load_mask(a.front)
    bimg, bmask = load_mask(a.back)
    cf = sample(fimg, fmask, u if fz > 0 else 1 - u, t)
    cb = sample(bimg, bmask, 1 - u if fz > 0 else u, t)  # الخلف مرآة الأمام
    facing = n[:, 2] * fz  # 1 = نحو الكاميرا الأمامية
    wf = np.clip((facing + 0.35) / 0.7, 0, 1)[:, None]
    col = cf * wf + cb * (1 - wf)
    rgba = np.concatenate([col, np.full((len(col), 1), 255)], 1).astype(np.uint8)
    mesh.visual = trimesh.visual.ColorVisuals(mesh, vertex_colors=rgba)
    mesh.export(a.out)
    print(f"faces {len(mesh.faces)}  -> {a.out}")


if __name__ == "__main__":
    main()
