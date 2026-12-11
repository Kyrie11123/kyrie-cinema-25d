#!/usr/bin/env python3
"""Verify native RGBA alpha layers, premultiplied recomposite accuracy, and generate visual QA contact sheet."""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw


def natural_layer_key(path: Path) -> tuple[int, str]:
    m = re.search(r"(\d+)", path.stem)
    return (int(m.group(1)) if m else 999, path.name.lower())


def make_checkerboard(w: int, h: int, cell: int = 12) -> Image.Image:
    y, x = np.indices((h, w))
    b = ((x // cell) + (y // cell)) % 2
    dark = np.array([22, 26, 38], dtype=np.uint8)
    light = np.array([38, 44, 62], dtype=np.uint8)
    return Image.fromarray(np.where(b[..., None] == 0, dark, light), mode="RGB").convert("RGBA")


def resize_rgba_premul(im: Image.Image, size: tuple[int, int]) -> Image.Image:
    if im.size == size:
        return im.convert("RGBA")
    arr = np.asarray(im.convert("RGBA"), dtype=np.float32)
    a = arr[..., 3:4] / 255.0
    pre = np.concatenate([arr[..., :3] * a, arr[..., 3:4]], axis=-1)
    r_im = Image.fromarray(np.clip(np.round(pre), 0, 255).astype(np.uint8), "RGBA").resize(size, Image.Resampling.LANCZOS)
    r = np.asarray(r_im, dtype=np.float32)
    ra = r[..., 3:4] / 255.0
    rgb = np.where(ra > 1e-4, r[..., :3] / np.maximum(ra, 1e-4), 0.0)
    out = np.concatenate([np.clip(np.round(rgb), 0, 255), np.clip(np.round(r[..., 3:4]), 0, 255)], axis=-1).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task-dir", required=True)
    args = ap.parse_args()

    task_dir = Path(args.task_dir).expanduser().resolve()
    layers_dir = task_dir / "layers"
    qa_dir = task_dir / "qa"
    qa_dir.mkdir(parents=True, exist_ok=True)

    exts = {".png", ".webp", ".jpg", ".jpeg"}
    files = sorted([p for p in layers_dir.iterdir() if p.is_file() and p.suffix.lower() in exts], key=natural_layer_key)
    if not files:
        raise SystemExit(f"No layers found in {layers_dir}")

    report = []
    imgs = []
    base_size = None
    for idx, f in enumerate(files):
        im = Image.open(f)
        arr = np.asarray(im)
        if base_size is None:
            base_size = im.size
        has_alpha = im.mode in ("RGBA", "LA")
        alpha0_pct = float((arr[..., -1] == 0).mean() * 100.0) if has_alpha else 0.0
        semi_pct = float(((arr[..., -1] > 0) & (arr[..., -1] < 255)).mean() * 100.0) if has_alpha else 0.0
        warn = None
        if idx > 0 and (not has_alpha or alpha0_pct < 2.0):
            warn = "Layer lacks real RGBA transparency! Re-extract cleanly."
        report.append({
            "file": f.name, "size": list(im.size), "mode": im.mode,
            "alpha0_pct": round(alpha0_pct, 2), "semi_pct": round(semi_pct, 2), "warning": warn,
        })
        imgs.append(resize_rgba_premul(im, base_size))

    comp = imgs[0].copy()
    for lay in imgs[1:]:
        comp = Image.alpha_composite(comp, lay)
    comp.convert("RGB").save(qa_dir / "recomposited.png")

    aspect = base_size[0] / base_size[1]
    ch = 600
    cw = max(240, int(round(ch * aspect)))
    pad, hdr = 18, 46
    panels = imgs + [comp]
    sheet = Image.new("RGB", (pad + len(panels) * (cw + pad), pad + hdr + ch + pad), (12, 15, 24))
    draw = ImageDraw.Draw(sheet)
    chk = make_checkerboard(cw, ch, cell=12)

    for i, im in enumerate(panels):
        thumb = resize_rgba_premul(im, (cw, ch))
        shown = Image.alpha_composite(chk.copy(), thumb).convert("RGB") if 0 < i < len(imgs) else thumb.convert("RGB")
        x, y = pad + i * (cw + pad), pad + hdr
        sheet.paste(shown, (x, y))
        is_comp = (i == len(imgs))
        draw.rectangle([x - 2, y - 2, x + cw + 1, y + ch + 1], outline=(245, 200, 75) if is_comp else (70, 84, 114), width=2)
        title = "Re-Composited" if is_comp else f"{files[i].stem} ({report[i]['mode']} · {report[i]['alpha0_pct']:.0f}%α0)"
        draw.text((x + 4, pad + 14), title, fill=(235, 242, 255))

    sheet_path = qa_dir / "qa_layers_composite.png"
    sheet.save(sheet_path)
    out = {"ok": all(r["warning"] is None for r in report), "base_size": list(base_size), "layers": report, "qa_sheet": str(sheet_path)}
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
