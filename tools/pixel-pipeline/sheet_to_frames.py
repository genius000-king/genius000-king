"""يحوّل ورقة شخصية من Gemini (شبكة على خلفية بيضاء) إلى أطلس إطارات نظيف للعبة.

لا يقلّص الألوان ولا يعيد "بكسلة" الرسم: يحافظ على جودة Gemini كما هي.
  python3 sheet_to_frames.py sheet.png out.png --rows 4 --cols 4 --height 150

الخطوات: إزالة الأبيض بالملء من حواف كل خلية (فلا يُمسّ الثوب الأبيض داخل الخط
الخارجي)، ثم تنظيف الهالة الفاتحة، ثم محاذاة كل إطار على القدمين ومركز الرأس،
ثم تصغير LANCZOS إلى الطول المطلوب، وحواف شفافية حادة.
"""
import argparse
from collections import deque

import numpy as np
from PIL import Image


def cut_background(cell: np.ndarray, tol: int = 38) -> np.ndarray:
    h, w, _ = cell.shape
    rgb = cell[:, :, :3].astype(int)
    near_white = (np.abs(rgb - 255).max(axis=2) < tol)
    bg = np.zeros((h, w), bool)
    q = deque()
    for x in range(w):
        q.extend([(0, x), (h - 1, x)])
    for y in range(h):
        q.extend([(y, 0), (y, w - 1)])
    while q:
        y, x = q.popleft()
        if 0 <= y < h and 0 <= x < w and not bg[y, x] and near_white[y, x]:
            bg[y, x] = True
            q.extend([(y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)])
    # الهالة: بكسل فاتح باهت ملاصق للخلفية
    light = (rgb.min(axis=2) > 190) & ((rgb.max(axis=2) - rgb.min(axis=2)) < 30)
    for _ in range(2):
        nb = np.zeros_like(bg)
        nb[1:] |= bg[:-1]; nb[:-1] |= bg[1:]; nb[:, 1:] |= bg[:, :-1]; nb[:, :-1] |= bg[:, 1:]
        bg |= nb & light
    out = cell.copy()
    out[:, :, 3] = np.where(bg, 0, 255)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("sheet"); ap.add_argument("out")
    ap.add_argument("--rows", type=int, default=4); ap.add_argument("--cols", type=int, default=4)
    ap.add_argument("--height", type=int, required=True, help="طول الشخصية بالبكسل داخل اللعبة")
    a = ap.parse_args()

    src = np.array(Image.open(a.sheet).convert("RGBA"))
    H, W, _ = src.shape
    ch, cw = H // a.rows, W // a.cols
    frames = []  # (rgba, feet_y, head_cx)
    for r in range(a.rows):
        for c in range(a.cols):
            cell = cut_background(src[r * ch:(r + 1) * ch, c * cw:(c + 1) * cw])
            al = cell[:, :, 3] > 0
            ys, xs = np.nonzero(al)
            top, bot = ys.min(), ys.max()
            head = al[top:top + max(1, (bot - top) // 4)]
            hx = np.nonzero(head)[1].mean()
            frames.append((cell, top, bot, hx))

    body_h = np.median([b - t for _, t, b, _ in frames])
    scale = a.height / body_h
    # إطار موحّد: أعرض نصف وأطول ارتفاع حول نقطة (مركز الرأس، القدمين)
    half = max(max(hx - np.nonzero(f[:, :, 3])[1].min(), np.nonzero(f[:, :, 3])[1].max() - hx)
               for f, _, _, hx in frames)
    up = max(b - t for _, t, b, _ in frames)
    fw = int(np.ceil((2 * half + 4) * scale)); fw += fw % 2
    fh = int(np.ceil((up + 4) * scale))
    atlas = Image.new("RGBA", (fw * a.cols, fh * a.rows), (0, 0, 0, 0))
    for i, (cell, t, b, hx) in enumerate(frames):
        im = Image.fromarray(cell).convert("RGBa")
        im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS).convert("RGBA")
        arr = np.array(im)
        arr[:, :, 3] = np.where(arr[:, :, 3] >= 128, 255, 0)
        im = Image.fromarray(arr)
        x = round(fw / 2 - hx * scale) + (i % a.cols) * fw
        y = round(fh - 2 * scale - b * scale) + (i // a.cols) * fh
        tile = Image.new("RGBA", atlas.size, (0, 0, 0, 0))
        tile.paste(im, (x, y))
        cellbox = ((i % a.cols) * fw, (i // a.cols) * fh, (i % a.cols + 1) * fw, (i // a.cols + 1) * fh)
        clip = Image.new("RGBA", atlas.size, (0, 0, 0, 0))
        clip.paste(tile.crop(cellbox), cellbox[:2])
        atlas = Image.alpha_composite(atlas, clip)
    atlas.save(a.out)
    print(f"frame {fw}x{fh}  scale {scale:.3f}  -> {a.out}")


if __name__ == "__main__":
    main()
