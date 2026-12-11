#!/usr/bin/env python3
"""Initialize a clean timestamped task workspace for kyrie-cinema-25d."""
from __future__ import annotations
import argparse
import json
import shutil
from datetime import datetime
from pathlib import Path
import numpy as np
from PIL import Image

SUPPORTED_RATIOS = {
    "1:1": 1.0,
    "2:3": 2 / 3,
    "3:2": 3 / 2,
    "3:4": 3 / 4,
    "4:3": 4 / 3,
    "9:16": 9 / 16,
    "16:9": 16 / 9,
}


def nearest_aspect_ratio(w: int, h: int) -> str:
    r = w / h
    return min(SUPPORTED_RATIOS, key=lambda k: abs(SUPPORTED_RATIOS[k] - r))


def detect_and_crop_solid_border(im: Image.Image):
    rgb = im.convert("RGB")
    arr = np.asarray(rgb, dtype=np.int16)
    h, w, _ = arr.shape
    corners = np.array([arr[3, 3], arr[3, w - 4], arr[h - 4, 3], arr[h - 4, w - 4]])
    if np.abs(corners - corners[0]).max() > 14:
        return rgb, False, (0, 0, w, h)
    bg = corners.mean(axis=0)
    edges = [
        (np.abs(arr[:2, :, :] - bg).max(axis=2) <= 16).mean(),
        (np.abs(arr[-2:, :, :] - bg).max(axis=2) <= 16).mean(),
        (np.abs(arr[:, :2, :] - bg).max(axis=2) <= 16).mean(),
        (np.abs(arr[:, -2:, :] - bg).max(axis=2) <= 16).mean(),
    ]
    if min(edges) < 0.94:
        return rgb, False, (0, 0, w, h)
    mask = np.abs(arr - bg).max(axis=2) > 18
    ys = np.where(mask.any(axis=1))[0]
    xs = np.where(mask.any(axis=0))[0]
    if len(ys) == 0 or len(xs) == 0:
        return rgb, False, (0, 0, w, h)
    y0, y1 = max(0, int(ys[0]) + 2), min(h, int(ys[-1]) - 1)
    x0, x1 = max(0, int(xs[0]) + 2), min(w, int(xs[-1]) - 1)
    if (x1 - x0) < w * 0.6 or (y1 - y0) < h * 0.6:
        return rgb, False, (0, 0, w, h)
    if (x0 < w * 0.015 and (w - x1) < w * 0.015) and (y0 < h * 0.015 and (h - y1) < h * 0.015):
        return rgb, False, (0, 0, w, h)
    return rgb.crop((x0, y0, x1, y1)), True, (x0, y0, x1, y1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True)
    ap.add_argument("--base-dir", default="./cinema25d/tasks")
    ap.add_argument("--name", default=None, help="Optional folder name (defaults to YYYYMMDD_HHMMSS)")
    args = ap.parse_args()

    src = Path(args.image).expanduser().resolve()
    if not src.is_file():
        raise FileNotFoundError(src)
    stamp = args.name or datetime.now().strftime("%Y%m%d_%H%M%S")
    task_dir = (Path(args.base_dir).expanduser() / stamp).resolve()
    for sub in ("layers", "qa", "output"):
        (task_dir / sub).mkdir(parents=True, exist_ok=True)

    raw_dst = task_dir / f"original_raw{src.suffix.lower() or '.png'}"
    shutil.copy2(src, raw_dst)

    im = Image.open(src)
    cleaned, was_cropped, crop_box = detect_and_crop_solid_border(im)
    clean_dst = task_dir / "original_clean.png"
    cleaned.save(clean_dst)

    meta = {
        "name": stamp,
        "task_dir": str(task_dir),
        "raw_image": str(raw_dst),
        "clean_image": str(clean_dst),
        "original_size": list(im.size),
        "cropped_size": list(cleaned.size),
        "border_cropped": was_cropped,
        "crop_box": list(crop_box),
        "aspect_ratio": nearest_aspect_ratio(*cleaned.size),
    }
    (task_dir / "task_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(meta, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
