#!/usr/bin/env python3
"""
Kyrie Cinema 2.5D · v2.0 Universal 3D Mythic Gacha Collector Card Builder (`build_gacha_card.py`)
--------------------------------------------------------------------------------------------------
Turns any 3–6 layer native RGBA decomposition (`layers/L1.png..LN.png`) into a standalone AAA
WebGL 3D Mythic Gacha Collector Card HTML with:
  1. Real WebGL GLSL SAR Thin-Film Iridescence / Hearthstone Gold Foil / Pure Art 3-mode toggle
  2. Physical brushed-gold 3D slab thickness + Break-Frame L3/L4 pop-out + Dynamic 3D Cast Shadow
  3. 4-Beat Monumental Reveal: Hover Tremor -> Inward Vortex -> 3D Tilted Volumetric Shockwave Discs
     + Orbiting Silk Energy Ribbons + 3D Shards -> Heroic Slow-Mo Flip -> Collector Slam + Silk Light Blade
  4. 7-Layer 3D Exploded Inspection Mode (Card Back + 5 Transparent Layers + Gold-Inlay Collector Frame)
  5. Zero-Config Out-of-the-Box Fallbacks:
     - Procedural Museum Song-Lacquer Card Back & 24K Gold-Inlay Frame (when custom assets aren't supplied)
     - Built-in Zero-Copyright Web Audio Oriental Taiko / Gong / Guzheng / Temple Bell Reveal Synth
     - Optional custom 2K Card Back, custom 2K Frame, custom Calligraphy Banner, Reveal Audio & Dual Dialogue
  6. Mobile-Bulletproof Dual Audio + iOS/Android LAN HTTPS Gyroscope + Auto QR Code
"""
from __future__ import annotations

import argparse
import base64
import html as html_lib
import io
import json
import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SCRIPTS_DIR = Path(__file__).resolve().parent


THEMES: dict[str, dict[str, str]] = {
    "gold": {
        "bg_glow": "rgba(232, 168, 48, 0.12)",
        "bg_mid": "#110d06",
        "bg_edge": "#070504",
        "sw_crest": "1.00, 0.98, 0.86",
        "sw_inner": "1.00, 0.78, 0.22",
        "sw_wake": "0.94, 0.54, 0.08",
        "sw_edge1": "0.48, 0.92, 1.00",
        "sw_edge2": "1.00, 0.42, 0.64",
        "ray_low": "0.92, 0.56, 0.08",
        "ray_hi": "1.00, 0.95, 0.76",
        "halo_low": "0.96, 0.52, 0.06",
        "halo_hi": "1.00, 0.88, 0.46",
        "back_core": "1.00, 0.66, 0.14",
        "back_rim": "0.98, 0.82, 0.44",
        "l3_foil": "1.00, 0.86, 0.48",
        "l3_rim": "1.00, 0.82, 0.42",
        "ripple_hot": "255, 226, 136",
        "ripple_idle": "224, 178, 78",
        "ripple_glow": "255, 192, 58",
        "vortex_rgb": "255, 206, 76",
        "ribbon_outer": "255, 148, 24",
        "orb_mid": "255, 204, 66",
        "orb_end": "255, 136, 12",
        "ember_alt": "196, 232, 255",
        "pil_bg": (16, 14, 11),
        "pil_accent": (232, 186, 92),
        "pil_glow": (255, 212, 108),
    },
    "crimson": {
        "bg_glow": "rgba(226, 78, 32, 0.11)",
        "bg_mid": "#12090a",
        "bg_edge": "#070406",
        "sw_crest": "1.00, 0.96, 0.84",
        "sw_inner": "1.00, 0.64, 0.14",
        "sw_wake": "0.98, 0.22, 0.04",
        "sw_edge1": "0.42, 0.90, 1.00",
        "sw_edge2": "1.00, 0.28, 0.56",
        "ray_low": "0.96, 0.32, 0.04",
        "ray_hi": "1.00, 0.92, 0.72",
        "halo_low": "0.98, 0.20, 0.03",
        "halo_hi": "1.00, 0.84, 0.42",
        "back_core": "1.00, 0.32, 0.06",
        "back_rim": "0.96, 0.78, 0.40",
        "l3_foil": "1.00, 0.82, 0.44",
        "l3_rim": "1.00, 0.72, 0.36",
        "ripple_hot": "255, 224, 134",
        "ripple_idle": "222, 174, 74",
        "ripple_glow": "255, 190, 56",
        "vortex_rgb": "255, 198, 68",
        "ribbon_outer": "255, 86, 22",
        "orb_mid": "255, 198, 56",
        "orb_end": "255, 130, 10",
        "ember_alt": "255, 152, 114",
        "pil_bg": (20, 10, 10),
        "pil_accent": (236, 174, 82),
        "pil_glow": (255, 108, 48),
    },
    "emerald": {
        "bg_glow": "rgba(38, 198, 146, 0.11)",
        "bg_mid": "#061210",
        "bg_edge": "#04090a",
        "sw_crest": "1.00, 0.98, 0.88",
        "sw_inner": "0.98, 0.78, 0.22",
        "sw_wake": "0.14, 0.86, 0.56",
        "sw_edge1": "0.32, 0.96, 0.92",
        "sw_edge2": "1.00, 0.68, 0.18",
        "ray_low": "0.14, 0.72, 0.46",
        "ray_hi": "1.00, 0.94, 0.72",
        "halo_low": "0.16, 0.84, 0.54",
        "halo_hi": "1.00, 0.88, 0.46",
        "back_core": "0.16, 0.88, 0.56",
        "back_rim": "0.58, 0.94, 0.76",
        "l3_foil": "0.62, 0.98, 0.78",
        "l3_rim": "0.46, 0.98, 0.74",
        "ripple_hot": "146, 250, 198",
        "ripple_idle": "232, 194, 96",
        "ripple_glow": "54, 224, 158",
        "vortex_rgb": "98, 242, 178",
        "ribbon_outer": "32, 214, 146",
        "orb_mid": "76, 238, 174",
        "orb_end": "24, 172, 118",
        "ember_alt": "104, 248, 188",
        "pil_bg": (9, 18, 16),
        "pil_accent": (216, 188, 108),
        "pil_glow": (72, 232, 168),
    },
    "azure": {
        "bg_glow": "rgba(56, 164, 242, 0.12)",
        "bg_mid": "#060e18",
        "bg_edge": "#03070e",
        "sw_crest": "0.96, 0.99, 1.00",
        "sw_inner": "0.46, 0.86, 1.00",
        "sw_wake": "0.12, 0.52, 0.96",
        "sw_edge1": "0.62, 0.98, 1.00",
        "sw_edge2": "0.78, 0.64, 1.00",
        "ray_low": "0.14, 0.54, 0.92",
        "ray_hi": "0.94, 0.98, 1.00",
        "halo_low": "0.16, 0.60, 0.96",
        "halo_hi": "0.78, 0.94, 1.00",
        "back_core": "0.24, 0.76, 1.00",
        "back_rim": "0.64, 0.90, 1.00",
        "l3_foil": "0.70, 0.92, 1.00",
        "l3_rim": "0.52, 0.86, 1.00",
        "ripple_hot": "156, 224, 255",
        "ripple_idle": "196, 212, 236",
        "ripple_glow": "68, 186, 255",
        "vortex_rgb": "116, 216, 255",
        "ribbon_outer": "44, 164, 255",
        "orb_mid": "110, 212, 255",
        "orb_end": "28, 114, 216",
        "ember_alt": "148, 226, 255",
        "pil_bg": (8, 14, 24),
        "pil_accent": (206, 198, 148),
        "pil_glow": (86, 198, 255),
    },
}


def _find_serif_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        # Windows Chinese serif / Song / Kai fonts
        "C:/Windows/Fonts/STXINGKA.TTF",
        "C:/Windows/Fonts/STKAITI.TTF",
        "C:/Windows/Fonts/simkai.ttf",
        "C:/Windows/Fonts/STSONG.TTF",
        "C:/Windows/Fonts/simsun.ttc",
        "C:/Windows/Fonts/msyh.ttc",
        # macOS
        "/System/Library/Fonts/STHeiti Medium.ttc",
        "/System/Library/Fonts/Songti.ttc",
        "/Library/Fonts/Songti.ttc",
        # Linux
        "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc",
        "/usr/share/fonts/truetype/noto/NotoSerifCJK-Bold.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    ]
    for fp in candidates:
        if Path(fp).exists():
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                continue
    return ImageFont.load_default()


def encode_img_b64(im: Image.Image, max_dim: int = 1536, is_base: bool = False, quality: int = 92) -> str:
    im = im.convert("RGB" if is_base else "RGBA")
    if max(im.size) > max_dim:
        im = im.copy()
        im.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="WEBP", quality=quality, method=4, lossless=False)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def encode_webp_b64(path: Path, max_dim: int = 1536, is_base: bool = False, quality: int = 92) -> str:
    return encode_img_b64(Image.open(path), max_dim=max_dim, is_base=is_base, quality=quality)


def encode_audio_b64(path: Path) -> str:
    ext = path.suffix.lower()
    mime = "audio/wav" if ext == ".wav" else ("audio/ogg" if ext == ".ogg" else "audio/mpeg")
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def make_transparent_placeholder(w: int = 1080, h: int = 1920) -> Image.Image:
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def synthesize_procedural_card_back(theme_key: str, w: int = 1080, h: int = 1920) -> Image.Image:
    """Pure-PIL Oriental Song-Lacquer & 24K Gold Geometric Card Back fallback (zero external assets)."""
    th = THEMES[theme_key]
    bg = th["pil_bg"]
    gold = th["pil_accent"]
    glow = th["pil_glow"]
    im = Image.new("RGB", (w, h), bg)
    draw = ImageDraw.Draw(im)

    # Subtle radial vignette
    cx, cy = w // 2, int(h * 0.49)
    for r in range(max(w, h) // 2, 20, -18):
        frac = 1.0 - r / (max(w, h) * 0.52)
        c = tuple(int(bg[k] + (glow[k] - bg[k]) * max(0.0, frac) * 0.14) for k in range(3))
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c)

    # Song Dynasty double 24K gold inlay frame & corner fretwork
    m1, m2 = 42, 64
    draw.rounded_rectangle((m1, m1, w - m1, h - m1), radius=34, outline=gold, width=5)
    draw.rounded_rectangle((m2, m2, w - m2, h - m2), radius=24, outline=tuple(int(v * 0.72) for v in gold), width=2)
    for x0, y0, sx, sy in [(m2, m2, 1, 1), (w - m2, m2, -1, 1), (m2, h - m2, 1, -1), (w - m2, h - m2, -1, -1)]:
        pts = [(x0, y0 + sy * 58), (x0 + sx * 58, y0 + sy * 58), (x0 + sx * 58, y0)]
        draw.line(pts, fill=gold, width=3)
        draw.rectangle((x0 + (8 if sx > 0 else -34), y0 + (8 if sy > 0 else -34),
                        x0 + (34 if sx > 0 else -8), y0 + (34 if sy > 0 else -8)), outline=gold, width=2)

    # Central glowing Bagua / Celestial 24-Ray Mandala Emblem
    glow_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow_layer)
    for rad, lw, col in [(360, 4, gold), (328, 2, glow), (220, 4, gold), (145, 3, glow)]:
        gd.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), outline=(*col, 210), width=lw)
    for i in range(36):
        ang = (i / 36.0) * math.tau
        r0 = 152 if i % 2 == 0 else 190
        r1 = 356 if i % 2 == 0 else 310
        x0, y0 = cx + math.cos(ang) * r0, cy + math.sin(ang) * r0
        x1, y1 = cx + math.cos(ang) * r1, cy + math.sin(ang) * r1
        gd.line((x0, y0, x1, y1), fill=(*(glow if i % 2 == 0 else gold), 215), width=4 if i % 2 == 0 else 2)
    # 8-point inner celestial star
    star_pts = []
    for i in range(16):
        ang = (i / 16.0) * math.tau - math.pi / 2
        rr = 142 if i % 2 == 0 else 58
        star_pts.append((cx + math.cos(ang) * rr, cy + math.sin(ang) * rr))
    gd.polygon(star_pts, outline=(*gold, 240), fill=(*glow, 70))

    # Composite glow bloom + crisp lines
    bloom = glow_layer.filter(ImageFilter.GaussianBlur(14))
    im_rgba = im.convert("RGBA")
    im_rgba.alpha_composite(bloom)
    im_rgba.alpha_composite(glow_layer)
    return im_rgba.convert("RGB")


def synthesize_procedural_frame(
    theme_key: str,
    title: str = "",
    seal_text: str = "传世",
    w: int = 1080,
    h: int = 1920,
) -> Image.Image:
    """Pure-PIL Oriental Song-Dynasty 24K Gold-Inlay Open-Window Collector Frame fallback (RGBA)."""
    th = THEMES[theme_key]
    gold = th["pil_accent"]
    gold_hi = tuple(min(255, int(v * 1.18)) for v in gold)
    dark_lacquer = (14, 15, 20, 232)

    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)

    # Outer & inner gold-inlay borders aligned with WebGL shader frame silhouette (x:0.048..0.952, y:0.038..0.962)
    x1, y1, x2, y2 = int(w * 0.048), int(h * 0.038), int(w * 0.952), int(h * 0.962)
    draw.rounded_rectangle((x1, y1, x2, y2), radius=26, outline=(*gold_hi, 245), width=6)
    draw.rounded_rectangle((x1 + 11, y1 + 11, x2 - 11, y2 - 11), radius=19, outline=(*gold, 210), width=3)

    # Corner Chinese Fretwork Brackets
    b_len = 56
    for cx0, cy0, sx, sy in [(x1 + 12, y1 + 12, 1, 1), (x2 - 12, y1 + 12, -1, 1),
                             (x1 + 12, y2 - 12, 1, -1), (x2 - 12, y2 - 12, -1, -1)]:
        draw.line([(cx0, cy0 + sy * b_len), (cx0 + sx * b_len, cy0 + sy * b_len), (cx0 + sx * b_len, cy0)],
                  fill=(*gold_hi, 235), width=3)

    # Top central gilded cloud finial
    tcx = w // 2
    draw.rounded_rectangle((tcx - 52, y1 - 8, tcx + 52, y1 + 16), radius=10, fill=dark_lacquer, outline=(*gold_hi, 240), width=3)
    draw.ellipse((tcx - 10, y1 - 2, tcx + 10, y1 + 10), fill=(*gold_hi, 255))

    # Optional vertical vermilion collector seal (top-left inside frame)
    if seal_text:
        sx1, sy1, sx2, sy2 = int(w * 0.095), int(h * 0.088), int(w * 0.155), int(h * 0.195)
        draw.rounded_rectangle((sx1, sy1, sx2, sy2), radius=12, fill=(142, 24, 24, 235), outline=(*gold_hi, 235), width=3)
        f_seal = _find_serif_font(38)
        chars = list(seal_text[:2])
        slot_h = (sy2 - sy1 - 24) // max(1, len(chars))
        for ci, ch in enumerate(chars):
            bb = draw.textbbox((0, 0), ch, font=f_seal)
            tw, th_c = bb[2] - bb[0], bb[3] - bb[1]
            tx = (sx1 + sx2 - tw) // 2 - bb[0]
            ty = sy1 + 12 + ci * slot_h + (slot_h - th_c) // 2 - bb[1]
            draw.text((tx, ty), ch, font=f_seal, fill=(255, 242, 214, 250))

    # Bottom Song ink-gold calligraphy nameplate plaque (y: 0.922..0.970 -> matches Role 8!)
    px1, py1, px2, py2 = int(w * 0.21), int(h * 0.922), int(w * 0.79), int(h * 0.968)
    draw.rounded_rectangle((px1, py1, px2, py2), radius=22, fill=dark_lacquer, outline=(*gold_hi, 245), width=4)
    draw.rounded_rectangle((px1 + 7, py1 + 6, px2 - 7, py2 - 6), radius=17, outline=(*gold, 175), width=2)
    if title:
        f_title = _find_serif_font(44)
        bb = draw.textbbox((0, 0), title, font=f_title)
        tw, th_t = bb[2] - bb[0], bb[3] - bb[1]
        tx = (px1 + px2 - tw) // 2 - bb[0]
        ty = (py1 + py2 - th_t) // 2 - bb[1] - 2
        draw.text((tx + 2, ty + 2), title, font=f_title, fill=(0, 0, 0, 220))
        draw.text((tx, ty), title, font=f_title, fill=(252, 238, 198, 255))

    return im


def _parse_face_glsl(spec: str | None) -> str:
    if not spec or spec.strip().lower() in ("none", "off", "false", "0"):
        return "float faceSafe = 1.0;"
    parts = [p.strip() for p in spec.split(",")]
    if len(parts) != 2:
        return "float faceSafe = 1.0;"
    fx, fy = float(parts[0]), float(parts[1])
    return (
        f"float faceDist = length((vCardUv - vec2({fx:.3f}, {fy:.3f})) * vec2(1.0, 1.45));\n"
        f"          float faceSafe = smoothstep(0.065, 0.175, faceDist);"
    )


def _format_brand_html(brand_left: str) -> str:
    if brand_left == "Kyrie的AI实验室":
        return '<span class="latin">Kyrie</span><span>的</span><span>AI</span><span>实验室</span>'
    return html_lib.escape(brand_left)


def build_gacha_card(
    task_dir: Path,
    out_html: Path | None = None,
    theme: str = "gold",
    title: str | None = None,
    seal_text: str = "传世",
    banner_text: str = "绝世神话",
    banner_sub: str = "M Y T H I C · 傳 世 典 藏",
    card_back: Path | None = None,
    frame_img: Path | None = None,
    banner_img: Path | None = None,
    audio_reveal: Path | None = None,
    audio_line1: Path | None = None,
    line1_speaker: str = "",
    line1_text: str = "",
    line1_tone: str = "crimson",
    audio_line2: Path | None = None,
    line2_speaker: str = "",
    line2_text: str = "",
    line2_tone: str = "gold",
    line2_delay_ms: int = 4200,
    total_dialogue_ms: int = 11000,
    face1: str | None = "0.50,0.22",
    face2: str | None = "0.34,0.64",
    brand_left: str = "Kyrie的AI实验室",
    skill_right: str = "ORIENTAL FOIL · 3D",
    https_port: int = 8443,
    qr_out: Path | None = None,
) -> Path:
    task_dir = task_dir.expanduser().resolve()
    layers_dir = task_dir / "layers"
    if not layers_dir.exists():
        raise FileNotFoundError(f"Layers directory not found: {layers_dir}")

    # Load optional declarative gacha_config.json & task_meta.json
    meta_p = task_dir / "task_meta.json"
    meta = json.loads(meta_p.read_text(encoding="utf-8")) if meta_p.exists() else {}
    gcfg_p = task_dir / "gacha_config.json"
    gcfg = json.loads(gcfg_p.read_text(encoding="utf-8")) if gcfg_p.exists() else {}

    def _resolve_opt_path(val: str | Path | None) -> Path | None:
        if not val:
            return None
        p = Path(val)
        if not p.is_absolute():
            p = (task_dir / p).resolve()
        return p if p.exists() else None

    theme_key = (theme or gcfg.get("theme") or "gold").lower()
    if theme_key not in THEMES:
        raise ValueError(f"Unknown theme '{theme_key}'. Choose from: {list(THEMES)}")
    th = THEMES[theme_key]

    card_title = title or gcfg.get("title") or meta.get("display_title") or task_dir.name
    seal_text = seal_text if seal_text is not None else gcfg.get("seal_text", "传世")
    banner_text = banner_text or gcfg.get("banner_text", "绝世神话")
    banner_sub = banner_sub or gcfg.get("banner_sub", "M Y T H I C · 傳 世 典 藏")

    card_back_p = _resolve_opt_path(card_back or gcfg.get("card_back"))
    frame_p = _resolve_opt_path(frame_img or gcfg.get("frame"))
    banner_p = _resolve_opt_path(banner_img or gcfg.get("banner_img"))
    audio_rev_p = _resolve_opt_path(audio_reveal or gcfg.get("audio_reveal"))
    audio_l1_p = _resolve_opt_path(audio_line1 or gcfg.get("audio_line1"))
    audio_l2_p = _resolve_opt_path(audio_line2 or gcfg.get("audio_line2"))

    line1_speaker = line1_speaker or gcfg.get("line1_speaker", "")
    line1_text = line1_text or gcfg.get("line1_text", "")
    line1_tone = line1_tone or gcfg.get("line1_tone", "crimson")
    line2_speaker = line2_speaker or gcfg.get("line2_speaker", "")
    line2_text = line2_text or gcfg.get("line2_text", "")
    line2_tone = line2_tone or gcfg.get("line2_tone", theme_key if theme_key in ("gold", "crimson", "emerald", "azure") else "gold")
    line2_delay_ms = int(gcfg.get("line2_delay_ms", line2_delay_ms))
    total_dialogue_ms = int(gcfg.get("total_dialogue_ms", total_dialogue_ms))

    # Discover 3..6 layers and map cleanly onto 5 WebGL depth slots (L1..L5)
    found = sorted(layers_dir.glob("L*.png"), key=lambda p: int("".join(ch for ch in p.stem if ch.isdigit()) or "0"))
    if len(found) < 2:
        raise FileNotFoundError(f"Expected at least 2 layers (L1.png..LN.png) in {layers_dir}")
    slot_paths: list[Path | None] = [None] * 5
    if len(found) >= 5:
        slot_paths = [found[0], found[1], found[2], found[3], found[4]]
    elif len(found) == 4:
        slot_paths = [found[0], found[1], found[2], found[3], None]
    elif len(found) == 3:
        slot_paths = [found[0], None, found[1], found[2], None]
    else:
        slot_paths = [found[0], None, found[1], None, None]

    blank_b64 = encode_img_b64(make_transparent_placeholder(64, 114), max_dim=128, is_base=False, quality=85)
    l_b64 = []
    for idx, sp in enumerate(slot_paths):
        if sp is None:
            l_b64.append(blank_b64)
        else:
            l_b64.append(encode_webp_b64(sp, max_dim=1536, is_base=(idx == 0), quality=91))

    back_b64 = (
        encode_webp_b64(card_back_p, max_dim=1440, is_base=True, quality=92)
        if card_back_p
        else encode_img_b64(synthesize_procedural_card_back(theme_key), max_dim=1440, is_base=True, quality=92)
    )
    frame_b64 = (
        encode_webp_b64(frame_p, max_dim=1536, is_base=False, quality=94)
        if frame_p
        else encode_img_b64(synthesize_procedural_frame(theme_key, title=card_title, seal_text=seal_text), max_dim=1536, is_base=False, quality=94)
    )

    if banner_p:
        banner_b64 = encode_webp_b64(banner_p, max_dim=1200, is_base=False, quality=94)
        banner_inner = f'<img class="callig-img" id="legendCalligImg" src="{banner_b64}" alt="{html_lib.escape(banner_text)}" />'
    else:
        banner_inner = f'<div class="callig-text">{html_lib.escape(banner_text)}</div>'

    audio_rev_b64 = encode_audio_b64(audio_rev_p) if audio_rev_p else ""
    audio_l1_b64 = encode_audio_b64(audio_l1_p) if audio_l1_p else ""
    audio_l2_b64 = encode_audio_b64(audio_l2_p) if audio_l2_p else ""

    has_dialogue = bool(line1_text or line2_text or audio_l1_b64 or audio_l2_b64)
    dialogue_cfg = {
        "enabled": has_dialogue,
        "line1": {"speaker": line1_speaker, "text": line1_text, "tone": line1_tone} if (line1_text or audio_l1_b64) else None,
        "line2": {"speaker": line2_speaker, "text": line2_text, "tone": line2_tone, "delayMs": line2_delay_ms} if (line2_text or audio_l2_b64) else None,
        "totalMs": total_dialogue_ms,
    }

    out_path = (out_html.expanduser().resolve() if out_html else (task_dir / "output" / "legend_gacha_card.html"))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    qr_path = qr_out.expanduser().resolve() if qr_out else (out_path.parent / f"{out_path.stem}_qr.png")

    sys.path.insert(0, str(SCRIPTS_DIR))
    from serve_lan_https import detect_lan_ip, save_qr_png
    lan_ip = detect_lan_ip()
    https_url = f"https://{lan_ip}:{https_port}/{out_path.name}"
    save_qr_png(https_url, qr_path)

    page_title = f"传世 · {card_title} — 3D 东方典藏闪卡"
    repl = {
        "__PAGE_TITLE__": html_lib.escape(page_title),
        "__CARD_TITLE__": html_lib.escape(card_title),
        "__BRAND_LEFT_HTML__": _format_brand_html(brand_left),
        "__SKILL_RIGHT__": html_lib.escape(skill_right),
        "__BANNER_INNER_HTML__": banner_inner,
        "__BANNER_SUB__": html_lib.escape(banner_sub),
        "__DIALOGUE_BTN_ATTR__": "" if has_dialogue else 'style="display:none"',
        "__QR_FILENAME__": html_lib.escape(qr_path.name),
        "__HTML_FILENAME__": html_lib.escape(out_path.name),
        "__HTTPS_URL__": html_lib.escape(https_url),
        "__CARD_BACK_B64__": back_b64,
        "__L1_B64__": l_b64[0],
        "__L2_B64__": l_b64[1],
        "__L3_B64__": l_b64[2],
        "__FRAME_B64__": frame_b64,
        "__L4_B64__": l_b64[3],
        "__L5_B64__": l_b64[4],
        "__AUDIO_REVEAL_B64__": audio_rev_b64,
        "__AUDIO_LINE1_B64__": audio_l1_b64,
        "__AUDIO_LINE2_B64__": audio_l2_b64,
        "__DIALOGUE_JSON__": json.dumps(dialogue_cfg, ensure_ascii=False),
        "__FACE1_GLSL__": _parse_face_glsl(gcfg.get("face1", face1)),
        "__FACE2_GLSL__": _parse_face_glsl(gcfg.get("face2", face2)),
        "__BG_GLOW__": th["bg_glow"],
        "__BG_MID__": th["bg_mid"],
        "__BG_EDGE__": th["bg_edge"],
        "__SW_CREST__": th["sw_crest"],
        "__SW_INNER__": th["sw_inner"],
        "__SW_WAKE__": th["sw_wake"],
        "__SW_EDGE1__": th["sw_edge1"],
        "__SW_EDGE2__": th["sw_edge2"],
        "__RAY_LOW__": th["ray_low"],
        "__RAY_HI__": th["ray_hi"],
        "__HALO_LOW__": th["halo_low"],
        "__HALO_HI__": th["halo_hi"],
        "__BACK_CORE__": th["back_core"],
        "__BACK_RIM__": th["back_rim"],
        "__L3_FOIL__": th["l3_foil"],
        "__L3_RIM__": th["l3_rim"],
        "__RIPPLE_HOT__": th["ripple_hot"],
        "__RIPPLE_IDLE__": th["ripple_idle"],
        "__RIPPLE_GLOW__": th["ripple_glow"],
        "__VORTEX_RGB__": th["vortex_rgb"],
        "__RIBBON_OUTER__": th["ribbon_outer"],
        "__ORB_MID__": th["orb_mid"],
        "__ORB_END__": th["orb_end"],
        "__EMBER_ALT__": th["ember_alt"],
    }

    html = HTML_TEMPLATE
    for k, v in repl.items():
        html = html.replace(k, v)

    out_path.write_text(html, encoding="utf-8")
    print(
        f"[GACHA-V2] Built 3D Mythic Gacha Card ({theme_key}) -> {out_path} "
        f"({out_path.stat().st_size / 1024:.1f} KB) | QR -> {qr_path.name} ({https_url})",
        flush=True,
    )
    return out_path


def main():
    ap = argparse.ArgumentParser(description="Build standalone AAA WebGL 3D Mythic Gacha Collector Card HTML")
    ap.add_argument("--task-dir", required=True, help="Task directory containing layers/L1.png..LN.png")
    ap.add_argument("--out", default=None, help="Output HTML path (default: <task_dir>/output/legend_gacha_card.html)")
    ap.add_argument("--theme", choices=["gold", "crimson", "emerald", "azure"], default="gold", help="Elemental VFX & shockwave color theme")
    ap.add_argument("--title", default=None, help="Card bottom nameplate & page title")
    ap.add_argument("--seal-text", default="传世", help="2-character vermilion seal text for procedural frame")
    ap.add_argument("--banner-text", default="绝世神话", help="Reveal callout banner text (when --banner-img is omitted)")
    ap.add_argument("--banner-sub", default="M Y T H I C · 傳 世 典 藏", help="Reveal callout subtitle")
    ap.add_argument("--card-back", default=None, help="Optional custom 2K card back image path")
    ap.add_argument("--frame", default=None, help="Optional custom 2K RGBA gold-inlay collector frame path")
    ap.add_argument("--banner-img", default=None, help="Optional custom transparent calligraphy banner PNG")
    ap.add_argument("--audio-reveal", default=None, help="Optional custom gacha reveal MP3/WAV (default: built-in Oriental synth)")
    ap.add_argument("--audio-line1", default=None, help="Optional dialogue line 1 MP3/WAV")
    ap.add_argument("--line1-speaker", default="", help="Speaker badge for line 1")
    ap.add_argument("--line1-text", default="", help="Subtitle text for line 1")
    ap.add_argument("--line1-tone", choices=["crimson", "gold", "emerald", "azure"], default="crimson")
    ap.add_argument("--audio-line2", default=None, help="Optional dialogue line 2 MP3/WAV")
    ap.add_argument("--line2-speaker", default="", help="Speaker badge for line 2")
    ap.add_argument("--line2-text", default="", help="Subtitle text for line 2")
    ap.add_argument("--line2-tone", choices=["crimson", "gold", "emerald", "azure"], default="gold")
    ap.add_argument("--line2-delay-ms", type=int, default=4200, help="Delay in ms before line 2 triggers")
    ap.add_argument("--total-dialogue-ms", type=int, default=11000, help="Total dialogue subtitle display duration in ms")
    ap.add_argument("--face1", default="0.50,0.22", help="L3 face-safe UV coord 'x,y' or 'none'")
    ap.add_argument("--face2", default="0.34,0.64", help="L4 face-safe UV coord 'x,y' or 'none'")
    ap.add_argument("--brand-left", default="Kyrie的AI实验室")
    ap.add_argument("--skill-right", default="ORIENTAL FOIL · 3D")
    ap.add_argument("--https-port", type=int, default=8443)
    ap.add_argument("--qr-out", default=None, help="Optional QR PNG output path")
    args = ap.parse_args()

    build_gacha_card(
        task_dir=Path(args.task_dir),
        out_html=Path(args.out) if args.out else None,
        theme=args.theme,
        title=args.title,
        seal_text=args.seal_text,
        banner_text=args.banner_text,
        banner_sub=args.banner_sub,
        card_back=Path(args.card_back) if args.card_back else None,
        frame_img=Path(args.frame) if args.frame else None,
        banner_img=Path(args.banner_img) if args.banner_img else None,
        audio_reveal=Path(args.audio_reveal) if args.audio_reveal else None,
        audio_line1=Path(args.audio_line1) if args.audio_line1 else None,
        line1_speaker=args.line1_speaker,
        line1_text=args.line1_text,
        line1_tone=args.line1_tone,
        audio_line2=Path(args.audio_line2) if args.audio_line2 else None,
        line2_speaker=args.line2_speaker,
        line2_text=args.line2_text,
        line2_tone=args.line2_tone,
        line2_delay_ms=args.line2_delay_ms,
        total_dialogue_ms=args.total_dialogue_ms,
        face1=args.face1,
        face2=args.face2,
        brand_left=args.brand_left,
        skill_right=args.skill_right,
        https_port=args.https_port,
        qr_out=Path(args.qr_out) if args.qr_out else None,
    )


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover" />
<meta name="apple-mobile-web-app-capable" content="yes" />
<meta name="theme-color" content="#040508" />
<title>__PAGE_TITLE__</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; -webkit-tap-highlight-color: transparent; }

  html, body {
    width: 100%; height: 100%;
    overflow: hidden;
    overscroll-behavior: none;
    background: #040508;
    color: #f6eedb;
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "PingFang SC", "Noto Sans SC", sans-serif;
    -webkit-font-smoothing: antialiased;
    user-select: none; -webkit-user-select: none;
  }

  /* Pure Museum Ink-Emerald Velvet Darkroom (辟邪神雷 · 青冥暗房) */
  .velvet-bg {
    position: fixed; inset: 0; z-index: 0; pointer-events: none;
    background:
      radial-gradient(ellipse 64% 52% at var(--bg-x, 50%) var(--bg-y, 48%), __BG_GLOW__ 0%, transparent 64%),
      radial-gradient(circle at 50% 48%, __BG_MID__ 0%, __BG_EDGE__ 66%, #020304 100%);
  }
  .velvet-grain {
    position: fixed; inset: 0; z-index: 0; pointer-events: none; opacity: 0.028;
    background-image: radial-gradient(rgba(255,255,255,0.9) 0.55px, transparent 0.55px);
    background-size: 3px 3px;
  }

  #fx-back, #gl-card, #fx-front {
    position: fixed; inset: 0; width: 100%; height: 100%; display: block;
  }
  #fx-back { z-index: 1; pointer-events: none; }
  #gl-card { z-index: 5; touch-action: none; cursor: pointer; }
  body.is-revealed #gl-card { cursor: grab; }
  body.is-revealed #gl-card:active { cursor: grabbing; }
  #fx-front { z-index: 12; pointer-events: none; }

  /* Minimal Top Museum Header */
  .micro-bar {
    position: fixed; top: max(16px, env(safe-area-inset-top)); left: 50%;
    transform: translateX(-50%);
    z-index: 20; pointer-events: none;
    display: inline-flex; align-items: center; gap: 12px;
    line-height: 1; white-space: nowrap;
    transition: opacity 0.35s ease;
  }
  body.banner-on .micro-bar { opacity: 0; transition: opacity 0.12s ease; }
  .brand-left {
    display: inline-flex; align-items: baseline; gap: 0.18em;
    font-family: "Songti SC", "Noto Serif SC", Georgia, serif;
    font-size: 12.5px; letter-spacing: 0.16em; color: rgba(246, 234, 208, 0.72);
  }
  .brand-left .latin {
    font-family: "Baskerville", Georgia, serif; font-style: italic;
    font-size: 13.5px; letter-spacing: 0.04em; color: rgba(255, 245, 224, 0.86);
  }
  .brand-sep {
    width: 1px; height: 11px;
    background: linear-gradient(180deg, transparent, rgba(232, 184, 92, 0.56), transparent);
  }
  .skill-right {
    font-size: 9.5px; font-weight: 400; letter-spacing: 0.24em; text-indent: 0.24em;
    color: rgba(226, 212, 182, 0.50);
  }

  /* Ceremonial Reveal Callout (2K Master Flying-White Brush Calligraphy "绝世神话") */
  .legend-banner {
    position: fixed;
    top: max(14px, calc(env(safe-area-inset-top) + 8px));
    left: 50%; transform: translateX(-50%) scale(0.76);
    z-index: 22; pointer-events: none;
    display: flex; flex-direction: column; align-items: center;
    opacity: 0;
    transition: opacity 0.42s ease, transform 0.82s cubic-bezier(.16, 1, .3, 1);
  }
  .legend-banner.show { opacity: 1; transform: translateX(-50%) scale(1); }
  .legend-banner .callig-img {
    width: clamp(190px, 50vw, 272px);
    height: auto;
    display: block;
    filter:
      drop-shadow(0 2px 10px rgba(0, 0, 0, 0.98))
      drop-shadow(0 0 18px rgba(0, 0, 0, 0.85))
      drop-shadow(0 0 24px rgba(255, 196, 62, 0.72));
  }
  .legend-banner .callig-text {
    font-family: "Xingkai SC", "STXingkai", "Kaiti SC", "STKaiti", "Songti SC", "Noto Serif SC", Georgia, serif;
    font-size: clamp(34px, 9.5vw, 52px);
    font-weight: 700;
    letter-spacing: 0.22em; text-indent: 0.22em;
    background: linear-gradient(180deg, #fffdf0 0%, #f9db82 48%, #d4962a 100%);
    -webkit-background-clip: text; background-clip: text; color: transparent;
    filter:
      drop-shadow(0 3px 10px rgba(0, 0, 0, 0.98))
      drop-shadow(0 0 24px rgba(255, 198, 68, 0.76));
  }
  .legend-banner .en {
    margin-top: 2px;
    padding: 1px 12px;
    border-radius: 999px;
    background: radial-gradient(ellipse at center, rgba(6, 5, 4, 0.72) 0%, rgba(6, 5, 4, 0.0) 80%);
    font-family: "Baskerville", "Times New Roman", Georgia, serif;
    font-size: 8.5px; font-weight: 500;
    letter-spacing: 0.46em; text-indent: 0.46em;
    color: rgba(255, 232, 178, 0.92);
    text-shadow: 0 2px 8px rgba(0, 0, 0, 1.0);
  }

  /* Cinematic Character Dialogue Subtitle Bar (Refined Museum Ink-Gold & Elemental Badges) */
  .voice-sub {
    position: fixed;
    bottom: max(74px, calc(env(safe-area-inset-bottom) + 66px));
    left: 50%; transform: translateX(-50%) translateY(8px);
    z-index: 28; pointer-events: none;
    max-width: min(94vw, 760px);
    padding: 8px 24px;
    border-radius: 999px;
    background: linear-gradient(90deg, rgba(5,6,10,0.0) 0%, rgba(5,6,10,0.82) 14%, rgba(5,6,10,0.82) 86%, rgba(5,6,10,0.0) 100%);
    text-align: center;
    opacity: 0;
    transition: opacity 0.36s ease, transform 0.42s cubic-bezier(.22,1,.36,1);
  }
  @media (min-width: 640px) {
    .voice-sub { white-space: nowrap; }
  }
  .voice-sub.show { opacity: 1; transform: translateX(-50%) translateY(0); }
  .voice-sub .spk {
    display: inline-block;
    margin-right: 10px;
    padding: 1.5px 8px; border-radius: 3px;
    font-family: "Songti SC", "Kaiti SC", "STKaiti", "Noto Serif SC", Georgia, serif;
    font-size: 11px; font-weight: 500; letter-spacing: 0.16em;
    vertical-align: 1px;
  }
  .voice-sub[data-who="crimson"] .spk {
    color: #ffe4de; background: rgba(168, 36, 26, 0.58);
    border: 0.5px solid rgba(255, 134, 102, 0.56);
  }
  .voice-sub[data-who="gold"] .spk {
    color: #fff3c6; background: rgba(186, 98, 18, 0.60);
    border: 0.5px solid rgba(255, 208, 92, 0.66);
  }
  .voice-sub[data-who="emerald"] .spk {
    color: #e4fff3; background: rgba(16, 118, 82, 0.62);
    border: 0.5px solid rgba(110, 242, 186, 0.68);
  }
  .voice-sub[data-who="azure"] .spk {
    color: #e4f6ff; background: rgba(24, 92, 152, 0.62);
    border: 0.5px solid rgba(128, 214, 255, 0.68);
  }
  .voice-sub .line {
    font-family: "Kaiti SC", "STKaiti", "Songti SC", "Noto Serif SC", Georgia, serif;
    font-size: clamp(14.5px, 3.8vw, 18px);
    letter-spacing: 0.12em;
    color: #fbf4e4;
    text-shadow: 0 2px 12px rgba(0, 0, 0, 0.96);
  }
  .voice-sub[data-who="gold"] .line {
    color: #ffecba;
    text-shadow: 0 0 18px rgba(255, 168, 42, 0.65), 0 2px 12px rgba(0, 0, 0, 0.96);
  }
  .voice-sub[data-who="emerald"] .line {
    color: #e8fff4;
    text-shadow: 0 0 18px rgba(42, 224, 152, 0.65), 0 2px 12px rgba(0, 0, 0, 0.96);
  }
  .voice-sub[data-who="azure"] .line {
    color: #e6f7ff;
    text-shadow: 0 0 18px rgba(72, 192, 255, 0.65), 0 2px 12px rgba(0, 0, 0, 0.96);
  }

  /* Bottom Centered Slot */
  .bottom-slot {
    position: fixed; left: 0; right: 0;
    bottom: max(18px, calc(env(safe-area-inset-bottom) + 10px));
    height: 48px; z-index: 25; pointer-events: none;
  }

  .tap-hint {
    position: absolute; left: 50%; top: 50%;
    transform: translate(-50%, -50%);
    pointer-events: auto;
    display: inline-flex; align-items: center; gap: 9px;
    padding: 9px 20px; border-radius: 999px;
    background: rgba(16, 14, 10, 0.72);
    border: 0.5px solid rgba(232, 184, 92, 0.48);
    backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
    box-shadow: 0 10px 28px rgba(0, 0, 0, 0.58), 0 0 24px rgba(232, 174, 52, 0.16);
    font-size: 12px; font-weight: 500; letter-spacing: 0.14em;
    color: #f9e8be; white-space: nowrap; cursor: pointer;
    transition: opacity 0.3s ease, transform 0.3s ease, border-color 0.25s ease;
  }
  .tap-hint:hover { border-color: rgba(255, 224, 138, 0.88); }
  .tap-hint .dot {
    width: 6.5px; height: 6.5px; border-radius: 50%;
    background: #ffd25a; box-shadow: 0 0 10px #ffaa20;
  }
  body.is-revealing .tap-hint,
  body.is-revealed .tap-hint {
    opacity: 0; pointer-events: none;
    transform: translate(-50%, calc(-50% + 10px));
  }

  .glass-dock {
    position: absolute; left: 50%; top: 50%;
    transform: translate(-50%, calc(-50% + 14px)) scale(0.95);
    pointer-events: none; opacity: 0;
    display: inline-flex; align-items: center; gap: 3px;
    padding: 4px; border-radius: 999px;
    background: rgba(14, 16, 24, 0.70);
    border: 0.5px solid rgba(255, 255, 255, 0.16);
    backdrop-filter: blur(28px) saturate(180%); -webkit-backdrop-filter: blur(28px) saturate(180%);
    box-shadow: 0 18px 46px rgba(0, 0, 0, 0.72), inset 0 0.5px 0 rgba(255, 255, 255, 0.22);
    max-width: calc(100vw - 16px);
    transition: opacity 0.46s cubic-bezier(.22,1,.36,1), transform 0.46s cubic-bezier(.22,1,.36,1);
  }
  body.is-revealed .glass-dock {
    opacity: 1; pointer-events: auto;
    transform: translate(-50%, -50%) scale(1);
  }
  .dock-btn {
    border: none; background: transparent;
    padding: 8px 11px; border-radius: 999px;
    font-size: 11px; font-weight: 500; letter-spacing: 0.05em;
    color: rgba(232, 236, 244, 0.80);
    cursor: pointer; white-space: nowrap;
    transition: background 0.2s ease, color 0.2s ease, transform 0.16s ease;
  }
  .dock-btn:hover { background: rgba(255, 255, 255, 0.10); color: #ffffff; }
  .dock-btn:active { transform: scale(0.94); }
  .dock-btn.is-gold {
    background: linear-gradient(135deg, rgba(246, 206, 108, 0.94), rgba(206, 136, 32, 0.94));
    color: #160d02; font-weight: 600;
    box-shadow: 0 4px 16px rgba(232, 166, 42, 0.36), inset 0 1px 0 rgba(255, 250, 226, 0.78);
  }
  .dock-btn.is-on {
    background: rgba(255, 255, 255, 0.15);
    color: #ffe294;
    box-shadow: inset 0 0.5px 0 rgba(255, 255, 255, 0.28);
  }
  .dock-sep { width: 1px; height: 14px; background: rgba(255, 255, 255, 0.12); flex-shrink: 0; }

  /* Desktop QR Lightbox */
  .qr-fab { display: none; }
  @media (min-width: 821px) {
    .qr-fab {
      position: fixed; top: 16px; right: 20px; z-index: 30;
      display: inline-flex; align-items: center; gap: 7px;
      padding: 7px 14px; border-radius: 999px;
      background: rgba(16, 18, 28, 0.66);
      border: 0.5px solid rgba(232, 184, 92, 0.36);
      backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
      color: #f7e4b4; font-size: 11.5px; letter-spacing: 0.08em;
      cursor: pointer; transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .qr-fab:hover { transform: translateY(-1px); border-color: rgba(255, 224, 134, 0.85); }
  }
  .qr-modal {
    position: fixed; inset: 0; z-index: 60;
    background: rgba(4, 5, 9, 0.78);
    backdrop-filter: blur(28px); -webkit-backdrop-filter: blur(28px);
    display: flex; align-items: center; justify-content: center;
    opacity: 0; pointer-events: none; transition: opacity 0.26s ease;
  }
  .qr-modal.open { opacity: 1; pointer-events: auto; }
  .qr-box {
    width: 310px; padding: 24px 20px 20px; border-radius: 26px;
    background: rgba(18, 20, 30, 0.86);
    border: 0.5px solid rgba(232, 184, 92, 0.36);
    box-shadow: 0 32px 84px rgba(0, 0, 0, 0.88);
    display: flex; flex-direction: column; align-items: center; gap: 12px; text-align: center;
  }
  .qr-box img { width: 224px; height: 224px; border-radius: 14px; background: #fff; padding: 8px; }
  .qr-box .t { font-size: 14px; font-weight: 500; letter-spacing: 0.08em; color: #fff5d8; }
  .qr-box .u { font-family: "SF Mono", ui-monospace, Consolas, monospace; font-size: 10.5px; color: #f6c453; word-break: break-all; }
  .qr-box .s { font-size: 11px; line-height: 1.5; color: rgba(226, 232, 240, 0.62); }

  .toast {
    position: fixed; bottom: max(126px, calc(env(safe-area-inset-bottom) + 120px));
    left: 50%; transform: translateX(-50%) translateY(10px);
    z-index: 40; pointer-events: none;
    padding: 7px 15px; border-radius: 999px;
    background: rgba(12, 14, 22, 0.86);
    border: 0.5px solid rgba(232, 184, 92, 0.34);
    backdrop-filter: blur(18px);
    font-size: 11px; letter-spacing: 0.06em; color: #fcf2d8;
    opacity: 0; transition: opacity 0.25s ease, transform 0.25s ease;
    white-space: nowrap;
  }
  .toast.show { opacity: 1; transform: translateX(-50%) translateY(0); }
</style>
</head>
<body>
<div class="velvet-bg"></div>
<div class="velvet-grain"></div>
<canvas id="fx-back"></canvas>
<canvas id="gl-card"></canvas>
<canvas id="fx-front"></canvas>

<header class="micro-bar">
  <span class="brand-left">__BRAND_LEFT_HTML__</span>
  <span class="brand-sep"></span>
  <span class="skill-right">__SKILL_RIGHT__</span>
</header>

<div class="legend-banner" id="legendBanner">
  __BANNER_INNER_HTML__
  <div class="en">__BANNER_SUB__</div>
</div>

<div class="voice-sub" id="voiceSub" data-who="gold">
  <span class="spk" id="voiceSpk"></span>
  <span class="line" id="voiceLine"></span>
</div>

<div class="bottom-slot">
  <button type="button" class="tap-hint" id="tapHint">
    <span class="dot"></span>
    <span>触碰封印卡背 · 召唤绝世神话</span>
  </button>
  <nav class="glass-dock" id="glassDock">
    <button type="button" class="dock-btn is-gold" id="btnRedraw">✦ 再抽</button>
    <span class="dock-sep"></span>
    <button type="button" class="dock-btn" id="btnDialogue" __DIALOGUE_BTN_ATTR__>台词</button>
    <button type="button" class="dock-btn" id="btnExplode">3D拆层</button>
    <button type="button" class="dock-btn is-on" id="btnFoil">幻彩 SAR</button>
    <button type="button" class="dock-btn" id="btnGyro">感应</button>
  </nav>
</div>

<button type="button" class="qr-fab" id="qrFab">📱 手机扫码抽卡</button>
<div class="qr-modal" id="qrModal">
  <div class="qr-box">
    <div class="t">手机扫码 · 体感抽「__CARD_TITLE__」</div>
    <img id="qrImg" src="__QR_FILENAME__" alt="手机扫码抽卡" />
    <div class="u" id="qrUrlText">__HTTPS_URL__</div>
    <div class="s">手机与电脑连同一 Wi-Fi 后扫码<br/>首次信任局域网 HTTPS 即可解锁真机重力感应 + 原声台词</div>
  </div>
</div>

<div class="toast" id="toast"></div>

<script>
(() => {
  const ASSETS = {
    back:        "__CARD_BACK_B64__",
    l1:          "__L1_B64__",
    l2:          "__L2_B64__",
    l3:          "__L3_B64__",
    frame:       "__FRAME_B64__",
    l4:          "__L4_B64__",
    l5:          "__L5_B64__",
    audioReveal: "__AUDIO_REVEAL_B64__",
    audioLine1:  "__AUDIO_LINE1_B64__",
    audioLine2:  "__AUDIO_LINE2_B64__",
  };
  const DIALOGUE_CFG = __DIALOGUE_JSON__;

  const body = document.body;
  const root = document.documentElement;
  const cvBack = document.getElementById('fx-back');
  const ctxB = cvBack.getContext('2d');
  const glCanvas = document.getElementById('gl-card');
  const cvFront = document.getElementById('fx-front');
  const ctxF = cvFront.getContext('2d');

  const tapHint = document.getElementById('tapHint');
  const legendBanner = document.getElementById('legendBanner');
  const voiceSub = document.getElementById('voiceSub');
  const voiceSpk = document.getElementById('voiceSpk');
  const voiceLine = document.getElementById('voiceLine');
  const btnRedraw = document.getElementById('btnRedraw');
  const btnDialogue = document.getElementById('btnDialogue');
  const btnExplode = document.getElementById('btnExplode');
  const btnFoil = document.getElementById('btnFoil');
  const btnGyro = document.getElementById('btnGyro');
  const toastEl = document.getElementById('toast');
  const qrFab = document.getElementById('qrFab');
  const qrModal = document.getElementById('qrModal');

  if (qrFab && qrModal) {
    qrFab.addEventListener('click', (e) => {
      e.stopPropagation();
      qrModal.classList.add('open');
      fetch('/api/lan-info.json', { cache: 'no-store' }).then(r => r.ok ? r.json() : null).then(info => {
        if (info && info.lan_ip && info.https_port) {
          const fname = location.pathname.split('/').pop() || '__HTML_FILENAME__';
          const el = document.getElementById('qrUrlText');
          if (el) el.textContent = `https://${info.lan_ip}:${info.https_port}/${fname}`;
        }
      }).catch(() => {});
    });
    qrModal.addEventListener('click', (e) => { if (e.target === qrModal) qrModal.classList.remove('open'); });
  }

  // ==============================================================
  // 1. MULTI-BUFFER MOBILE-BULLETPROOF AUDIO ENGINE
  //    (Pre-decoded on load + synchronous iOS/WeChat gesture unlock!)
  // ==============================================================
  let audioCtx = null;
  let audioUnlocked = false;
  let fallbackPrimed = false;
  const audioBufs = { reveal: null, line1: null, line2: null };
  const fallbackEl = {};
  if (ASSETS.audioReveal) fallbackEl.reveal = new Audio(ASSETS.audioReveal);
  if (ASSETS.audioLine1)  fallbackEl.line1  = new Audio(ASSETS.audioLine1);
  if (ASSETS.audioLine2)  fallbackEl.line2  = new Audio(ASSETS.audioLine2);
  for (const k of Object.keys(fallbackEl)) {
    fallbackEl[k].preload = 'auto';
    fallbackEl[k].playsInline = true;
    try { fallbackEl[k].load(); } catch (_) {}
  }
  let activeSources = [];
  let dialogueTimers = [];
  let chimeOsc1 = null, chimeOsc2 = null, chimeGain = null;

  function decodeB64Audio(ctx, dataUri, key) {
    if (!ctx || audioBufs[key]) return;
    try {
      const b64 = dataUri.split(',')[1];
      const bin = atob(b64);
      const buf = new ArrayBuffer(bin.length);
      const u8 = new Uint8Array(buf);
      for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
      const p = ctx.decodeAudioData(buf, (dec) => { audioBufs[key] = dec; }, () => {});
      if (p && typeof p.then === 'function') p.then(dec => { if (dec) audioBufs[key] = dec; }).catch(() => {});
    } catch (_) {}
  }

  function initAudioContextEager() {
    if (audioCtx) return;
    const Ctx = window.AudioContext || window.webkitAudioContext;
    if (!Ctx) return;
    try {
      audioCtx = new Ctx();
      if (ASSETS.audioReveal) decodeB64Audio(audioCtx, ASSETS.audioReveal, 'reveal');
      if (ASSETS.audioLine1)  decodeB64Audio(audioCtx, ASSETS.audioLine1, 'line1');
      if (ASSETS.audioLine2)  decodeB64Audio(audioCtx, ASSETS.audioLine2, 'line2');
    } catch (_) {}
  }
  // Eagerly decode all 3 MP3 buffers right on page load so mobile first-tap has ZERO decode delay!
  initAudioContextEager();

  function unlockAudioInGesture(primeDelayedFallbacks = false) {
    initAudioContextEager();
    if (audioCtx) {
      try {
        if (audioCtx.state === 'suspended' || audioCtx.state === 'interrupted') {
          audioCtx.resume().catch(() => {});
        }
        if (!audioUnlocked) {
          const silent = audioCtx.createBuffer(1, 1, 22050);
          const s = audioCtx.createBufferSource();
          s.buffer = silent;
          s.connect(audioCtx.destination);
          s.start(0);
          audioUnlocked = true;
        }
      } catch (_) {}
    }
    // Also synchronously prime delayed <audio> tracks once inside a trusted click gesture (iOS Safari / WeChat safety net!)
    if (primeDelayedFallbacks && !fallbackPrimed) {
      fallbackPrimed = true;
      for (const k of ['line1', 'line2']) {
        const el = fallbackEl[k];
        if (!el) continue;
        try {
          el.muted = true;
          const pr = el.play();
          if (pr && typeof pr.then === 'function') {
            pr.then(() => { el.pause(); el.currentTime = 0; el.muted = false; }).catch(() => { el.muted = false; });
          } else {
            el.pause(); el.currentTime = 0; el.muted = false;
          }
        } catch (_) { el.muted = false; }
      }
    }
  }

  function ensureAudio() { unlockAudioInGesture(false); }

  function stopAllAudio() {
    for (const s of activeSources) { try { s.stop(); } catch (_) {} }
    activeSources = [];
    for (const k of Object.keys(fallbackEl)) {
      try { fallbackEl[k].pause(); fallbackEl[k].currentTime = 0; fallbackEl[k].muted = false; } catch (_) {}
    }
    for (const tid of dialogueTimers) clearTimeout(tid);
    dialogueTimers = [];
    voiceSub.classList.remove('show');
    btnDialogue.classList.remove('is-on');
  }

  function playKey(key, inGesture = false) {
    unlockAudioInGesture(inGesture);
    const startWebAudio = () => {
      if (!audioCtx || !audioBufs[key]) return false;
      try {
        const src = audioCtx.createBufferSource();
        src.buffer = audioBufs[key];
        src.connect(audioCtx.destination);
        src.start(0);
        activeSources.push(src);
        return true;
      } catch (_) { return false; }
    };
    const startHtmlAudio = () => {
      try {
        const el = fallbackEl[key];
        if (!el) return;
        el.muted = false;
        el.currentTime = 0;
        el.play().catch(() => {});
      } catch (_) {}
    };

    if (audioCtx && audioBufs[key]) {
      if (audioCtx.state === 'running') {
        if (startWebAudio()) return;
      } else if (!inGesture) {
        // Delayed timer playback: try waking WebAudio first, else fall back to primed <audio>
        const res = audioCtx.resume();
        if (res && typeof res.then === 'function') {
          let played = false;
          res.then(() => {
            if (audioCtx.state === 'running' && !played) played = startWebAudio();
            if (!played) startHtmlAudio();
          }).catch(() => { if (!played) startHtmlAudio(); });
          return;
        }
      }
      // If inside a trusted click gesture and WebAudio hasn't reached 'running' yet,
      // play <audio> SYNCHRONOUSLY right here so iOS Safari / WeChat NEVER loses gesture trust!
    }
    startHtmlAudio();
  }

  // Pure Ethereal Oriental Jade-Bell Resonance on Hover (ZERO sawtooth / motorcycle rumble!)
  function setHoverHum(level) {
    if (!audioCtx || audioCtx.state !== 'running') return;
    const now = audioCtx.currentTime;
    if (level > 0.04) {
      if (!chimeOsc1) {
        chimeOsc1 = audioCtx.createOscillator();
        chimeOsc2 = audioCtx.createOscillator();
        chimeGain = audioCtx.createGain();
        const flt = audioCtx.createBiquadFilter();
        flt.type = 'lowpass'; flt.frequency.value = 1800;
        // Pure Chinese Pentatonic singing-jade fifth (D5 587.33Hz + A5 880Hz, pure sine — silky & sacred!)
        chimeOsc1.type = 'sine'; chimeOsc1.frequency.value = 587.33;
        chimeOsc2.type = 'sine'; chimeOsc2.frequency.value = 880.00;
        chimeGain.gain.value = 0.0001;
        chimeOsc1.connect(flt); chimeOsc2.connect(flt);
        flt.connect(chimeGain); chimeGain.connect(audioCtx.destination);
        chimeOsc1.start(now); chimeOsc2.start(now);
      }
      const shimmer = 1.0 + Math.sin(now * 5.2) * 0.12;
      chimeGain.gain.setTargetAtTime(Math.min(0.011, level * 0.009) * shimmer, now, 0.14);
    } else if (chimeGain) {
      chimeGain.gain.setTargetAtTime(0.0001, now, 0.18);
    }
  }

  // Zero-copyright procedural Oriental 4-Beat Reveal Synth (used automatically when no custom --audio-reveal MP3 is supplied!)
  function playProceduralRevealSynth() {
    if (!audioCtx) return;
    const run = () => {
      const t0 = audioCtx.currentTime + 0.02;
      const master = audioCtx.createGain();
      master.gain.setValueAtTime(0.42, t0);
      master.connect(audioCtx.destination);
      // Beat 1 (0.00-0.92s): Accelerating Oriental Taiko War-Drum Roll
      const beats = [0.00, 0.16, 0.30, 0.42, 0.52, 0.61, 0.69, 0.76, 0.82, 0.87, 0.91];
      beats.forEach((off, i) => {
        const o = audioCtx.createOscillator(), g = audioCtx.createGain();
        o.type = 'sine';
        const f = 82 + i * 7;
        o.frequency.setValueAtTime(f * 1.45, t0 + off);
        o.frequency.exponentialRampToValueAtTime(f * 0.52, t0 + off + 0.14);
        const amp = 0.16 + (i / beats.length) * 0.36;
        g.gain.setValueAtTime(amp, t0 + off);
        g.gain.exponentialRampToValueAtTime(0.001, t0 + off + 0.16);
        o.connect(g); g.connect(master); o.start(t0 + off); o.stop(t0 + off + 0.18);
      });
      // Beat 2 (0.98s): Deep Sub-Bass Impact + Bronze Gong Burst
      const sub = audioCtx.createOscillator(), subG = audioCtx.createGain();
      sub.type = 'sine';
      sub.frequency.setValueAtTime(128, t0 + 0.98);
      sub.frequency.exponentialRampToValueAtTime(34, t0 + 1.65);
      subG.gain.setValueAtTime(0.75, t0 + 0.98);
      subG.gain.exponentialRampToValueAtTime(0.001, t0 + 1.80);
      sub.connect(subG); subG.connect(master); sub.start(t0 + 0.98); sub.stop(t0 + 1.85);
      [220, 311.1, 466.2, 659.3, 932.3].forEach((freq, idx) => {
        const o = audioCtx.createOscillator(), g = audioCtx.createGain();
        o.type = idx % 2 === 0 ? 'triangle' : 'sine';
        o.frequency.setValueAtTime(freq, t0 + 0.98);
        g.gain.setValueAtTime(0.14 / (idx + 1), t0 + 0.98);
        g.gain.exponentialRampToValueAtTime(0.0008, t0 + 2.75);
        o.connect(g); g.connect(master); o.start(t0 + 0.98); o.stop(t0 + 2.80);
      });
      // Beat 3 (1.12-2.20s): Rising Chinese Pentatonic Guzheng Glissando (D-E-F#-A-B)
      const scale = [293.66, 329.63, 369.99, 440.0, 493.88, 587.33, 659.25, 739.99, 880.0, 987.77, 1174.66];
      scale.forEach((freq, idx) => {
        const st = t0 + 1.12 + idx * 0.088;
        const o = audioCtx.createOscillator(), g = audioCtx.createGain();
        o.type = 'triangle';
        o.frequency.setValueAtTime(freq, st);
        g.gain.setValueAtTime(0.14, st);
        g.gain.exponentialRampToValueAtTime(0.0008, st + 0.85);
        o.connect(g); g.connect(master); o.start(st); o.stop(st + 0.88);
      });
      // Beat 4 (2.38s): Monumental Temple Bronze Bell Slam
      [146.83, 293.66, 440.0, 587.33, 880.0].forEach((freq, idx) => {
        const o = audioCtx.createOscillator(), g = audioCtx.createGain();
        o.type = 'sine';
        o.frequency.setValueAtTime(freq, t0 + 2.38);
        g.gain.setValueAtTime(0.26 / (idx * 0.65 + 1), t0 + 2.38);
        g.gain.exponentialRampToValueAtTime(0.0005, t0 + 4.95);
        o.connect(g); g.connect(master); o.start(t0 + 2.38); o.stop(t0 + 5.0);
      });
    };
    if (audioCtx.state === 'running') run();
    else audioCtx.resume().then(run).catch(() => {});
  }

  function playClashDialogue(inGesture = false) {
    if (!DIALOGUE_CFG || !DIALOGUE_CFG.enabled) return;
    for (const tid of dialogueTimers) clearTimeout(tid);
    dialogueTimers = [];
    btnDialogue.classList.add('is-on');

    if (DIALOGUE_CFG.line1) {
      voiceSub.dataset.who = DIALOGUE_CFG.line1.tone || 'crimson';
      voiceSpk.textContent = DIALOGUE_CFG.line1.speaker || '';
      voiceLine.textContent = DIALOGUE_CFG.line1.text || '';
      voiceSub.classList.add('show');
      sweepPos = -0.35;
      shakeAmp = 7.5;
      if (ASSETS.audioLine1) playKey('line1', inGesture);
    }

    if (DIALOGUE_CFG.line2) {
      const d2 = DIALOGUE_CFG.line2.delayMs || 4200;
      dialogueTimers.push(setTimeout(() => {
        if (state !== 'revealed') return;
        voiceSub.dataset.who = DIALOGUE_CFG.line2.tone || 'gold';
        voiceSpk.textContent = DIALOGUE_CFG.line2.speaker || '';
        voiceLine.textContent = DIALOGUE_CFG.line2.text || '';
        voiceSub.classList.add('show');
        sweepPos = -0.35;
        shakeAmp = 12.0;
        spawnClashMiniBurst();
        if (ASSETS.audioLine2) playKey('line2', false);
      }, d2));
    }

    const totalMs = DIALOGUE_CFG.totalMs || 10800;
    dialogueTimers.push(setTimeout(() => {
      voiceSub.classList.remove('show');
      btnDialogue.classList.remove('is-on');
    }, totalMs));
  }

  // ==============================================================
  // 2. WEBGL GPU 3D COLLECTOR CARD + THIN-FILM INTERFERENCE SHADERS
  // ==============================================================
  const gl = glCanvas.getContext('webgl', { alpha: true, antialias: true, premultipliedAlpha: true });
  if (!gl) {
    document.body.innerHTML = '<div style="padding:40px;text-align:center;color:#f6c453">当前浏览器不支持 WebGL</div>';
    return;
  }

  const VS_SRC = `
    attribute vec3 aPos;
    attribute vec2 aUv;
    uniform mat4 uMvp;
    uniform vec2 uUvShift;
    uniform float uUvScale;
    varying vec2 vUv;
    varying vec2 vCardUv;
    void main() {
      vCardUv = aUv;
      vUv = (aUv - 0.5) / uUvScale + 0.5 + uUvShift;
      gl_Position = uMvp * vec4(aPos, 1.0);
    }
  `;

  const FS_SRC = `
    precision highp float;
    uniform sampler2D uTex;
    uniform vec2 uTexel;
    uniform int uRole;
    uniform int uFoilMode;
    uniform vec2 uTilt;
    uniform float uTime;
    uniform float uCharge;
    uniform float uSweep;
    uniform float uExplode;
    uniform float uMirrorX;
    uniform vec4 uFx;
    varying vec2 vUv;
    varying vec2 vCardUv;

    float luma(vec3 c) { return dot(c, vec3(0.299, 0.587, 0.114)); }

    float hash21(vec2 p) {
      p = fract(p * vec2(123.34, 456.21));
      p += dot(p, p + 45.32);
      return fract(p.x * p.y);
    }

    float vnoise(vec2 p) {
      vec2 i = floor(p);
      vec2 f = fract(p);
      f = f * f * (3.0 - 2.0 * f);
      float a = hash21(i);
      float b = hash21(i + vec2(1.0, 0.0));
      float c = hash21(i + vec2(0.0, 1.0));
      float d = hash21(i + vec2(1.0, 1.0));
      return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
    }

    float fbm3(vec2 p) {
      float v = 0.0;
      float a = 0.52;
      for (int i = 0; i < 3; i++) {
        v += a * vnoise(p);
        p *= 2.07;
        a *= 0.50;
      }
      return v;
    }

    vec3 thinFilmSpectrum(float phase) {
      return 0.5 + 0.5 * cos(6.28318 * (phase + vec3(0.00, 0.33, 0.67)));
    }

    // Japanese SAR Micro-Etched Guilloché Foil Relief (zero snowflakes!)
    vec2 microEtchPattern(vec2 uv) {
      vec2 p = uv * vec2(1.0, 1.7778);
      float diag1 = sin((p.x * 280.0 + p.y * 280.0) + sin(p.y * 18.0) * 1.4);
      float diag2 = sin((p.x * 200.0 - p.y * 220.0) + cos(p.x * 14.0) * 1.2);
      float radial = sin(length(p - vec2(0.5, 0.88)) * 185.0 - sin(atan(p.y - 0.88, p.x - 0.5) * 6.0) * 1.8);
      return vec2(diag1 * 0.55 + radial * 0.45, diag2 * 0.55 - radial * 0.45);
    }

    float roundedBoxSdf(vec2 p, vec2 b, float r) {
      vec2 q = abs(p) - b + r;
      return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r;
    }

    vec3 sobelNormal(vec2 uv, float strength) {
      float lx1 = luma(texture2D(uTex, uv + vec2(uTexel.x, 0.0)).rgb);
      float lx0 = luma(texture2D(uTex, uv - vec2(uTexel.x, 0.0)).rgb);
      float ly1 = luma(texture2D(uTex, uv + vec2(0.0, uTexel.y)).rgb);
      float ly0 = luma(texture2D(uTex, uv - vec2(0.0, uTexel.y)).rgb);
      return normalize(vec3((lx0 - lx1) * strength, (ly0 - ly1) * strength, 1.0));
    }

    vec4 applyExplodeRim(vec4 col, vec2 cuv, vec3 rimTint) {
      if (uExplode < 0.02) return col;
      vec2 d = min(cuv, 1.0 - cuv);
      float edge = min(d.x, d.y * 1.7778);
      float line = (1.0 - smoothstep(0.002, 0.009, edge)) * uExplode;
      float glassTint = 0.042 * uExplode;
      vec3 outRgb = col.rgb + rimTint * (line * 0.85 + glassTint * (1.0 - col.a));
      float outA = max(col.a, max(line * 0.9, glassTint));
      return vec4(outRgb, outA);
    }

    void main() {
      // Role 9: TRUE 3D TILTED VOLUMETRIC TURBULENT GOLDEN SHOCKWAVE DISC (Hearthstone x Oriental Mythic!)
      if (uRole == 9) {
        // uFx.z encodes pass & half: >0 = FRONT pass (after card), <0 = BACK pass (before card); |z|>1.5 = keep bottom UV (0.5..1.0), else top UV (0.0..0.5)
        bool isFrontPass = (uFx.z > 0.0);
        bool keepBottomUv = (abs(uFx.z) > 1.5);
        float halfMask = 1.0;
        if (keepBottomUv) {
          if (vCardUv.y < 0.44) discard;
          halfMask = smoothstep(0.44, 0.56, vCardUv.y);
        } else {
          if (vCardUv.y > 0.56) discard;
          halfMask = smoothstep(0.56, 0.44, vCardUv.y);
        }
        vec2 q = (vCardUv - 0.5) * 2.0;
        float r = length(q);
        if (r > 0.99) discard;
        // On front pass, keep the immediate center softly open so the 3D ring sweeps dramatically AROUND the card with zero torso seam!
        if (isFrontPass) halfMask *= smoothstep(0.24, 0.48, r);
        float ang = atan(q.y, q.x);
        // Seam-free 360-deg rotating turbulence via Cartesian cos/sin coordinates
        vec2 d1 = vec2(cos(ang + uTime * 1.45 + uFx.w), sin(ang + uTime * 1.45 + uFx.w));
        vec2 d2 = vec2(cos(ang - uTime * 2.10 - uFx.w * 1.3), sin(ang - uTime * 2.10 - uFx.w * 1.3));
        float turb1 = fbm3(d1 * 2.8 + vec2(r * 4.2 - uTime * 4.8, uFx.w));
        float turb2 = fbm3(d2 * 5.2 + vec2(r * 7.5 - uTime * 7.2, -uFx.w));
        float radialRays = pow(0.5 + 0.5 * sin(ang * 14.0 + uFx.w * 4.0 + turb1 * 3.0), 2.8);

        float waveR = mix(0.10, 0.90, uFx.x);
        float dist = r - (waveR + (turb1 - 0.5) * 0.065);
        float crest = exp(-pow(dist * 26.0, 2.0));
        float innerHalo = exp(-pow((dist + 0.055) * 11.5, 2.0)) * (0.42 + 0.58 * turb1);
        float plasmaWake = smoothstep(-0.34, -0.01, dist) * smoothstep(0.07, -0.01, dist) * (0.24 + 0.98 * turb1 * turb2 + radialRays * 0.34);
        float edgeFade = smoothstep(0.99, 0.74, r) * smoothstep(0.02, 0.11, r);

        // Prismatic diamond-edge shock dispersion
        float cCyan = exp(-pow((dist - 0.022) * 34.0, 2.0));
        float cMag  = exp(-pow((dist + 0.026) * 34.0, 2.0));

        // Theme-Tuned 3D Volumetric Shockwave Palette
        vec3 col =
          vec3(__SW_CREST__) * crest * 1.18 +
          vec3(__SW_INNER__) * innerHalo * 0.92 +
          vec3(__SW_WAKE__) * plasmaWake * 1.08 +
          vec3(__SW_EDGE1__) * cCyan * 0.42 +
          vec3(__SW_EDGE2__) * cMag * 0.34;

        col *= uFx.y * edgeFade * halfMask;
        float outA = clamp(max(col.r, max(col.g, col.b)), 0.0, 1.0);
        gl_FragColor = vec4(col, outA);
        return;
      }

      // Role 10: VOLUMETRIC ROTATING HEARTHSTONE GOLDEN GOD-RAYS + MOLTEN CARD-EDGE INFERNO HALO
      if (uRole == 10) {
        vec2 q = (vCardUv - 0.5) * 2.0;
        float r = length(q);
        if (r > 0.99) discard;
        float ang = atan(q.y, q.x);
        vec2 dc = vec2(cos(ang + uTime * 0.55), sin(ang + uTime * 0.55));
        float nRay = fbm3(dc * 3.0 + vec2(r * 2.4 - uTime * 1.8, 1.7));

        // High-contrast sculpted volumetric light shafts (rich dark obsidian valleys between molten gold rays!)
        float s1 = pow(0.5 + 0.5 * sin(ang * 10.0 + uTime * 0.85 + nRay * 1.8), 4.4);
        float s2 = pow(0.5 + 0.5 * sin(ang * 17.0 - uTime * 1.25 + nRay * 2.4), 5.2);
        float s3 = pow(0.5 + 0.5 * sin(ang * 6.0  + uTime * 0.35), 3.2);
        // Gently temper upper-center band right behind '绝世神话' calligraphy so banner stays razor-legible!
        float topSafe = 1.0 - 0.58 * smoothstep(-0.35, -0.78, q.y) * exp(-q.x * q.x * 4.5);
        float beam = (s1 * 0.65 + s2 * 0.58 + s3 * 0.22) * exp(-r * (2.5 / max(0.35, uFx.z))) * smoothstep(0.99, 0.38, r) * topSafe;
        float sunCore = exp(-r * r * 11.5) * 0.62;

        // Fiery molten golden silhouette halo hugging the 9:16 card border (on 2.95x2.95 world billboard)
        float csd = roundedBoxSdf(q, vec2(0.168, 0.298), 0.020);
        vec2 df = vec2(cos(ang * 2.0), sin(ang * 2.0));
        float fireN = fbm3(df * 3.4 + vec2(r * 6.5 - uTime * 5.8, uTime * 1.4));
        float fireHalo = exp(-max(0.0, csd) * (13.5 - fireN * 4.8)) * smoothstep(-0.04, 0.015, csd) * (0.45 + 0.85 * fireN);

        vec3 rayCol = mix(vec3(__RAY_LOW__), vec3(__RAY_HI__), clamp(sunCore + s2 * 0.52, 0.0, 1.0)) * (beam * 0.94 + sunCore * 0.65) * uFx.x;
        vec3 haloCol = mix(vec3(__HALO_LOW__), vec3(__HALO_HI__), smoothstep(0.16, 0.0, max(0.0, csd))) * fireHalo * 1.02 * uFx.y;

        vec3 col = rayCol + haloCol;
        float outA = clamp(max(col.r, max(col.g, col.b)), 0.0, 1.0);
        gl_FragColor = vec4(col, outA);
        return;
      }

      // Role 6: Brushed Champagne-Gold 3D Slab Side Wall
      if (uRole == 6) {
        float streak = 0.5 + 0.5 * sin(vCardUv.x * 18.0 + uTilt.x * 5.0);
        vec3 gold = mix(vec3(0.28, 0.20, 0.08), vec3(0.95, 0.84, 0.52), streak);
        gl_FragColor = vec4(gold, 1.0);
        return;
      }

      // Role 7: Dark Obsidian Backing Plate strictly tucked inside Oriental frame silhouette
      if (uRole == 7) {
        vec2 cp = vCardUv - vec2(0.5, 0.50);
        float sd = roundedBoxSdf(cp, vec2(0.440, 0.452), 0.022);
        float mask = 1.0 - smoothstep(-0.003, 0.003, sd);
        if (mask < 0.01) discard;
        vec3 base = vec3(0.024, 0.028, 0.042);
        gl_FragColor = vec4(base * mask, mask);
        return;
      }

      vec2 uv = vUv;
      if (uMirrorX > 0.5) uv.x = 1.0 - uv.x;
      float inBounds = step(0.0, uv.x) * step(uv.x, 1.0) * step(0.0, uv.y) * step(uv.y, 1.0);
      vec4 tex = (inBounds > 0.5) ? texture2D(uTex, uv) : vec4(0.0);
      vec3 baseRgb = (tex.a > 0.002) ? (tex.rgb / tex.a) : vec3(0.0);
      float alpha = tex.a;

      vec3 V = normalize(vec3(-uTilt.x * 0.72, uTilt.y * 0.65, 1.0));
      vec3 L = normalize(vec3(uTilt.x * 1.15 + 0.25, -uTilt.y * 1.05 + 0.42, 0.85));
      vec3 H = normalize(L + V);

      // --- ROLE 0: SEEDREAM 5.5 2K ORIENTAL CELESTIAL LACQUER CARD BACK ---
      if (uRole == 0) {
        vec2 cp = vCardUv - vec2(0.5, 0.5);
        float sd = roundedBoxSdf(cp, vec2(0.494, 0.494), 0.036);
        float cMask = 1.0 - smoothstep(-0.003, 0.003, sd);
        alpha *= cMask;
        if (alpha < 0.01) discard;

        vec3 N = sobelNormal(uv, 3.6);
        float spec = pow(max(dot(N, H), 0.0), 22.0);
        float L_val = luma(baseRgb);
        // Subtle 螺钿 mother-of-pearl + 24K antique gold sheen on fine linework
        float pearlPhase = dot(N, V) * 2.2 + (vCardUv.x * 0.9 + vCardUv.y * 0.6) + uTilt.x * 1.1;
        vec3 pearlTint = mix(vec3(1.0, 0.88, 0.54), thinFilmSpectrum(pearlPhase), 0.34);
        vec3 lit = baseRgb + pearlTint * spec * (0.28 + L_val * 0.72);

        // Centered Emblem Elemental Core Pulse on Card Back
        float distCore = length((vCardUv - vec2(0.5, 0.49)) * vec2(1.0, 1.7778));
        float goldLines = smoothstep(0.24, 0.72, L_val);
        float corePulse = exp(-distCore * distCore * (8.0 - min(uCharge, 3.2) * 1.65));
        float wave = 0.5 + 0.5 * sin(distCore * 24.0 - uTime * (6.5 + uCharge * 11.0));
        float veinGlow = goldLines * smoothstep(0.95, 0.08, distCore) * (0.22 + 0.78 * wave) * uCharge;
        float rimCharge = smoothstep(0.42, 0.50, max(abs(cp.x), abs(cp.y))) * uCharge;

        vec3 spiritQi = mix(vec3(__BACK_CORE__), vec3(1.0, 0.96, 0.80), clamp(uCharge * 0.36, 0.0, 1.0));
        lit += spiritQi * (veinGlow * 0.92 + corePulse * (0.12 + uCharge * 0.46) + rimCharge * 0.62);

        vec4 res = vec4(lit * alpha, alpha);
        gl_FragColor = applyExplodeRim(res, vCardUv, vec3(__BACK_RIM__));
        return;
      }

      // --- ROLE 5: SOFT 3D CAST DROP SHADOW OF L4 ONTO ORIENTAL FRAME ---
      if (uRole == 5) {
        if (alpha < 0.02 || uExplode > 0.05) discard;
        float sa = alpha * 0.50 * (1.0 - uExplode * 20.0);
        gl_FragColor = vec4(0.0, 0.0, 0.0, sa);
        return;
      }

      // --- ROLE 1: INNER LAYERS L1..L3 (CLIPPED CLEANLY INSIDE ORIENTAL GOLD-INLAY FRAME!) ---
      if (uRole == 1) {
        if (uExplode < 0.05) {
          vec2 cp = vCardUv - vec2(0.5, 0.50);
          float sd = roundedBoxSdf(cp, vec2(0.450, 0.460), 0.024);
          float cMask = 1.0 - smoothstep(-0.004, 0.004, sd);
          alpha *= cMask;
        }
        if (alpha < 0.004) discard;

        vec3 col = baseRgb;
        if (uFoilMode < 2 && uExplode < 0.5) {
          vec3 N = sobelNormal(uv, 2.2);
          vec2 etch = microEtchPattern(vCardUv);
          vec3 N_etch = normalize(N + vec3(etch * 0.22, 0.0));
          float lum = luma(baseRgb);
          float specBand = pow(max(dot(N_etch, H), 0.0), 11.0);
          float broadSheen = pow(max(dot(N_etch, H), 0.0), 3.6);
          float viewAng = dot(N_etch, V);

          float phase = viewAng * 2.3 + (vCardUv.x * 0.90 + vCardUv.y * 0.58) * 1.45 + uTilt.x * 1.15 + etch.x * 0.18;
          vec3 foilCol = (uFoilMode == 0)
            ? mix(vec3(0.98, 0.88, 0.56), thinFilmSpectrum(phase), 0.80)
            : mix(vec3(0.84, 0.60, 0.18), vec3(1.0, 0.95, 0.74), 0.5 + 0.5 * sin(phase * 6.283));

          // Full-scene SAR micro-etched foil shimmer across L1 & L2 background layers
          float lumGate = smoothstep(0.14, 0.76, lum);
          float edgeRelief = clamp(length(N.xy) * 2.5, 0.0, 1.0);
          float foilAmt = (specBand * 0.86 + broadSheen * 0.34) * (0.42 + 0.58 * edgeRelief) * lumGate * (1.0 - uExplode * 2.0);
          col += foilCol * foilAmt * 0.96;
        }
        vec4 res = vec4(col * alpha, alpha);
        gl_FragColor = applyExplodeRim(res, vCardUv, vec3(0.72, 0.86, 1.0));
        return;
      }

      // --- ROLE 2: 2K ORIENTAL SONG-DYNASTY GOLD-INLAY LACQUER FRAME ---
      if (uRole == 2) {
        // When assembled, Role 8 renders bottom nameplate cleanly in front of L4 so zero double-vision mid-flip!
        if (uExplode < 0.05 && vCardUv.y >= 0.920) discard;
        if (alpha < 0.004) discard;
        vec3 col = baseRgb;
        vec3 N = sobelNormal(uv, 4.6);
        vec2 etch = microEtchPattern(vCardUv);
        vec3 N_m = normalize(N + vec3(etch * 0.12, 0.0));
        float specSharp = pow(max(dot(N_m, H), 0.0), 26.0);
        float specWide  = pow(max(dot(N_m, H), 0.0), 6.0);
        float lum = luma(baseRgb);

        vec3 goldTint = vec3(1.0, 0.92, 0.64);
        col += goldTint * (specSharp * 0.96 + specWide * 0.28) * smoothstep(0.10, 0.82, lum);

        if (uFoilMode == 0 && uExplode < 0.5) {
          float phase = dot(N_m, V) * 2.8 + (vCardUv.x * 1.15 - vCardUv.y * 0.75) + uTilt.x * 1.55 + etch.y * 0.22;
          vec3 irid = thinFilmSpectrum(phase);
          float rimRelief = clamp(length(N.xy) * 2.8, 0.0, 1.0);
          col += irid * (specSharp * 0.75 + specWide * 0.30 * (0.45 + 0.55 * rimRelief)) * smoothstep(0.12, 0.80, lum);
        }

        // Ceremonial Razor-Sharp Diagonal Silk Light Blade
        float diagPos = vCardUv.x * 0.72 + vCardUv.y * 0.48;
        float blade = exp(-pow((diagPos - uSweep) * 13.0, 2.0));
        col += mix(vec3(1.0, 0.97, 0.86), thinFilmSpectrum(diagPos * 4.0 + uTime), uFoilMode == 0 ? 0.35 : 0.0) * blade * 1.40 * smoothstep(0.10, 0.70, lum);

        vec4 res = vec4(col * alpha, alpha);
        gl_FragColor = applyExplodeRim(res, vCardUv, vec3(0.96, 0.84, 0.52));
        return;
      }

      // --- ROLE 8: BOTTOM INK-GOLD CALLIGRAPHY NAMEPLATE BAR (ALWAYS 100% CRISP ABOVE L4 LOWER SKIRT!) ---
      if (uRole == 8) {
        if (vCardUv.y < 0.920 || alpha < 0.01) discard;
        vec3 col = baseRgb;
        vec3 N = sobelNormal(uv, 4.4);
        float specSharp = pow(max(dot(N, H), 0.0), 24.0);
        float lum = luma(baseRgb);
        col += vec3(1.0, 0.93, 0.68) * specSharp * 0.90 * smoothstep(0.10, 0.80, lum);
        float diagPos = vCardUv.x * 0.72 + vCardUv.y * 0.48;
        float blade = exp(-pow((diagPos - uSweep) * 13.0, 2.0));
        col += vec3(1.0, 0.97, 0.86) * blade * 1.30 * smoothstep(0.12, 0.70, lum);
        gl_FragColor = vec4(col * alpha, alpha);
        return;
      }

      // --- ROLE 3: TRUE BREAK-FRAME HERO L3 ---
      if (uRole == 3) {
        if (alpha < 0.004) discard;

        vec3 col = baseRgb;
        if (uFoilMode < 2 && uExplode < 0.5) {
          vec3 N = sobelNormal(uv, 3.8);
          vec2 etch = microEtchPattern(vCardUv);
          vec3 N_a = normalize(N + vec3(etch * 0.16, 0.0));
          float lum = luma(baseRgb);
          float spec = pow(max(dot(N_a, H), 0.0), 19.0);
          float edge = clamp(length(N.xy) * 2.6, 0.0, 1.0);

          // Optional Face-Safe Protection on L3 so character skin & eyes stay 100% pure
          __FACE1_GLSL__

          float phase = dot(N_a, V) * 2.4 + (vCardUv.x * 1.0 + vCardUv.y * 0.65) + uTilt.x * 1.35;
          vec3 foilCol = (uFoilMode == 0)
            ? mix(vec3(__L3_FOIL__), thinFilmSpectrum(phase), 0.72)
            : vec3(1.0, 0.86, 0.46);

          col += foilCol * spec * (0.34 + 0.66 * edge) * smoothstep(0.14, 0.85, lum) * faceSafe * 1.02;

          float diagPos = vCardUv.x * 0.72 + vCardUv.y * 0.48;
          float blade = exp(-pow((diagPos - uSweep) * 13.0, 2.0));
          col += vec3(0.88, 1.00, 0.92) * blade * (0.38 + 0.62 * edge) * faceSafe;
        }
        vec4 res = vec4(col * alpha, alpha);
        gl_FragColor = applyExplodeRim(res, vCardUv, vec3(__L3_RIM__));
        return;
      }

      // --- ROLE 11: TRUE BREAK-FRAME HERO L4 ---
      if (uRole == 11) {
        if (uExplode < 0.05) {
          // Tuck cliff rock neatly above bottom Song nameplate while preserving far-right Wind-Thunder Wing feather tip!
          float inRockSpan = 1.0 - smoothstep(0.76, 0.86, vCardUv.x);
          float botTuck = 1.0 - smoothstep(0.908, 0.938, vCardUv.y) * inRockSpan;
          float leftRockClip = 1.0 - (1.0 - smoothstep(0.044, 0.075, vCardUv.x)) * smoothstep(0.78, 0.86, vCardUv.y);
          alpha *= botTuck * leftRockClip;
        }
        if (alpha < 0.004) discard;

        vec3 col = baseRgb;
        if (uFoilMode < 2 && uExplode < 0.5) {
          vec3 N = sobelNormal(uv, 3.4);
          vec2 etch = microEtchPattern(vCardUv);
          vec3 N_a = normalize(N + vec3(etch * 0.14, 0.0));
          float lum = luma(baseRgb);
          float spec = pow(max(dot(N_a, H), 0.0), 20.0);
          float edge = clamp(length(N.xy) * 2.5, 0.0, 1.0);

          // Optional Face-Safe Protection on L4 so foreground face stays 100% crisp
          __FACE2_GLSL__

          float phase = dot(N_a, V) * 2.4 + (vCardUv.x * 1.0 + vCardUv.y * 0.65) + uTilt.x * 1.35;
          vec3 foilCol = (uFoilMode == 0)
            ? mix(vec3(1.0, 0.84, 0.48), thinFilmSpectrum(phase), 0.68)
            : vec3(1.0, 0.86, 0.48);

          col += foilCol * spec * (0.28 + 0.72 * edge) * smoothstep(0.16, 0.85, lum) * faceSafe * 0.88;

          float diagPos = vCardUv.x * 0.72 + vCardUv.y * 0.48;
          float blade = exp(-pow((diagPos - uSweep) * 13.0, 2.0));
          col += vec3(1.0, 0.94, 0.80) * blade * (0.32 + 0.68 * edge) * faceSafe;
        }
        vec4 res = vec4(col * alpha, alpha);
        gl_FragColor = applyExplodeRim(res, vCardUv, vec3(1.0, 0.48, 0.24));
        return;
      }

      // --- ROLE 4: EXTREME NEAR L5 FLOATING SPARKS / ATMOSPHERE (FEATHERED EDGES!) ---
      if (uExplode < 0.05) {
        float topFeather = smoothstep(0.032, 0.085, vCardUv.y);
        float botFeather = 1.0 - smoothstep(0.865, 0.932, vCardUv.y);
        float sideFeather = smoothstep(0.025, 0.068, vCardUv.x) * (1.0 - smoothstep(0.932, 0.975, vCardUv.x));
        alpha *= topFeather * botFeather * sideFeather;
      }
      if (alpha < 0.004) discard;
      float pulse = 0.92 + 0.12 * sin(uTime * 11.0 + vCardUv.x * 8.0);
      vec3 col = baseRgb * pulse;
      vec4 res = vec4(col * alpha, alpha);
      gl_FragColor = applyExplodeRim(res, vCardUv, vec3(1.0, 0.72, 0.38));
    }
  `;

  function compile(type, src) {
    const s = gl.createShader(type);
    gl.shaderSource(s, src);
    gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error('Shader error: ' + gl.getShaderInfoLog(s));
    return s;
  }
  const prog = gl.createProgram();
  gl.attachShader(prog, compile(gl.VERTEX_SHADER, VS_SRC));
  gl.attachShader(prog, compile(gl.FRAGMENT_SHADER, FS_SRC));
  gl.linkProgram(prog);
  gl.useProgram(prog);

  const loc = {
    aPos: gl.getAttribLocation(prog, 'aPos'),
    aUv: gl.getAttribLocation(prog, 'aUv'),
    uMvp: gl.getUniformLocation(prog, 'uMvp'),
    uUvShift: gl.getUniformLocation(prog, 'uUvShift'),
    uUvScale: gl.getUniformLocation(prog, 'uUvScale'),
    uTex: gl.getUniformLocation(prog, 'uTex'),
    uTexel: gl.getUniformLocation(prog, 'uTexel'),
    uRole: gl.getUniformLocation(prog, 'uRole'),
    uFoilMode: gl.getUniformLocation(prog, 'uFoilMode'),
    uTilt: gl.getUniformLocation(prog, 'uTilt'),
    uTime: gl.getUniformLocation(prog, 'uTime'),
    uCharge: gl.getUniformLocation(prog, 'uCharge'),
    uSweep: gl.getUniformLocation(prog, 'uSweep'),
    uExplode: gl.getUniformLocation(prog, 'uExplode'),
    uMirrorX: gl.getUniformLocation(prog, 'uMirrorX'),
    uFx: gl.getUniformLocation(prog, 'uFx'),
  };

  const CW = 0.50, CH = 0.50 * (16 / 9);
  const quadVerts = new Float32Array([
    -CW,  CH, 0,  0, 0,
     CW,  CH, 0,  1, 0,
    -CW, -CH, 0,  0, 1,
     CW, -CH, 0,  1, 1,
  ]);
  const quadBuf = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, quadBuf);
  gl.bufferData(gl.ARRAY_BUFFER, quadVerts, gl.STATIC_DRAW);

  // Isotropic Unit Square Buffer for 3D Volumetric Shockwave Discs & God-Ray Billboards
  const fxVerts = new Float32Array([
    -1,  1, 0,  0, 0,
     1,  1, 0,  1, 0,
    -1, -1, 0,  0, 1,
     1, -1, 0,  1, 1,
  ]);
  const fxQuadBuf = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, fxQuadBuf);
  gl.bufferData(gl.ARRAY_BUFFER, fxVerts, gl.STATIC_DRAW);

  // Forged Champagne-Gold 3D Slab Side Walls strictly tucked inside Oriental frame outer edges (x:0.045..0.955, y:0.038..0.962)
  const EW = CW * 0.904, EH_T = CH * 0.916, EH_B = -CH * 0.920, Z0 = -0.028, Z1 = 0.001;
  const sideVerts = new Float32Array([
     EW, EH_T, Z1, 0, 0,   EW, EH_T, Z0, 1, 0,   EW, EH_B, Z1, 0, 1,   EW, EH_B, Z0, 1, 1,
    -EW, EH_T, Z0, 0, 0,  -EW, EH_T, Z1, 1, 0,  -EW, EH_B, Z0, 0, 1,  -EW, EH_B, Z1, 1, 1,
    -EW, EH_T, Z0, 0, 0,   EW, EH_T, Z0, 1, 0,  -EW, EH_T, Z1, 0, 1,   EW, EH_T, Z1, 1, 1,
    -EW, EH_B, Z1, 0, 0,   EW, EH_B, Z1, 1, 0,  -EW, EH_B, Z0, 0, 1,   EW, EH_B, Z0, 1, 1,
  ]);
  const sideBuf = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, sideBuf);
  gl.bufferData(gl.ARRAY_BUFFER, sideVerts, gl.STATIC_DRAW);

  function m4Mul(a, b) {
    const o = new Float32Array(16);
    for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++)
      o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3];
    return o;
  }
  function m4Persp(fovRad, aspect, near, far) {
    const f = 1 / Math.tan(fovRad / 2), nf = 1 / (near - far);
    return new Float32Array([f / aspect,0,0,0, 0,f,0,0, 0,0,(far+near)*nf,-1, 0,0,2*far*near*nf,0]);
  }
  function m4Trans(x, y, z) { return new Float32Array([1,0,0,0, 0,1,0,0, 0,0,1,0, x,y,z,1]); }
  function m4Scale(sx, sy, sz) { return new Float32Array([sx,0,0,0, 0,sy,0,0, 0,0,sz,0, 0,0,0,1]); }
  function m4RotX(rad) { const c=Math.cos(rad), s=Math.sin(rad); return new Float32Array([1,0,0,0, 0,c,s,0, 0,-s,c,0, 0,0,0,1]); }
  function m4RotY(rad) { const c=Math.cos(rad), s=Math.sin(rad); return new Float32Array([c,0,-s,0, 0,1,0,0, s,0,c,0, 0,0,0,1]); }
  function m4RotZ(rad) { const c=Math.cos(rad), s=Math.sin(rad); return new Float32Array([c,s,0,0, -s,c,0,0, 0,0,1,0, 0,0,0,1]); }

  const textures = {}, texSizes = {};
  let loadedCount = 0;
  const texKeys = ['back', 'l1', 'l2', 'l3', 'frame', 'l4', 'l5'];
  texKeys.forEach(k => {
    const img = new Image();
    img.onload = () => {
      const t = gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D, t);
      gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img);
      textures[k] = t;
      texSizes[k] = [1 / img.width, 1 / img.height];
      loadedCount++;
    };
    img.src = ASSETS[k];
  });

  gl.enable(gl.BLEND);
  gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);

  function drawQuad(mvp, texKey, role, opts = {}) {
    gl.bindBuffer(gl.ARRAY_BUFFER, quadBuf);
    gl.enableVertexAttribArray(loc.aPos);
    gl.vertexAttribPointer(loc.aPos, 3, gl.FLOAT, false, 20, 0);
    gl.enableVertexAttribArray(loc.aUv);
    gl.vertexAttribPointer(loc.aUv, 2, gl.FLOAT, false, 20, 12);
    gl.uniformMatrix4fv(loc.uMvp, false, mvp);
    gl.uniform2f(loc.uUvShift, opts.shiftX || 0, opts.shiftY || 0);
    gl.uniform1f(loc.uUvScale, opts.uvScale || 1.0);
    gl.uniform1i(loc.uRole, role);
    gl.uniform1f(loc.uMirrorX, opts.mirrorX ? 1.0 : 0.0);
    if (texKey && textures[texKey]) {
      gl.activeTexture(gl.TEXTURE0);
      gl.bindTexture(gl.TEXTURE_2D, textures[texKey]);
      gl.uniform1i(loc.uTex, 0);
      const ts = texSizes[texKey];
      gl.uniform2f(loc.uTexel, ts[0] * 1.4, ts[1] * 1.4);
    }
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  }

  function drawSideWalls(mvp) {
    gl.bindBuffer(gl.ARRAY_BUFFER, sideBuf);
    gl.enableVertexAttribArray(loc.aPos);
    gl.vertexAttribPointer(loc.aPos, 3, gl.FLOAT, false, 20, 0);
    gl.enableVertexAttribArray(loc.aUv);
    gl.vertexAttribPointer(loc.aUv, 2, gl.FLOAT, false, 20, 12);
    gl.uniformMatrix4fv(loc.uMvp, false, mvp);
    gl.uniform1i(loc.uRole, 6);
    for (let i = 0; i < 4; i++) gl.drawArrays(gl.TRIANGLE_STRIP, i * 4, 4);
  }

  function drawFxQuad(mvp, role, fx0, fx1, fx2, fx3) {
    // Additive RGB light + proper premultiplied screen-alpha accumulation (zero white cutout rectangles!)
    gl.blendFuncSeparate(gl.ONE, gl.ONE, gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    gl.bindBuffer(gl.ARRAY_BUFFER, fxQuadBuf);
    gl.enableVertexAttribArray(loc.aPos);
    gl.vertexAttribPointer(loc.aPos, 3, gl.FLOAT, false, 20, 0);
    gl.enableVertexAttribArray(loc.aUv);
    gl.vertexAttribPointer(loc.aUv, 2, gl.FLOAT, false, 20, 12);
    gl.uniformMatrix4fv(loc.uMvp, false, mvp);
    gl.uniform2f(loc.uUvShift, 0, 0);
    gl.uniform1f(loc.uUvScale, 1.0);
    gl.uniform1i(loc.uRole, role);
    gl.uniform1f(loc.uMirrorX, 0.0);
    gl.uniform4f(loc.uFx, fx0, fx1, fx2, fx3);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
  }

  // ==============================================================
  // 3. VIEWPORT & SCREEN PROJECTION
  // ==============================================================
  let W = 1, H = 1, DPR = 1, camDist = 3.9;
  let cardScreenW = 300, cardScreenH = 533;

  function resize() {
    DPR = Math.min(window.devicePixelRatio || 1, 2);
    W = window.innerWidth; H = window.innerHeight;
    glCanvas.width = Math.round(W * DPR); glCanvas.height = Math.round(H * DPR);
    gl.viewport(0, 0, glCanvas.width, glCanvas.height);
    cvBack.width = Math.round(W * DPR); cvBack.height = Math.round(H * DPR);
    cvFront.width = Math.round(W * DPR); cvFront.height = Math.round(H * DPR);
    ctxB.setTransform(DPR, 0, 0, DPR, 0, 0);
    ctxF.setTransform(DPR, 0, 0, DPR, 0, 0);

    const aspect = W / H;
    const fov = 36 * Math.PI / 180;
    const tanHalf = Math.tan(fov / 2);
    const targetFracH = (W <= 540) ? 0.62 : 0.65;
    camDist = Math.max((CH / targetFracH) / tanHalf, (CW / (0.74 * aspect)) / tanHalf);
    cardScreenH = (CH / (camDist * tanHalf)) * H;
    cardScreenW = cardScreenH * (9 / 16);
  }
  resize();
  window.addEventListener('resize', resize);

  // ==============================================================
  // 4. SLOWER MONUMENTAL 4-BEAT REVEAL + 3.8s LASTING FOIL EMBERS
  // ==============================================================
  let state = 'sealed';
  let revealT0 = 0;
  let detonateFired = false;
  let slamFired = false;

  let isHoveringCard = false, isPressingSealed = false;
  let hoverCharge = 0, activeCharge = 0;
  let sweepPos = -2.0;

  let isExploded = false, targetExp = 0, curExp = 0;
  const foilLabels = ['幻彩 SAR', '炉石鎏金', '纯净原画'];
  let foilMode = 0;

  let flipDeg = 180, cardZBoost = 0, cardScale = 1.0;
  let targetYaw = 0, targetPitch = 0, curYaw = 0, curPitch = 0;
  let pointerActive = false, isDragging = false;
  let dragStartX = 0, dragStartY = 0, dragYaw = -36, dragPitch = 8;

  let gyroActive = false, gyroBound = false, gyroSeen = false;
  let baseBeta = null, baseGamma = null, lastGamma = 0;
  let toastTimer = null;

  let ripples = [], rippleCooldown = 0;
  let vortex3D = [];        // Beat 1 true 3D spiraling golden energy vortex sucked into the card!
  let volShockwaves = [];   // True 3D tilted WebGL volumetric plasma shockwave discs!
  let helixRibbons = [];    // True 3D orbiting golden dragon energy ribbons (occluded behind & in front of card!)
  let sparks3D = [];        // True 3D camera-rushing molten sparks!
  let shards3D = [];        // True 3D tumbling golden seal crystal/foil shards!
  let floatingEmbers = [];  // Long-lived swirling golden foil embers (3.5–4.8s!)
  let godRayLevel = 0, godRaySpread = 0.45, cardAuraLevel = 0;
  let flashAlpha = 0, anamorphicAlpha = 0, bannerFlareAlpha = 0, shakeAmp = 0;

  // Exact 3D World -> 2D Screen Projector matching WebGL 36-deg FOV camera!
  function project3D(wx, wy, wz, cx, cy) {
    const zCam = camDist - wz;
    if (zCam < 0.25) return null;
    const f = (H * 0.5) / Math.tan(18 * Math.PI / 180);
    const s = f / zCam;
    return { x: cx + wx * s, y: cy - wy * s, s, zCam };
  }

  function showToast(msg, ms = 2400) {
    toastEl.textContent = msg;
    toastEl.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toastEl.classList.remove('show'), ms);
  }

  function spawnContourRipple(hot) {
    ripples.push({
      age: 0, life: hot ? 0.85 : 1.45, hot: !!hot,
      w0: cardScreenW * 0.94, h0: cardScreenH * 0.94,
    });
  }

  function spawnImplosionFilaments() {
    vortex3D = [];
    for (let i = 0; i < 110; i++) {
      const ang = Math.random() * Math.PI * 2;
      const r0 = 1.25 + Math.random() * 1.45;
      const z0 = -1.1 + Math.random() * 2.2;
      const delay = Math.random() * 0.50;
      vortex3D.push({
        ang, r: r0, r0, z: z0, z0, delay,
        spin: (i % 2 === 0 ? 1 : -1) * (3.2 + Math.random() * 3.0),
        speed: r0 / (0.30 + Math.random() * 0.18),
        w: 1.0 + Math.random() * 2.2,
        hot: i % 3 === 0,
      });
    }
  }

  function triggerSuperShockwave() {
    flashAlpha = 0.78;
    anamorphicAlpha = 0.92;
    godRayLevel = 1.05;
    godRaySpread = 0.34;
    cardAuraLevel = 1.15;
    shakeAmp = 26.0;

    // 1) THREE CROSSING TRUE 3D TILTED WEBGL VOLUMETRIC GOLDEN SHOCKWAVE DISCS!
    // Negative rotX tilts the front rim LOWER & TOWARD camera (true Hearthstone tabletop 3D perspective!)
    volShockwaves = [
      { age: 0, life: 1.38, delay: 0.00, rotX: -62 * Math.PI / 180, rotZ: -14 * Math.PI / 180, scale: 4.5, yOff:  0.00, intensity: 1.15, seed: 1.3 },
      { age: 0, life: 1.42, delay: 0.09, rotX:  48 * Math.PI / 180, rotZ:  26 * Math.PI / 180, scale: 4.1, yOff:  0.02, intensity: 0.90, seed: 4.7 },
      { age: 0, life: 1.55, delay: 0.24, rotX: -68 * Math.PI / 180, rotZ:   9 * Math.PI / 180, scale: 3.9, yOff: -0.08, intensity: 0.78, seed: 8.1 },
    ];

    // 2) THREE TRUE 3D ORBITING GOLDEN DRAGON ENERGY RIBBONS (PASS BEHIND & IN FRONT OF FLIPPING CARD!)
    helixRibbons = [];
    for (let k = 0; k < 3; k++) {
      helixRibbons.push({
        age: 0, life: 2.15 + k * 0.18,
        baseAng: (k * Math.PI * 2) / 3,
        dir: k === 1 ? -1 : 1,
        speed: 4.8 + k * 0.75,
        tiltZ: (k - 1) * 0.38,
        trail: [],
      });
    }

    // 3) 210 TRUE 3D CAMERA-RUSHING MOLTEN SPARKS (SOME ZIP RIGHT PAST THE LENS!)
    sparks3D = [];
    for (let i = 0; i < 210; i++) {
      const theta = Math.random() * Math.PI * 2;
      const phi = Math.acos(2 * Math.random() - 1);
      const spd = 1.3 + Math.pow(Math.random(), 0.65) * 4.6;
      const vx = Math.sin(phi) * Math.cos(theta) * spd;
      const vy = Math.sin(phi) * Math.sin(theta) * spd;
      // Bias Z outward toward the viewer camera for mind-blowing 3D depth rush!
      const vz = (Math.cos(phi) * 0.75 + 0.58) * spd;
      sparks3D.push({
        x: (Math.random() - 0.5) * 0.18, y: (Math.random() - 0.5) * 0.28, z: (Math.random() - 0.5) * 0.15,
        vx, vy, vz,
        w: 0.9 + Math.random() * 2.1,
        life: 0.95 + Math.random() * 1.45,
        age: 0,
        hot: i % 3 === 0,
      });
    }

    // 4) 44 TRUE 3D TUMBLING GOLDEN SEAL FOIL SHARDS FLYING OUTWARD IN PERSPECTIVE!
    shards3D = [];
    for (let i = 0; i < 44; i++) {
      const ang = Math.random() * Math.PI * 2;
      const spd = 0.85 + Math.random() * 2.6;
      shards3D.push({
        x: (Math.random() - 0.5) * 0.35, y: (Math.random() - 0.5) * 0.55, z: (Math.random() - 0.5) * 0.15,
        vx: Math.cos(ang) * spd, vy: Math.sin(ang) * spd + 0.35, vz: 0.65 + Math.random() * 2.2,
        rx: Math.random() * 6.28, ry: Math.random() * 6.28,
        vrx: (Math.random() - 0.5) * 14, vry: (Math.random() - 0.5) * 14,
        sz: 0.022 + Math.random() * 0.040,
        life: 1.5 + Math.random() * 1.4,
        age: 0,
      });
    }

    // 5) 120 LONG-LIVED SWIRLING GOLDEN FOIL EMBERS (LASTING 3.5–4.8 FULL SECONDS!)
    floatingEmbers = [];
    const cx = W * 0.5, cy = H * 0.49;
    for (let i = 0; i < 120; i++) {
      const ang = Math.random() * Math.PI * 2;
      const rad = 20 + Math.random() * Math.max(cardScreenW, cardScreenH) * 0.64;
      floatingEmbers.push({
        x: cx + Math.cos(ang) * rad,
        y: cy + Math.sin(ang) * rad,
        vx: Math.cos(ang) * (22 + Math.random() * 62),
        vy: -24 - Math.random() * 60,
        r: 1.0 + Math.random() * 2.4,
        ph: Math.random() * Math.PI * 2,
        life: 3.3 + Math.random() * 1.6,
        age: 0,
        gold: i % 5 !== 0,
      });
    }
  }

  function triggerSlamShockwave() {
    shakeAmp = 14.0;
    bannerFlareAlpha = 0.86;
    godRayLevel = Math.max(godRayLevel, 0.78);
    cardAuraLevel = Math.max(cardAuraLevel, 0.88);
    // Heavy horizontal 3D mythic deity-slam shockwave disc (rotX=-72 deg: front rim sweeps LOWER & CLOSER toward camera!)
    volShockwaves.push({
      age: 0, life: 1.32, delay: 0.0,
      rotX: -72 * Math.PI / 180, rotZ: 0.0,
      scale: 4.6, yOff: -0.62, intensity: 1.05, seed: 11.4,
    });
  }

  function spawnClashMiniBurst() {
    volShockwaves.push({
      age: 0, life: 0.85, delay: 0.0,
      rotX: 54 * Math.PI / 180, rotZ: -20 * Math.PI / 180,
      scale: 2.6, yOff: 0.02, intensity: 1.05, seed: 15.2,
    });
    anamorphicAlpha = Math.max(anamorphicAlpha, 0.58);
    for (let i = 0; i < 65; i++) {
      const ang = Math.random() * Math.PI * 2;
      const spd = 1.1 + Math.random() * 2.6;
      sparks3D.push({
        x: (Math.random() - 0.5) * 0.10, y: (Math.random() - 0.5) * 0.12, z: 0.18,
        vx: Math.cos(ang) * spd, vy: Math.sin(ang) * spd, vz: 0.4 + Math.random() * 1.8,
        w: 1.0 + Math.random() * 1.6, life: 0.65 + Math.random() * 0.65, age: 0, hot: i % 2 === 0,
      });
    }
  }

  function startReveal() {
    if (state !== 'sealed') return;
    stopAllAudio();
    unlockAudioInGesture(true);
    state = 'revealing';
    revealT0 = performance.now();
    detonateFired = false;
    slamFired = false;
    isHoveringCard = false; isPressingSealed = false;
    body.classList.add('is-revealing');

    setHoverHum(0);
    if (ASSETS.audioReveal) playKey('reveal', true);
    else playProceduralRevealSynth();
    spawnImplosionFilaments();
    if (navigator.vibrate) { try { navigator.vibrate([50, 880, 180]); } catch (_) {} }
  }

  function resetToSealed() {
    stopAllAudio();
    state = 'sealed';
    isExploded = false; targetExp = 0;
    btnExplode.classList.remove('is-on');
    body.classList.remove('is-revealing', 'is-revealed', 'banner-on');
    legendBanner.classList.remove('show');
    volShockwaves = []; helixRibbons = []; sparks3D = []; shards3D = []; vortex3D = [];
    godRayLevel = 0; cardAuraLevel = 0; anamorphicAlpha = 0; bannerFlareAlpha = 0;
    targetYaw = 0; targetPitch = 0;
    sweepPos = -2.0;
    showToast('已重新封印 · 点击卡背再抽「绝世神话」！', 2200);
  }

  tapHint.addEventListener('click', (e) => { e.stopPropagation(); startReveal(); });
  btnRedraw.addEventListener('click', (e) => { e.stopPropagation(); resetToSealed(); });
  btnDialogue.addEventListener('click', (e) => {
    e.stopPropagation();
    stopAllAudio();
    playClashDialogue(true);
  });

  btnExplode.addEventListener('click', (e) => {
    e.stopPropagation();
    isExploded = !isExploded;
    targetExp = isExploded ? 1 : 0;
    btnExplode.classList.toggle('is-on', isExploded);
    if (isExploded) {
      dragYaw = -36; dragPitch = 8;
      targetYaw = dragYaw; targetPitch = dragPitch;
      showToast('已展开 7 层实体结构（卡背 · 5 层原生透明拆层 · 错金银典藏卡框）');
    } else {
      targetYaw = 0; targetPitch = 0;
    }
  });

  btnFoil.addEventListener('click', (e) => {
    e.stopPropagation();
    foilMode = (foilMode + 1) % 3;
    btnFoil.textContent = foilLabels[foilMode];
    btnFoil.classList.toggle('is-on', foilMode !== 2);
    sweepPos = -0.35;
    showToast(`卡面折光工艺：${foilLabels[foilMode]}`);
  });

  // Gyroscope
  function handleOrientation(ev) {
    if (ev.gamma === null || ev.beta === null) return;
    gyroSeen = true;
    if (!gyroActive) { gyroActive = true; btnGyro.classList.add('is-on'); btnGyro.textContent = '已感应'; }
    let g = ev.gamma, b = ev.beta;
    if (Math.abs(b) > 82) g = lastGamma; else lastGamma = g;
    if (baseBeta === null) { baseBeta = b; baseGamma = g; }
    baseBeta += (b - baseBeta) * 0.0028; baseGamma += (g - baseGamma) * 0.0028;
    const dg = Math.max(-22, Math.min(22, g - baseGamma)) / 22;
    const db = Math.max(-22, Math.min(22, b - baseBeta)) / 22;
    if (isDragging || state !== 'revealed') return;
    if (!isExploded) { targetYaw = dg * 25.0; targetPitch = -db * 18.0; }
    else { targetYaw = dragYaw + dg * 22; targetPitch = dragPitch - db * 14; }
  }
  function startGyro(fromClick = true) {
    if (!gyroBound) { window.addEventListener('deviceorientation', handleOrientation, true); gyroBound = true; }
    baseBeta = null; baseGamma = null; gyroSeen = false;
    setTimeout(() => {
      if (!gyroSeen && fromClick) showToast(window.isSecureContext ? '当前设备未返回陀螺仪，滑动即可看金属虹彩' : '需通过局域网 HTTPS 扫码打开才解锁真机陀螺仪', 3200);
    }, 900);
  }
  if (window.isSecureContext && typeof DeviceOrientationEvent !== 'undefined' && typeof DeviceOrientationEvent.requestPermission !== 'function') {
    window.addEventListener('deviceorientation', (ev) => {
      if (ev.gamma !== null && ev.beta !== null && !gyroBound) { startGyro(false); handleOrientation(ev); }
    }, { once: true });
  }
  btnGyro.addEventListener('click', (e) => {
    e.stopPropagation();
    if (gyroActive) { gyroActive = false; btnGyro.classList.remove('is-on'); btnGyro.textContent = '感应'; showToast('已关闭重力感应'); return; }
    if (typeof DeviceOrientationEvent === 'undefined') { showToast('当前设备无陀螺仪，移动鼠标体验实体闪卡折光'); return; }
    if (!window.isSecureContext) { showToast('需通过局域网 HTTPS 扫码打开才能解锁陀螺仪', 3400); return; }
    if (typeof DeviceOrientationEvent.requestPermission === 'function') {
      DeviceOrientationEvent.requestPermission().then(r => {
        if (r === 'granted') { startGyro(true); showToast('真机重力感应已开启，轻轻晃动手机！'); }
        else showToast('请刷新后点击「允许」开启陀螺仪', 3000);
      }).catch(() => showToast('请在 Safari / 微信 HTTPS 页面授权', 3000));
    } else { startGyro(true); showToast('真机重力感应已开启，轻轻晃动手机！'); }
  });

  // Pointer Interaction
  function isPointOverCard(x, y) {
    return Math.abs(x - W * 0.5) <= cardScreenW * 0.58 && Math.abs(y - H * 0.49) <= cardScreenH * 0.56;
  }
  function updateTiltFromPoint(x, y) {
    const cx = Math.max(-1, Math.min(1, (x - W * 0.5) / (cardScreenW * 0.65)));
    const cy = Math.max(-1, Math.min(1, (y - H * 0.49) / (cardScreenH * 0.65)));
    targetYaw = cx * 22.0; targetPitch = -cy * 16.5;
  }

  let downX = 0, downY = 0, touchStartX = 0, touchStartY = 0;
  // Unlock Web Audio right on first touchstart for iOS Safari / WeChat zero-latency playback
  glCanvas.addEventListener('touchstart', (e) => {
    unlockAudioInGesture(false);
    if (e.touches && e.touches[0]) {
      touchStartX = e.touches[0].clientX;
      touchStartY = e.touches[0].clientY;
    }
  }, { passive: true });
  // Only block scroll during real drag (or when revealed); never eat a quick mobile tap on sealed card!
  glCanvas.addEventListener('touchmove', (e) => {
    if (state !== 'sealed') { e.preventDefault(); return; }
    if (e.touches && e.touches[0]) {
      if (Math.hypot(e.touches[0].clientX - touchStartX, e.touches[0].clientY - touchStartY) > 12) {
        e.preventDefault();
      }
    }
  }, { passive: false });
  glCanvas.addEventListener('pointerdown', (e) => {
    unlockAudioInGesture(false);
    downX = e.clientX; downY = e.clientY;
    if (state === 'sealed') {
      if (isPointOverCard(e.clientX, e.clientY)) { isPressingSealed = true; isHoveringCard = true; spawnContourRipple(true); }
      return;
    }
    if (state !== 'revealed') return;
    isDragging = true; pointerActive = true;
    dragStartX = e.clientX; dragStartY = e.clientY;
    try { glCanvas.setPointerCapture(e.pointerId); } catch (_) {}
    if (!isExploded) updateTiltFromPoint(e.clientX, e.clientY);
  });
  glCanvas.addEventListener('pointermove', (e) => {
    if (state === 'sealed') {
      const over = isPointOverCard(e.clientX, e.clientY);
      if (over && !isHoveringCard) { ensureAudio(); spawnContourRipple(true); }
      isHoveringCard = over;
      if (e.pointerType === 'mouse' && over) { pointerActive = true; updateTiltFromPoint(e.clientX, e.clientY); }
      else if (e.pointerType === 'mouse') { pointerActive = false; }
      return;
    }
    if (state !== 'revealed') return;
    if (isDragging && isExploded) {
      dragYaw = Math.max(-72, Math.min(72, dragYaw + (e.clientX - dragStartX) * 0.42));
      dragPitch = Math.max(-36, Math.min(36, dragPitch - (e.clientY - dragStartY) * 0.32));
      dragStartX = e.clientX; dragStartY = e.clientY;
      targetYaw = dragYaw; targetPitch = dragPitch;
      return;
    }
    if (!isExploded && (isDragging || e.pointerType === 'mouse')) { pointerActive = true; updateTiltFromPoint(e.clientX, e.clientY); }
  });
  glCanvas.addEventListener('pointerup', (e) => {
    if (state === 'sealed') {
      isPressingSealed = false;
      return;
    }
    isDragging = false;
    if (!isExploded && !gyroActive) pointerActive = false;
  });
  // Trigger sealed card draw strictly inside a genuine trusted 'click' gesture so iOS Safari & WeChat ALWAYS allow audio!
  glCanvas.addEventListener('click', (e) => {
    if (state !== 'sealed') return;
    if (Math.hypot(e.clientX - downX, e.clientY - downY) < 40 && isPointOverCard(e.clientX, e.clientY)) {
      startReveal();
    }
  });
  glCanvas.addEventListener('pointerleave', (e) => {
    isHoveringCard = false; isPressingSealed = false;
    if (e.pointerType === 'mouse' && !isDragging) pointerActive = false;
  });

  // ==============================================================
  // 5. 60FPS MAIN RENDER LOOP
  // ==============================================================
  const tStart = performance.now();
  let lastMs = tStart;

  function tick(now) {
    const dt = Math.min(0.05, (now - lastMs) / 1000);
    lastMs = now;
    const t = (now - tStart) / 1000;

    let shakeX = 0, shakeY = 0;
    let aimYaw = targetYaw, aimPitch = targetPitch;
    let cardBobY = 0;

    if (state === 'sealed') {
      const wantCharge = isPressingSealed ? 1.30 : (isHoveringCard ? 0.96 : 0.0);
      hoverCharge += (wantCharge - hoverCharge) * Math.min(1, dt * 7.5);
      activeCharge = hoverCharge;
      setHoverHum(hoverCharge);

      flipDeg += (180 - flipDeg) * 0.16;
      cardZBoost += (hoverCharge * 0.26 - cardZBoost) * 0.14;
      cardScale += ((1.0 + hoverCharge * 0.04) - cardScale) * 0.14;
      cardBobY = Math.sin(t * (2.0 + hoverCharge * 2.2)) * (0.022 * (1 - hoverCharge * 0.4));

      if (!pointerActive) { aimYaw = Math.sin(t * 0.9) * 8.5; aimPitch = Math.cos(t * 1.1) * 5.0; }
      if (hoverCharge > 0.05) {
        const str = hoverCharge * hoverCharge;
        shakeX = (Math.sin(t * 55.0) * 0.65 + Math.sin(t * 91.0) * 0.35) * 4.8 * str;
        shakeY = (Math.cos(t * 63.0) * 0.65 + Math.cos(t * 99.0) * 0.35) * 4.2 * str;
        aimYaw += Math.sin(t * 46.0) * 2.8 * str;
        aimPitch += Math.cos(t * 52.0) * 2.1 * str;
      }

      rippleCooldown -= dt;
      if (rippleCooldown <= 0) {
        spawnContourRipple(hoverCharge > 0.25);
        rippleCooldown = hoverCharge > 0.25 ? (0.30 - hoverCharge * 0.10) : 1.40;
      }

    // --- MONUMENTAL SLOWER 4-BEAT HEARTHSTONE REVEAL (2.85s TOTAL!) ---
    } else if (state === 'revealing') {
      const e = (now - revealT0) / 1000;

      if (e < 0.92) {
        // BEAT 1 (0.00–0.92s): Synced to Chinese War-Drum Roll & Longquan Sword Unsheathe!
        const p = e / 0.92;
        const p2 = p * p;
        flipDeg = 180 + Math.sin(e * (55 + p * 65)) * 5.5 * p;
        cardScale = 1.04 - p2 * 0.21;
        cardZBoost = 0.22 - p2 * 0.48;
        activeCharge = 1.0 + p2 * 3.4;
        cardAuraLevel = Math.max(cardAuraLevel, 0.28 + p2 * 1.25);
        godRayLevel = Math.max(godRayLevel, p2 * 0.48);
        godRaySpread = 0.35 + p2 * 0.20;
        const amp = 4.5 + p2 * 20.0;
        shakeX = (Math.random() - 0.5) * 2 * amp;
        shakeY = (Math.random() - 0.5) * 2 * amp;
        aimYaw = 0; aimPitch = 0;

      } else if (e < 0.98) {
        // 60ms BREATHLESS HIT-STOP FREEZE right on the 0.98s Bronze Gong + War-Drum Detonation + '哇——！'
        if (!detonateFired) {
          detonateFired = true;
          triggerSuperShockwave();
        }
        flipDeg = 180;
        cardScale = 0.83;
        cardZBoost = -0.26;
        activeCharge = 4.4;

      } else if (e < 2.38) {
        // BEAT 2 & 3 (0.98–2.38s): 1.40 FULL SECONDS of Heroic Airborne Flip gliding right on the Guzheng Glissando!
        const p = (e - 0.98) / 1.40;
        const easeFlip = 1.0 - Math.pow(1.0 - p, 2.75);
        flipDeg = 180 * (1.0 - easeFlip);
        cardZBoost = Math.sin(Math.min(1, p * 1.1) * Math.PI) * 0.62 + (1 - p) * 0.14;
        cardScale = 0.88 + easeFlip * 0.18;
        activeCharge = Math.max(0, 2.8 * (1 - p * 2.2));
        aimYaw = 0; aimPitch = 5.5 * Math.sin(p * Math.PI);

      } else {
        // BEAT 4 (2.38s+): Heavy Collector Slam RIGHT ON the Temple Bronze Bell + '绝世……神话！！'
        if (!slamFired) {
          slamFired = true;
          triggerSlamShockwave();
          sweepPos = -0.45;
          body.classList.add('banner-on');
          legendBanner.classList.add('show');
          dialogueTimers.push(setTimeout(() => {
            legendBanner.classList.remove('show');
            body.classList.remove('banner-on');
          }, 2350));
          // Auto-trigger optional character dialogue right as the reveal reverb settles
          dialogueTimers.push(setTimeout(() => {
            if (state === 'revealed') playClashDialogue(false);
          }, 2680));
        }
        const p = Math.min(1, (e - 2.38) / 0.48);
        const slamEase = 1.0 - Math.pow(1.0 - p, 3.0);
        flipDeg = 0;
        cardZBoost = 0.14 * (1 - slamEase);
        cardScale = 1.06 - 0.06 * slamEase;
        activeCharge = 0;
        if (p >= 1.0) {
          state = 'revealed';
          body.classList.remove('is-revealing');
          body.classList.add('is-revealed');
        }
      }

    } else {
      flipDeg += (0 - flipDeg) * 0.16;
      cardZBoost += (0 - cardZBoost) * 0.12;
      cardScale += (1.0 - cardScale) * 0.12;
      activeCharge = 0;
      if (!isDragging && !pointerActive && !gyroActive) {
        if (!isExploded) { aimYaw = Math.sin(t * 0.78) * 12.5; aimPitch = Math.sin(t * 1.15) * 7.5; }
        else { aimYaw = dragYaw + Math.sin(t * 0.55) * 11.0; aimPitch = dragPitch + Math.cos(t * 0.72) * 4.0; }
      }
    }

    if (shakeAmp > 0.15) {
      shakeX += (Math.random() - 0.5) * 2 * shakeAmp;
      shakeY += (Math.random() - 0.5) * 2 * shakeAmp;
      shakeAmp *= Math.pow(0.014, dt);
    } else { shakeAmp = 0; }

    // Luxurious slower silk diagonal blade sweep (1.3s across card)
    if (sweepPos < 2.2 && sweepPos > -1.5) sweepPos += dt * 0.95;

    curYaw += (aimYaw - curYaw) * 0.11;
    curPitch += (aimPitch - curPitch) * 0.11;
    curExp += (targetExp - curExp) * 0.088;

    const normTiltX = Math.max(-1, Math.min(1, curYaw / 22));
    const normTiltY = Math.max(-1, Math.min(1, curPitch / 18));
    root.style.setProperty('--bg-x', `${(50 + normTiltX * 14).toFixed(1)}%`);
    root.style.setProperty('--bg-y', `${(48 - normTiltY * 12).toFixed(1)}%`);

    // Decay volumetric god-rays, card molten fire aura & lens flares smoothly
    if (state !== 'revealing') {
      godRayLevel *= Math.pow(0.28, dt);
      cardAuraLevel *= Math.pow(0.32, dt);
      if (state === 'sealed') cardAuraLevel = Math.max(cardAuraLevel, hoverCharge * 0.38);
    } else {
      godRayLevel *= Math.pow(0.62, dt);
      cardAuraLevel *= Math.pow(0.70, dt);
      godRaySpread = Math.min(1.05, godRaySpread + dt * 0.65);
    }
    if (godRayLevel < 0.005) godRayLevel = 0;
    if (cardAuraLevel < 0.005) cardAuraLevel = 0;
    anamorphicAlpha *= Math.pow(0.025, dt); if (anamorphicAlpha < 0.005) anamorphicAlpha = 0;
    bannerFlareAlpha *= Math.pow(0.04, dt); if (bannerFlareAlpha < 0.005) bannerFlareAlpha = 0;

    // Advance 3D Volumetric WebGL Shockwave Discs
    for (let i = volShockwaves.length - 1; i >= 0; i--) {
      const sw = volShockwaves[i];
      if (sw.delay > 0) { sw.delay -= dt; continue; }
      sw.age += dt;
      if (sw.age >= sw.life) volShockwaves.splice(i, 1);
    }

    // --- RENDER WEBGL 3D CARD + TRUE 3D VOLUMETRIC SHOCKWAVES & GOD-RAYS ---
    gl.clearColor(0, 0, 0, 0);
    gl.clear(gl.COLOR_BUFFER_BIT);

    if (loadedCount >= texKeys.length) {
      const proj = m4Persp(36 * Math.PI / 180, W / H, 0.1, 30.0);
      const totalRotYRad = (flipDeg + curYaw) * Math.PI / 180;
      const totalRotXRad = curPitch * Math.PI / 180;
      const effScale = cardScale * (1.0 - curExp * 0.18);

      const camShakeX = (shakeX / Math.max(1, W)) * 1.25;
      const camShakeY = -(shakeY / Math.max(1, H)) * 1.25;
      const view = m4Trans(camShakeX, 0.015 + cardBobY + camShakeY, -camDist + cardZBoost);
      let rigM = m4Mul(view, m4RotX(totalRotXRad));
      rigM = m4Mul(rigM, m4RotY(totalRotYRad));
      rigM = m4Mul(rigM, m4Scale(effScale, effScale, effScale));
      const baseMvp = m4Mul(proj, rigM);

      gl.uniform1i(loc.uFoilMode, foilMode);
      gl.uniform2f(loc.uTilt, normTiltX, normTiltY);
      gl.uniform1f(loc.uTime, t);
      gl.uniform1f(loc.uCharge, activeCharge);
      gl.uniform1f(loc.uSweep, sweepPos);
      gl.uniform1f(loc.uExplode, curExp);

      // PASS A (BEHIND CARD): Volumetric Rotating Hearthstone God-Rays + Molten Card Fire Halo
      if (godRayLevel > 0.01 || cardAuraLevel > 0.01) {
        const bgBillboard = m4Mul(proj, m4Mul(view, m4Mul(m4Trans(0, 0, -0.16), m4Scale(3.10 * effScale, 3.10 * effScale, 1.0))));
        drawFxQuad(bgBillboard, 10, godRayLevel, cardAuraLevel, godRaySpread, 0.0);
      }

      // PASS B (BEHIND CARD): Back Half of Every 3D Tilted Volumetric Turbulent Golden Shockwave Disc!
      // Note right-handed m4RotX(+a): y=+1 (uv.y=0) tilts to +Z (FRONT), y=-1 (uv.y=1) tilts to -Z (BACK)!
      for (const sw of volShockwaves) {
        if (sw.delay > 0) continue;
        const p = sw.age / sw.life;
        const easeR = 1.0 - Math.pow(1.0 - p, 2.35);
        const fade = Math.pow(1.0 - p, 1.35) * sw.intensity;
        let sm = m4Mul(view, m4Trans(0, sw.yOff, 0));
        sm = m4Mul(sm, m4RotZ(sw.rotZ));
        sm = m4Mul(sm, m4RotX(sw.rotX));
        sm = m4Mul(sm, m4Scale(sw.scale, sw.scale, 1.0));
        const backMode = sw.rotX >= 0 ? -2.0 : -1.0;
        drawFxQuad(m4Mul(proj, sm), 9, easeR, fade, backMode, sw.seed);
      }

      const frontFacing = Math.cos(totalRotYRad) >= 0;

      if (!frontFacing) {
        if (curExp < 0.1) drawSideWalls(baseMvp);
        const backZ = -0.028 - curExp * 0.72;
        drawQuad(m4Mul(baseMvp, m4Trans(0, 0, backZ)), 'back', 0, { mirrorX: true, uvScale: 1.0 });
      } else {
        if (curExp < 0.08) {
          drawSideWalls(baseMvp);
          drawQuad(m4Mul(baseMvp, m4Trans(0, 0, 0.001)), null, 7);
        } else {
          drawQuad(m4Mul(baseMvp, m4Trans(0, 0, -0.78 * curExp)), 'back', 0, { mirrorX: true });
        }

        const pFactor = (1.0 - curExp) * 0.022;
        const zL = [
          0.004 * (1 - curExp) + (-0.54) * curExp, // L1 Far Background
          0.036 * (1 - curExp) + (-0.30) * curExp, // L2 Mid-Back Atmosphere / Halo
          0.072 * (1 - curExp) + (-0.06) * curExp, // Oriental Gold-Inlay Collector Frame
          0.128 * (1 - curExp) + ( 0.18) * curExp, // L3 Break-Frame Hero Layer A
          0.194 * (1 - curExp) + ( 0.42) * curExp, // L4 Break-Frame Hero Layer B
          0.264 * (1 - curExp) + ( 0.66) * curExp, // L5 Extreme Near Sparks / Embers
        ];

        drawQuad(m4Mul(baseMvp, m4Trans(0, 0, zL[0])), 'l1', 1, { shiftX:  normTiltX * pFactor * 1.1, shiftY: -normTiltY * pFactor * 0.9, uvScale: 1.08 * (1 - curExp) + curExp });
        drawQuad(m4Mul(baseMvp, m4Trans(0, 0, zL[1])), 'l2', 1, { shiftX:  normTiltX * pFactor * 0.55, shiftY: -normTiltY * pFactor * 0.45, uvScale: 1.07 * (1 - curExp) + curExp });

        // Oriental Gold-Inlay Collector Frame (sits cleanly behind L3/L4 break-frame elements!)
        drawQuad(m4Mul(baseMvp, m4Trans(0, 0, zL[2])), 'frame', 2, { uvScale: 1.0 });

        // Dynamic 3D Cast Shadow of L3 Break-Frame Hero onto Collector Frame
        if (curExp < 0.05) {
          drawQuad(m4Mul(baseMvp, m4Trans(-normTiltX * 0.024 - 0.010, normTiltY * 0.020 - 0.016, zL[2] + 0.005)), 'l3', 5, { uvScale: 1.03 });
        }

        // L3 Break-Frame Hero Layer A
        drawQuad(m4Mul(baseMvp, m4Trans(0, 0, zL[3])), 'l3', 3, { shiftX: -normTiltX * pFactor * 0.35, shiftY: normTiltY * pFactor * 0.30, uvScale: 1.04 * (1 - curExp) + curExp });

        // L4 Break-Frame Hero Layer B
        drawQuad(m4Mul(baseMvp, m4Trans(0, 0, zL[4])), 'l4', 11, { shiftX: -normTiltX * pFactor * 0.90, shiftY: normTiltY * pFactor * 0.72, uvScale: 1.03 * (1 - curExp) + curExp });

        // Crisp Front Nameplate Bar drawn in painter's order above L4 while staying flush with the frame mid-flip
        if (curExp < 0.05) {
          drawQuad(m4Mul(baseMvp, m4Trans(0, 0, zL[2] + 0.002)), 'frame', 8, { uvScale: 1.0 });
        }

        // L5 Extreme Near Break-Frame Sparks & Atmosphere
        drawQuad(m4Mul(baseMvp, m4Trans(0, 0, zL[5])), 'l5', 4, { shiftX: -normTiltX * pFactor * 1.45, shiftY: normTiltY * pFactor * 1.15, uvScale: 1.04 * (1 - curExp) + curExp });
      }

      // PASS C (IN FRONT OF CARD): Front Half of Every 3D Tilted Volumetric Shockwave Disc sweeping right toward camera!
      for (const sw of volShockwaves) {
        if (sw.delay > 0) continue;
        const p = sw.age / sw.life;
        const easeR = 1.0 - Math.pow(1.0 - p, 2.35);
        const fade = Math.pow(1.0 - p, 1.35) * sw.intensity;
        let sm = m4Mul(view, m4Trans(0, sw.yOff, 0));
        sm = m4Mul(sm, m4RotZ(sw.rotZ));
        sm = m4Mul(sm, m4RotX(sw.rotX));
        sm = m4Mul(sm, m4Scale(sw.scale, sw.scale, 1.0));
        const frontMode = sw.rotX >= 0 ? 1.0 : 2.0;
        drawFxQuad(m4Mul(proj, sm), 9, easeR, fade, frontMode, sw.seed);
      }
    }

    // --- RENDER TRUE 3D PERSPECTIVE RIBBONS, SHARDS & CINEMA FLARES ---
    ctxB.clearRect(0, 0, W, H);
    ctxF.clearRect(0, 0, W, H);
    const cx = W * 0.5 + shakeX, cy = H * 0.49 + shakeY;

    // 1. Rear Golden Contour Ripples (Sealed Hover)
    for (let i = ripples.length - 1; i >= 0; i--) {
      const rp = ripples[i];
      rp.age += dt;
      if (rp.age >= rp.life) { ripples.splice(i, 1); continue; }
      const p = rp.age / rp.life;
      const ease = 1.0 - Math.pow(1.0 - p, 2.2);
      const grow = 1.0 + ease * (rp.hot ? 0.36 : 0.22);
      const rw = rp.w0 * grow, rh = rp.h0 * grow;
      const alpha = Math.sin(p * Math.PI) * (rp.hot ? 0.82 : 0.32);
      ctxB.save();
      ctxB.strokeStyle = rp.hot ? `rgba(__RIPPLE_HOT__, ${alpha.toFixed(3)})` : `rgba(__RIPPLE_IDLE__, ${alpha.toFixed(3)})`;
      ctxB.lineWidth = (rp.hot ? 2.6 : 1.5) * (1.0 - p * 0.55);
      ctxB.shadowBlur = rp.hot ? 20 : 10;
      ctxB.shadowColor = 'rgba(__RIPPLE_GLOW__, 0.85)';
      ctxB.beginPath();
      ctxB.roundRect(cx - rw * 0.5, cy - rh * 0.5, rw, rh, 18 * grow);
      ctxB.stroke();
      ctxB.restore();
    }

    // 2. Beat 1 True 3D Spiraling Golden Vortex Filaments sucked into Third Eye!
    for (let i = vortex3D.length - 1; i >= 0; i--) {
      const s = vortex3D[i];
      if (s.delay > 0) { s.delay -= dt; continue; }
      const prevAng = s.ang, prevR = s.r, prevZ = s.z;
      s.r -= s.speed * dt;
      s.ang += s.spin * dt * (1.2 + (1.0 - s.r / s.r0) * 1.8);
      s.z *= Math.pow(0.06, dt);
      if (s.r <= 0.04) { vortex3D.splice(i, 1); continue; }
      const p1 = project3D(Math.cos(s.ang) * s.r, Math.sin(s.ang) * s.r * 1.25, s.z, cx, cy);
      const p2 = project3D(Math.cos(prevAng) * prevR, Math.sin(prevAng) * prevR * 1.25, prevZ, cx, cy);
      if (!p1 || !p2) continue;
      const a = Math.min(1, (1 - s.r / s.r0) * 1.15 + 0.18);
      const cTarget = s.z >= 0 ? ctxF : ctxB;
      cTarget.save();
      cTarget.globalCompositeOperation = 'lighter';
      cTarget.strokeStyle = s.hot ? `rgba(255, 250, 224, ${(a * 0.92).toFixed(3)})` : `rgba(__VORTEX_RGB__, ${(a * 0.85).toFixed(3)})`;
      cTarget.lineWidth = s.w * (p1.s / 240);
      cTarget.lineCap = 'round';
      cTarget.beginPath(); cTarget.moveTo(p1.x, p1.y); cTarget.lineTo(p2.x, p2.y); cTarget.stroke();
      cTarget.restore();
    }

    // 3. True 3D Orbiting Golden Dragon Energy Ribbons (Silky Continuous Tapered Polygons, ZERO dot-joints!)
    function strokeSmoothRibbon(targetCtx, pts, colorOuter, colorInner, widthScale) {
      if (pts.length < 2) return;
      const leftPts = [], rightPts = [];
      for (let j = 0; j < pts.length; j++) {
        const cur = pts[j];
        const prev = pts[Math.max(0, j - 1)];
        const next = pts[Math.min(pts.length - 1, j + 1)];
        const dx = next.x - prev.x, dy = next.y - prev.y;
        const len = Math.hypot(dx, dy) || 1;
        const nx = -dy / len, ny = dx / len;
        const hw = cur.hw * widthScale;
        leftPts.push({ x: cur.x + nx * hw, y: cur.y + ny * hw });
        rightPts.push({ x: cur.x - nx * hw, y: cur.y - ny * hw });
      }
      targetCtx.save();
      targetCtx.globalCompositeOperation = 'lighter';
      // Outer fiery amber silk trail
      targetCtx.fillStyle = colorOuter;
      targetCtx.beginPath();
      targetCtx.moveTo(leftPts[0].x, leftPts[0].y);
      for (let j = 1; j < leftPts.length; j++) targetCtx.lineTo(leftPts[j].x, leftPts[j].y);
      for (let j = rightPts.length - 1; j >= 0; j--) targetCtx.lineTo(rightPts[j].x, rightPts[j].y);
      targetCtx.closePath();
      targetCtx.fill();
      // Razor-hot white-gold inner core ribbon (35% width)
      targetCtx.fillStyle = colorInner;
      targetCtx.beginPath();
      for (let j = 0; j < pts.length; j++) {
        const lx = pts[j].x + (leftPts[j].x - pts[j].x) * 0.36;
        const ly = pts[j].y + (leftPts[j].y - pts[j].y) * 0.36;
        if (j === 0) targetCtx.moveTo(lx, ly); else targetCtx.lineTo(lx, ly);
      }
      for (let j = pts.length - 1; j >= 0; j--) {
        const rx = pts[j].x + (rightPts[j].x - pts[j].x) * 0.36;
        const ry = pts[j].y + (rightPts[j].y - pts[j].y) * 0.36;
        targetCtx.lineTo(rx, ry);
      }
      targetCtx.closePath();
      targetCtx.fill();
      targetCtx.restore();
    }

    for (let i = helixRibbons.length - 1; i >= 0; i--) {
      const rb = helixRibbons[i];
      rb.age += dt;
      if (rb.age >= rb.life) { helixRibbons.splice(i, 1); continue; }
      const p = rb.age / rb.life;
      const ang = rb.baseAng + rb.dir * rb.age * rb.speed;
      const rad = 0.28 + Math.pow(p, 0.65) * 1.15;
      const wy0 = (p - 0.5) * 1.90 * rb.dir + Math.sin(ang * 1.5) * 0.22;
      const wx0 = Math.cos(ang) * rad;
      const wz  = Math.sin(ang) * rad * 0.92;
      const ct = Math.cos(rb.tiltZ), st = Math.sin(rb.tiltZ);
      const wx = wx0 * ct - wy0 * st;
      const wy = wx0 * st + wy0 * ct;
      rb.trail.push({ x: wx, y: wy, z: wz });
      if (rb.trail.length > 28) rb.trail.shift();

      const fade = Math.sin(Math.min(1, p * 5.0) * Math.PI * 0.5) * Math.pow(1.0 - p, 1.15);
      // Split trail into contiguous front (z >= 0) and back (z < 0) silk ribbon runs
      let runPts = [], runFront = null;
      const flushRun = () => {
        if (runPts.length >= 2) {
          strokeSmoothRibbon(
            runFront ? ctxF : ctxB,
            runPts,
            `rgba(__RIBBON_OUTER__, ${(fade * 0.66).toFixed(3)})`,
            `rgba(255, 248, 206, ${(fade * 0.95).toFixed(3)})`,
            1.0
          );
        }
        runPts = [];
      };
      for (let j = 0; j < rb.trail.length; j++) {
        const pt = rb.trail[j];
        const pr = project3D(pt.x, pt.y, pt.z, cx, cy);
        if (!pr) { flushRun(); runFront = null; continue; }
        const isF = pt.z >= 0;
        const frac = j / Math.max(1, rb.trail.length - 1);
        const hw = Math.max(0.8, (1.2 + Math.pow(frac, 1.4) * 10.5) * (pr.s / 280));
        if (runFront !== null && isF !== runFront) {
          runPts.push({ x: pr.x, y: pr.y, hw });
          flushRun();
        }
        runFront = isF;
        runPts.push({ x: pr.x, y: pr.y, hw });
      }
      flushRun();

      // Blinding white-gold ribbon head orb
      const head = rb.trail[rb.trail.length - 1];
      const ph = head ? project3D(head.x, head.y, head.z, cx, cy) : null;
      if (ph) {
        const targetCtx = head.z >= 0 ? ctxF : ctxB;
        const hr = Math.max(4, 15 * (ph.s / 280));
        targetCtx.save();
        targetCtx.globalCompositeOperation = 'lighter';
        const g = targetCtx.createRadialGradient(ph.x, ph.y, 0.5, ph.x, ph.y, hr);
        g.addColorStop(0, `rgba(255, 254, 240, ${(fade * 0.96).toFixed(3)})`);
        g.addColorStop(0.45, `rgba(__ORB_MID__, ${(fade * 0.66).toFixed(3)})`);
        g.addColorStop(1, 'rgba(__ORB_END__, 0)');
        targetCtx.fillStyle = g;
        targetCtx.beginPath(); targetCtx.arc(ph.x, ph.y, hr, 0, Math.PI * 2); targetCtx.fill();
        targetCtx.restore();
      }
    }

    // 4. True 3D Perspective Camera-Rushing Molten Gold Sparks
    for (let i = sparks3D.length - 1; i >= 0; i--) {
      const sp = sparks3D[i];
      sp.age += dt;
      if (sp.age >= sp.life) { sparks3D.splice(i, 1); continue; }
      const px = sp.x, py = sp.y, pz = sp.z;
      const drag = Math.pow(0.16, dt);
      sp.vx *= drag; sp.vy = sp.vy * drag - 0.55 * dt; sp.vz *= drag;
      sp.x += sp.vx * dt; sp.y += sp.vy * dt; sp.z += sp.vz * dt;
      const p1 = project3D(sp.x, sp.y, sp.z, cx, cy);
      const p0 = project3D(px - sp.vx * 0.022, py - sp.vy * 0.022, pz - sp.vz * 0.022, cx, cy);
      if (!p1 || !p0) continue;
      const a = Math.max(0, 1 - sp.age / sp.life);
      const nearBoost = Math.min(2.8, Math.max(0.5, p1.s / 260));
      const targetCtx = sp.z >= 0 ? ctxF : ctxB;
      targetCtx.save();
      targetCtx.globalCompositeOperation = 'lighter';
      targetCtx.strokeStyle = sp.hot ? `rgba(255, 252, 228, ${a.toFixed(3)})` : `rgba(255, 194, 58, ${(a * 0.92).toFixed(3)})`;
      targetCtx.lineWidth = sp.w * nearBoost * (0.45 + 0.55 * a);
      targetCtx.lineCap = 'round';
      targetCtx.beginPath(); targetCtx.moveTo(p0.x, p0.y); targetCtx.lineTo(p1.x, p1.y); targetCtx.stroke();
      targetCtx.restore();
    }

    // 5. True 3D Tumbling Golden Seal Foil Shards Flying Toward Camera
    for (let i = shards3D.length - 1; i >= 0; i--) {
      const sh = shards3D[i];
      sh.age += dt;
      if (sh.age >= sh.life) { shards3D.splice(i, 1); continue; }
      const drag = Math.pow(0.28, dt);
      sh.vx *= drag; sh.vy = sh.vy * drag - 0.65 * dt; sh.vz *= drag;
      sh.x += sh.vx * dt; sh.y += sh.vy * dt; sh.z += sh.vz * dt;
      sh.rx += sh.vrx * dt; sh.ry += sh.vry * dt;
      const pr = project3D(sh.x, sh.y, sh.z, cx, cy);
      if (!pr) continue;
      const a = Math.sin(Math.min(1, sh.age * 8) * Math.PI * 0.5) * Math.pow(1 - sh.age / sh.life, 1.2);
      const rw = sh.sz * pr.s * (0.28 + 0.72 * Math.abs(Math.cos(sh.ry)));
      const rh = sh.sz * pr.s * 1.45;
      const glint = 0.55 + 0.45 * Math.abs(Math.sin(sh.rx + sh.ry));
      const targetCtx = sh.z >= 0 ? ctxF : ctxB;
      targetCtx.save();
      targetCtx.translate(pr.x, pr.y);
      targetCtx.rotate(sh.rx);
      targetCtx.globalCompositeOperation = 'lighter';
      targetCtx.fillStyle = glint > 0.85
        ? `rgba(255, 254, 232, ${(a * 0.96).toFixed(3)})`
        : `rgba(255, 202, 74, ${(a * 0.86).toFixed(3)})`;
      targetCtx.beginPath();
      targetCtx.moveTo(0, -rh);
      targetCtx.lineTo(rw, 0);
      targetCtx.lineTo(0, rh);
      targetCtx.lineTo(-rw, 0);
      targetCtx.closePath();
      targetCtx.fill();
      targetCtx.restore();
    }

    // 6. Long-Lived Slow-Swirling Golden Foil Embers (drifting gracefully for 3.5–4.8s!)
    for (let i = floatingEmbers.length - 1; i >= 0; i--) {
      const em = floatingEmbers[i];
      em.age += dt;
      if (em.age >= em.life) { floatingEmbers.splice(i, 1); continue; }
      em.vx *= Math.pow(0.45, dt);
      em.x += (em.vx + Math.sin(t * 2.4 + em.ph) * 18) * dt;
      em.y += em.vy * dt;
      const env = Math.sin((em.age / em.life) * Math.PI);
      const tw = 0.45 + 0.55 * Math.sin(t * 9.0 + em.ph);
      const a = env * tw * 0.85;
      ctxF.save();
      ctxF.globalCompositeOperation = 'lighter';
      ctxF.fillStyle = em.gold ? `rgba(255, 222, 118, ${a.toFixed(3)})` : `rgba(__EMBER_ALT__, ${(a * 0.86).toFixed(3)})`;
      ctxF.beginPath();
      ctxF.arc(em.x, em.y, em.r, 0, Math.PI * 2);
      ctxF.fill();
      ctxF.restore();
    }

    // 7. Supernova Core Flash + Anamorphic Cinema Horizontal Golden Lens Flares!
    if (flashAlpha > 0.008) {
      const fg = ctxF.createRadialGradient(cx, cy, 8, cx, cy, Math.max(W, H) * 0.72);
      fg.addColorStop(0, `rgba(255, 254, 242, ${flashAlpha.toFixed(3)})`);
      fg.addColorStop(0.28, `rgba(255, 206, 78, ${(flashAlpha * 0.68).toFixed(3)})`);
      fg.addColorStop(1, 'rgba(255, 156, 20, 0)');
      ctxF.fillStyle = fg; ctxF.fillRect(0, 0, W, H);
      flashAlpha *= Math.pow(0.006, dt);
    }
    function drawAnamorphicFlare(fx, fy, alpha, spanW, thickH) {
      if (alpha < 0.008) return;
      ctxF.save();
      ctxF.globalCompositeOperation = 'lighter';
      // Wide molten-gold cinema streak
      const lg = ctxF.createLinearGradient(fx - spanW, fy, fx + spanW, fy);
      lg.addColorStop(0, 'rgba(255, 175, 42, 0)');
      lg.addColorStop(0.32, `rgba(255, 194, 62, ${(alpha * 0.45).toFixed(3)})`);
      lg.addColorStop(0.5, `rgba(255, 254, 236, ${(alpha * 0.96).toFixed(3)})`);
      lg.addColorStop(0.68, `rgba(255, 194, 62, ${(alpha * 0.45).toFixed(3)})`);
      lg.addColorStop(1, 'rgba(255, 175, 42, 0)');
      ctxF.fillStyle = lg;
      ctxF.fillRect(fx - spanW, fy - thickH * 0.5, spanW * 2, thickH);
      // Ultra-sharp white-gold needle core
      ctxF.fillRect(fx - spanW * 0.78, fy - thickH * 0.14, spanW * 1.56, thickH * 0.28);
      ctxF.restore();
    }
    drawAnamorphicFlare(cx, cy, anamorphicAlpha, W * 0.62, 14 + anamorphicAlpha * 24);
    drawAnamorphicFlare(W * 0.5, Math.min(78, H * 0.10), bannerFlareAlpha, Math.min(W * 0.44, 340), 8 + bannerFlareAlpha * 14);

    requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
})();
</script>
</body>
</html>
"""


if __name__ == "__main__":
    main()
