#!/usr/bin/env python3
"""
Kyrie Cinema 2.5D · Next-Gen 60fps True-3D Optical Parallax & 3D Glass-Explode Breakdown Renderer
Upgrades over basic 2.5D parallax scripts:
  1. Premultiplied-Alpha zero-halo resizing & 3D homography warping (ZERO white/gray fringes on dark skies!)
  2. 5 Cinema Camera Director Modes: cinema_push_rack (default), dolly_zoom, epic_crane, orbital_showcase, seamless_loop
  3. Dynamic Z-Depth Optical Rack Focus (per-layer DOF blur smoothly linked to moving focus plane z_focus(t)!)
  4. Inter-Layer Volumetric God-Rays / Moonlight Shafts piercing between background & hero layers (zero cardboard look!)
  5. True Z-Depth 3D Projected Atmospheric Particles (moon_droplets, sky_lanterns, stardust, petals, snow, rain, embers)
  6. Optional --also-breakdown auto-generates a stunning 60fps 3D Glass Layer-Explode Breakdown Reel!
"""
from __future__ import annotations
import argparse
import json
import math
import subprocess
import time
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont


# ============================================================
# MATH & PREMULTIPLIED-ALPHA ZERO-HALO HELPERS
# ============================================================
def clamp(x: float, a: float = 0.0, b: float = 1.0) -> float:
    return a if x < a else (b if x > b else x)

def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t

def ease_in_out_cubic(t: float) -> float:
    t = clamp(t)
    return 4 * t * t * t if t < 0.5 else 1.0 - ((-2 * t + 2) ** 3) / 2.0

def ease_out_cubic(t: float) -> float:
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 3

def smoothstep(a: float, b: float, v: float) -> float:
    t = clamp((v - a) / max(1e-6, b - a))
    return t * t * (3.0 - 2.0 * t)


def load_layer_premul(path: Path, size: tuple[int, int], is_base: bool = False) -> np.ndarray:
    """Load layer as float32 Premultiplied RGBA [0..1] (premultiplied resize eliminates dark-sky white halos!)."""
    im = Image.open(path).convert("RGBA")
    arr = np.asarray(im, dtype=np.float32) / 255.0
    if is_base:
        arr[..., 3] = 1.0
    # Premultiply RGB by Alpha BEFORE resizing!
    pre = arr.copy()
    pre[..., :3] *= pre[..., 3:4]
    if im.size != size:
        w, h = size
        pre = cv2.resize(pre, (w, h), interpolation=cv2.INTER_LANCZOS4)
        pre = np.clip(pre, 0.0, 1.0)
        # Ensure premultiplied invariant rgb <= alpha
        pre[..., :3] = np.minimum(pre[..., :3], pre[..., 3:4])
    return pre


def composite_premul_over(dst_rgb: np.ndarray, src_premul: np.ndarray, alpha_mul: float = 1.0):
    """Exact Porter-Duff Over in premultiplied space: out = src_rgb*m + dst_rgb*(1 - src_a*m)."""
    if alpha_mul >= 0.999:
        dst_rgb[:] = src_premul[..., :3] + dst_rgb * (1.0 - src_premul[..., 3:4])
    else:
        dst_rgb[:] = src_premul[..., :3] * alpha_mul + dst_rgb * (1.0 - src_premul[..., 3:4] * alpha_mul)


def rotation_matrix_xy(yaw_rad: float, pitch_rad: float) -> np.ndarray:
    cy, sy = math.cos(yaw_rad), math.sin(yaw_rad)
    cp, sp = math.cos(pitch_rad), math.sin(pitch_rad)
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]], dtype=np.float64)
    Rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]], dtype=np.float64)
    return Rx @ Ry


def compute_plane_homography(
    w: int, h: int, f_src: float, f_cam: float, z_plane: float,
    cam_pos: tuple[float, float, float], yaw_rad: float, pitch_rad: float, base_zoom: float,
    extra_offset: tuple[float, float] = (0.0, 0.0), extra_rot_deg: float = 0.0,
    rot_pivot: tuple[float, float] | None = None,
) -> np.ndarray:
    cx, cy = w * 0.5, h * 0.5
    px, py = rot_pivot if rot_pivot is not None else (cx, cy)
    src_pts = np.array([[0, 0], [w, 0], [w, h], [0, h]], dtype=np.float32)

    ox, oy = extra_offset
    ang = math.radians(extra_rot_deg)
    ca, sa = math.cos(ang), math.sin(ang)

    # Place layer in world space at exact depth z_plane using reference focal length f_src
    s = z_plane / f_src
    world_pts = []
    for u, v in src_pts:
        du, dv = u - px, v - py
        ru = px + (du * ca - dv * sa) + ox
        rv = py + (du * sa + dv * ca) + oy
        world_pts.append([(ru - cx) * s, (rv - cy) * s, z_plane])
    world_pts = np.array(world_pts, dtype=np.float64)

    R = rotation_matrix_xy(yaw_rad, pitch_rad)
    p_cam = (world_pts - np.array(cam_pos, dtype=np.float64)) @ R

    f_eff = f_cam * base_zoom
    dst_pts = [[cx + f_eff * (Xc / max(Zc, 20.0)), cy + f_eff * (Yc / max(Zc, 20.0))] for Xc, Yc, Zc in p_cam]
    return cv2.getPerspectiveTransform(src_pts, np.array(dst_pts, dtype=np.float32))


# ============================================================
# 5 CINEMA CAMERA DIRECTOR MODES
# ============================================================
def eval_camera(mode: str, u: float, cam_cfg: dict, f_base: float, hero_z: float):
    """Returns (cam_x, cam_y, cam_z, yaw_rad, pitch_rad, f_cam, z_focus)."""
    theta = 2.0 * math.pi * u
    amp_x = float(cam_cfg.get("amp_x", 56.0))
    amp_y = float(cam_cfg.get("amp_y", 18.0))
    dolly_z = float(cam_cfg.get("dolly_z", 120.0))
    yaw_deg = float(cam_cfg.get("yaw_deg", -2.1))
    pitch_deg = float(cam_cfg.get("pitch_deg", 0.7))

    if mode == "dolly_zoom":
        # Hitchcock Vertigo effect: camera pushes forward while focal length pulls back to keep hero constant size!
        e = 0.5 - 0.5 * math.cos(theta)  # smooth 0 -> 1 -> 0 loop
        cam_z = dolly_z * 1.45 * e
        f_cam = f_base * ((hero_z - cam_z) / hero_z)
        cam_x = amp_x * 0.65 * math.sin(theta)
        cam_y = amp_y * 0.5 * math.sin(theta)
        yaw = math.radians(yaw_deg * 0.7 * math.sin(theta))
        pitch = math.radians(pitch_deg * 0.6 * math.sin(theta))
        z_focus = hero_z
    elif mode == "epic_crane":
        # Sweeping cinema crane reveal: rises and dives forward in a majestic arc
        e = ease_in_out_cubic(u)
        cam_x = amp_x * math.sin(theta)
        cam_y = lerp(amp_y * 1.8, -amp_y * 1.5, e)
        cam_z = lerp(-dolly_z * 0.35, dolly_z * 1.15, e)
        yaw = math.radians(yaw_deg * math.sin(theta))
        pitch = math.radians(lerp(-1.2, 1.0, e))
        f_cam = f_base
        z_focus = lerp(hero_z + 360.0, hero_z, smoothstep(0.05, 0.55, u))
    elif mode == "orbital_showcase":
        # Wide dramatic stereoscopic showcase orbit
        cam_x = amp_x * 1.25 * math.sin(theta)
        cam_y = amp_y * 1.15 * math.cos(theta) - amp_y * 0.3
        cam_z = dolly_z * 0.85 * (0.5 - 0.5 * math.cos(theta))
        yaw = math.radians(yaw_deg * 1.25 * math.sin(theta))
        pitch = math.radians(pitch_deg * 1.1 * math.cos(theta))
        f_cam = f_base
        z_focus = hero_z
    elif mode == "seamless_loop":
        cam_x = amp_x * math.sin(theta)
        cam_y = amp_y * math.sin(2.0 * theta)
        cam_z = dolly_z * 0.75 * (1.0 - math.cos(theta))
        yaw = math.radians(yaw_deg * math.sin(theta))
        pitch = math.radians(pitch_deg * math.sin(2.0 * theta))
        f_cam = f_base
        z_focus = hero_z
    else:
        # DEFAULT: cinema_push_rack — signature cinema forward glide + subtle hero arc + real optical Rack Focus!
        e = 0.5 - 0.5 * math.cos(theta)  # buttery smooth seamless arc
        cam_x = amp_x * math.sin(theta)
        cam_y = amp_y * 0.85 * math.sin(2.0 * theta)
        cam_z = dolly_z * e
        yaw = math.radians(yaw_deg * math.sin(theta))
        pitch = math.radians(pitch_deg * math.sin(2.0 * theta))
        f_cam = f_base
        # Dynamic Rack Focus: starts slightly toward near foreground (hero_z - 280), racks cleanly onto hero eyes!
        rack = smoothstep(0.0, 0.28, u) * (1.0 - smoothstep(0.84, 1.0, u))
        z_focus = lerp(hero_z - 290.0, hero_z, rack)

    return (cam_x, cam_y, cam_z), yaw, pitch, f_cam, z_focus


# ============================================================
# INTER-LAYER VOLUMETRIC LIGHT & 3D DEPTH-PROJECTED PARTICLES
# ============================================================
def create_vignette(w: int, h: int, strength: float) -> np.ndarray:
    if strength <= 0:
        return np.ones((h, w, 1), dtype=np.float32)
    y = np.linspace(-1.0, 1.0, h, dtype=np.float32)[:, None]
    x = np.linspace(-1.0, 1.0, w, dtype=np.float32)[None, :]
    r2 = x * x * 0.88 + y * y
    return (1.0 - strength * np.clip((r2 - 0.42) / 1.10, 0.0, 1.0) ** 1.6)[..., None]


def build_god_ray_mask(w: int, h: int, origin_norm: tuple[float, float], color_rgb: tuple[float, float, float],
                       strength: float) -> np.ndarray:
    """Precompute quarter-res soft diagonal moonlight/sunlight god-ray shafts (super fast & silky!)."""
    qw, qh = max(64, w // 4), max(64, h // 4)
    yy, xx = np.mgrid[0:qh, 0:qw].astype(np.float32)
    ox, oy = origin_norm[0] * qw, origin_norm[1] * qh
    dx, dy = xx - ox, yy - oy
    dist = np.sqrt(dx * dx + dy * dy) / max(qw, qh)
    ang = np.arctan2(dy, dx)
    # 3 gentle feathered diagonal rays radiating from moon/light source
    beams = (
        np.exp(-((ang - 1.95) / 0.22) ** 2) * 0.85
        + np.exp(-((ang - 2.38) / 0.16) ** 2) * 0.65
        + np.exp(-((ang - 1.55) / 0.20) ** 2) * 0.55
    )
    radial = np.exp(-dist * 1.45) * np.clip(dist * 4.5, 0.0, 1.0)
    mask = np.clip(beams * radial * strength, 0.0, 0.45)
    ray_q = np.stack([mask * color_rgb[0], mask * color_rgb[1], mask * color_rgb[2]], axis=-1).astype(np.float32)
    return cv2.resize(ray_q, (w, h), interpolation=cv2.INTER_LINEAR)


def init_3d_particles(fx_type: str, w: int, h: int, count: int, seed: int) -> list[dict]:
    rng = np.random.default_rng(seed)
    items = []
    if fx_type == "none" or count <= 0:
        return items
    for _ in range(count):
        depth = float(rng.uniform(0.55, 2.15))  # true Z parallax multiplier!
        items.append({
            "x0": float(rng.uniform(0.03, 0.97) * w),
            "y0": float(rng.uniform(0.03, 0.97) * h),
            "depth": depth,
            "speed_y": float(rng.choice([1, 2]) * h * (0.09 if fx_type in ("moon_droplets", "stardust", "sky_lanterns", "embers") else 0.36)),
            "sway_amp": float(rng.uniform(14.0, 38.0)),
            "sway_phase": float(rng.uniform(0.0, 2.0 * math.pi)),
            "radius": float(rng.uniform(1.8, 5.2) * (0.65 + depth * 0.35)),
            "bright": float(rng.uniform(0.45, 0.98)),
            "tw_phase": float(rng.uniform(0.0, 2.0 * math.pi)),
            "tw_freq": int(rng.choice([1, 2, 3])),
            "alt": bool(rng.random() > 0.42),
        })
    return items


def apply_3d_particles(frame: np.ndarray, fx_type: str, particles: list[dict], u: float, theta: float,
                       cam_x: float, cam_y: float) -> np.ndarray:
    if fx_type == "none" or not particles:
        return frame
    h, w = frame.shape[:2]
    layer = np.zeros((h, w, 3), dtype=np.float32)
    for p in particles:
        d = p["depth"]
        sx = (p["x0"] + p["sway_amp"] * math.sin(theta + p["sway_phase"]) - cam_x * d * 1.35) % w
        if fx_type in ("snow", "petals", "rain"):
            sy = (p["y0"] + p["speed_y"] * u - cam_y * d * 1.1) % h
        else:
            sy = (p["y0"] - p["speed_y"] * u - cam_y * d * 1.1) % h
        tw = 0.42 + 0.58 * math.sin(p["tw_freq"] * theta + p["tw_phase"])
        ef = min(sy / 90.0, (h - sy) / 90.0, 1.0)
        v = p["bright"] * tw * max(ef, 0.0) * 0.78
        if fx_type == "moon_droplets":
            col = (0.76 * v, 0.92 * v, 1.0 * v) if p["alt"] else (1.0 * v, 0.86 * v, 0.54 * v)
        elif fx_type == "sky_lanterns":
            col = (1.0 * v, 0.62 * v, 0.22 * v)
        elif fx_type == "embers":
            col = (1.0 * v, 0.58 * v, 0.24 * v)
        elif fx_type == "petals":
            col = (0.95 * v, 0.26 * v, 0.24 * v)
        else:
            col = (0.85 * v, 0.94 * v, 1.0 * v) if p["alt"] else (1.0 * v, 0.91 * v, 0.58 * v)
        cv2.circle(layer, (int(sx), int(sy)), max(2, int(round(p["radius"]))), col, -1, cv2.LINE_AA)

    glow = cv2.GaussianBlur(layer, (0, 0), sigmaX=5.0)
    # Screen-like additive blend avoids harsh white clipping
    add = layer * 0.48 + glow * 0.85
    return np.clip(frame + add * (1.0 - frame * 0.35), 0.0, 1.0)


# ============================================================
# MAIN 60FPS CINEMA RENDERER
# ============================================================
def render_cinema_mp4(cfg: dict, task_dir: Path, loaded_layers: list, W: int, H: int):
    FPS = int(cfg.get("fps", 60))
    DUR = float(cfg.get("duration", 8.0))
    N_FRAMES = int(round(FPS * DUR))
    F_BASE = float(cfg.get("focal_length", 1400.0))
    BASE_ZOOM = float(cfg.get("base_zoom", 1.15))
    VIG = create_vignette(W, H, float(cfg.get("vignette", 0.14)))

    cam_cfg = cfg.get("camera", {})
    cam_mode = cam_cfg.get("mode", "cinema_push_rack")
    hero_z = float(cfg.get("hero_z", 820.0))
    dof_strength = float(cfg.get("dof_strength", 1.0))

    ray_cfg = cfg.get("volumetric_light", {})
    ray_enabled = bool(ray_cfg.get("enabled", True))
    ray_after_idx = int(ray_cfg.get("insert_after_layer", max(0, len(loaded_layers) - 3)))
    ray_img = None
    if ray_enabled:
        orig = tuple(ray_cfg.get("origin", [0.64, 0.12]))
        col = tuple(ray_cfg.get("color", [0.95, 0.88, 0.68]))
        ray_img = build_god_ray_mask(W, H, orig, col, float(ray_cfg.get("strength", 0.22)))

    fx_cfg = cfg.get("fx", {})
    fx_type = fx_cfg.get("type", "moon_droplets")
    particles = init_3d_particles(fx_type, W, H, int(fx_cfg.get("count", 42)), int(fx_cfg.get("seed", 42)))

    out_dir = task_dir / "output"
    qa_dir = task_dir / "qa"
    out_dir.mkdir(parents=True, exist_ok=True)
    qa_dir.mkdir(parents=True, exist_ok=True)
    out_mp4 = out_dir / cfg.get("output_name", "cinema_25d_60fps.mp4")

    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
        "-c:v", "libx264", "-crf", str(cfg.get("crf", 14)), "-preset", str(cfg.get("preset", "slow")),
        "-profile:v", "high", "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        "-movflags", "+faststart", str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    qa_idx = {0: "0.0s", int(N_FRAMES * 0.25): f"{DUR*0.25:.1f}s", int(N_FRAMES * 0.50): f"{DUR*0.50:.1f}s", int(N_FRAMES * 0.75): f"{DUR*0.75:.1f}s"}
    qa_frames = {}

    t0 = time.time()
    print(f"[CINEMA-60FPS] Rendering {N_FRAMES}f ({W}x{H} @ {FPS}fps, mode={cam_mode}) -> {out_mp4.name}", flush=True)
    for idx in range(N_FRAMES):
        u = idx / N_FRAMES
        theta = 2.0 * math.pi * u
        cam_pos, yaw, pitch, f_cam, z_focus = eval_camera(cam_mode, u, cam_cfg, F_BASE, hero_z)

        frame = None
        for li, (meta, pre_arr) in enumerate(loaded_layers):
            z = float(meta["z"])
            m = meta.get("motion", {})
            bx = float(m.get("bob_x", 0.0)) * math.cos(float(m.get("bob_x_freq", 1.0)) * theta + float(m.get("phase", 0.0)))
            by = float(m.get("bob_y", 0.0)) * math.sin(float(m.get("bob_y_freq", 1.0)) * theta + float(m.get("phase", 0.0)))
            rdeg = float(m.get("rot_deg", 0.0)) * math.sin(float(m.get("rot_freq", 1.0)) * theta + float(m.get("phase", 0.0)))
            rp = m.get("rot_pivot", None)
            pivot = (W * float(rp[0]), H * float(rp[1])) if rp else None
            a_pulse = float(m.get("alpha_pulse", 0.0))
            a_mul = (1.0 - a_pulse) + a_pulse * (0.5 + 0.5 * math.sin(float(m.get("pulse_freq", 2.0)) * theta + float(m.get("phase", 0.0))))

            Hmat = compute_plane_homography(
                W, H, F_BASE, f_cam, z, cam_pos, yaw, pitch, BASE_ZOOM,
                extra_offset=(bx, by), extra_rot_deg=rdeg, rot_pivot=pivot,
            )

            # Dynamic optical Z-depth DOF blur linked smoothly to |z - z_focus(t)|!
            base_blur = float(meta.get("blur_sigma", 0.0))
            dyn_blur = 0.0
            if dof_strength > 0.01:
                z_dist = abs(z - z_focus)
                if z_dist > 180.0:
                    dyn_blur = clamp((z_dist - 180.0) / 900.0, 0.0, 2.6) * dof_strength * (W / 1080.0)
            tot_blur = base_blur + dyn_blur

            if li == 0:
                warped_rgb = cv2.warpPerspective(pre_arr[..., :3], Hmat, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
                if tot_blur >= 0.45:
                    warped_rgb = cv2.GaussianBlur(warped_rgb, (0, 0), sigmaX=tot_blur)
                frame = warped_rgb
            else:
                warped = cv2.warpPerspective(pre_arr, Hmat, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
                if tot_blur >= 0.45:
                    warped = cv2.GaussianBlur(warped, (0, 0), sigmaX=tot_blur)
                composite_premul_over(frame, warped, alpha_mul=a_mul)

            # Inter-layer volumetric moonlight shaft piercing right between background/whale & hero!
            if ray_img is not None and li == ray_after_idx:
                pulse_r = 0.82 + 0.18 * math.sin(theta + 0.6)
                frame = np.clip(frame + ray_img * pulse_r * (1.0 - frame * 0.4), 0.0, 1.0)

        frame = apply_3d_particles(frame, fx_type, particles, u, theta, cam_pos[0], cam_pos[1])
        frame = np.clip(frame * VIG, 0.0, 1.0)
        u8 = np.clip(np.round(frame * 255.0), 0, 255).astype(np.uint8)
        proc.stdin.write(u8.tobytes())

        if idx in qa_idx:
            qa_frames[qa_idx[idx]] = u8.copy()
        if (idx + 1) % 120 == 0 or idx + 1 == N_FRAMES:
            dt = time.time() - t0
            print(f"  [CINEMA] {idx+1}/{N_FRAMES} ({(idx+1)/dt:.1f} fps, {dt:.1f}s)", flush=True)

    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"FFmpeg failed with code {rc}")

    # Save 4-frame QA contact sheet
    ch = 720
    cw = max(240, int(round(ch * (W / H))))
    pad, hdr = 18, 46
    sheet = Image.new("RGB", (pad + 4 * (cw + pad), pad + hdr + ch + pad), (10, 14, 24))
    dr = ImageDraw.Draw(sheet)
    for i, (lbl, arr_u8) in enumerate(qa_frames.items()):
        im = Image.fromarray(arr_u8, "RGB").resize((cw, ch), Image.Resampling.LANCZOS)
        x, y = pad + i * (cw + pad), pad + hdr
        sheet.paste(im, (x, y))
        dr.rectangle([x - 2, y - 2, x + cw + 1, y + ch + 1], outline=(80, 108, 150), width=2)
        dr.text((x + 6, pad + 14), f"Frame @ {lbl} ({cam_mode})", fill=(240, 246, 255))
    qa_path = qa_dir / "qa_video_keyframes.png"
    sheet.save(qa_path)
    mb = out_mp4.stat().st_size / (1024 * 1024)
    print(f"[OK] Cinema MP4 -> {out_mp4} ({mb:.1f} MB) | QA -> {qa_path}", flush=True)
    return out_mp4


# ============================================================
# BONUS AUTO-GENERATOR: 3D GLASS LAYER-EXPLODE BREAKDOWN REEL (60FPS!)
# ============================================================
def render_breakdown_mp4(cfg: dict, task_dir: Path, loaded_layers: list, W: int, H: int):
    """Auto-render a sleek 6-second 60fps 3D glass-explode breakdown reel (Flat -> 3D Exploded Sheets -> Snap-Back Live!)."""
    FPS = int(cfg.get("fps", 60))
    DUR = 6.0
    N_FRAMES = int(round(FPS * DUR))
    out_mp4 = task_dir / "output" / "breakdown_3d_explode_60fps.mp4"

    # Darkroom studio radial backdrop
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dist = np.sqrt(((xx - W * 0.5) / (W * 0.7)) ** 2 + ((yy - H * 0.48) / (H * 0.65)) ** 2)
    t_bg = np.clip(dist, 0.0, 1.0)
    bg_studio = np.stack([lerp(20.0, 6.0, t_bg), lerp(28.0, 9.0, t_bg), lerp(44.0, 16.0, t_bg)], axis=-1).astype(np.float32) / 255.0

    n_lay = len(loaded_layers)
    f_proj = 1900.0 * (W / 1080.0)
    src_pts = np.array([[0, 0], [W, 0], [W, H], [0, H]], dtype=np.float32)

    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
        "-c:v", "libx264", "-crf", "14", "-preset", "medium",
        "-profile:v", "high", "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        "-movflags", "+faststart", str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    print(f"[BREAKDOWN-60FPS] Rendering 3D Glass Layer-Explode Reel ({N_FRAMES}f) -> {out_mp4.name}", flush=True)

    for idx in range(N_FRAMES):
        sec = idx / FPS
        # 0.0-0.6s flat -> 0.6-1.8s explode -> 1.8-4.2s 3D orbit showcase -> 4.2-5.2s snap collapse -> 5.2-6.0s live push!
        if sec < 0.6:
            ex = 0.0
            rot_y, rot_x, sc = 0.0, 0.0, 1.0
        elif sec < 1.8:
            ex = ease_in_out_cubic((sec - 0.6) / 1.2)
            rot_y, rot_x, sc = lerp(0.0, -34.0, ex), lerp(0.0, 10.0, ex), lerp(1.0, 0.58, ex)
        elif sec < 4.2:
            ex = 1.0
            o = (sec - 1.8) / 2.4
            rot_y = lerp(-34.0, -48.0, ease_in_out_cubic(o))
            rot_x = lerp(10.0, 6.0, ease_in_out_cubic(o))
            sc = 0.58 + math.sin(o * math.pi) * 0.03
        elif sec < 5.2:
            ex = 1.0 - ease_in_out_cubic((sec - 4.2) / 1.0)
            rot_y, rot_x, sc = lerp(0.0, -48.0, ex), lerp(0.0, 6.0, ex), lerp(1.02, 0.58, ex)
        else:
            ex = 0.0
            p = (sec - 5.2) / 0.8
            rot_y, rot_x, sc = 0.0, 0.0, lerp(1.02, 1.08, ease_out_cubic(p))

        sep = ex * (165.0 * (W / 1080.0))
        canvas = bg_studio.copy()
        rx, ry = math.radians(rot_x), math.radians(rot_y)
        R = (
            np.array([[1, 0, 0], [0, math.cos(rx), -math.sin(rx)], [0, math.sin(rx), math.cos(rx)]], dtype=np.float64)
            @ np.array([[math.cos(ry), 0, math.sin(ry)], [0, 1, 0], [-math.sin(ry), 0, math.cos(ry)]], dtype=np.float64)
        )

        hw, hh = W * 0.5, H * 0.5
        for li, (_, pre_arr) in enumerate(loaded_layers):
            z_off = (li - (n_lay - 1) * 0.5) * sep
            c3d = np.array([[-hw, -hh, z_off], [hw, -hh, z_off], [hw, hh, z_off], [-hw, hh, z_off]], dtype=np.float64)
            dst_pts = []
            for p3 in c3d:
                q = R @ p3
                qx, qy, qz = q[0] * sc, q[1] * sc, q[2] * sc
                den = max(250.0, f_proj - qz)
                dst_pts.append([W * 0.5 + (qx * f_proj) / den, H * 0.5 + (qy * f_proj) / den])
            dst_pts = np.array(dst_pts, dtype=np.float32)
            Hmat = cv2.getPerspectiveTransform(src_pts, dst_pts)
            warped = cv2.warpPerspective(pre_arr, Hmat, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
            composite_premul_over(canvas, warped, 1.0)
            if ex > 0.03:
                poly = np.round(dst_pts).astype(np.int32).reshape(-1, 1, 2)
                rim_col = (1.0, 0.78, 0.36) if li == n_lay - 2 else (0.55, 0.78, 0.98)
                ov = canvas.copy()
                cv2.polylines(ov, [poly], True, rim_col, thickness=max(2, int(round(3.0 * W / 1080.0))), lineType=cv2.LINE_AA)
                canvas = canvas * (1.0 - ex * 0.85) + ov * (ex * 0.85)

        u8 = np.clip(np.round(canvas * 255.0), 0, 255).astype(np.uint8)
        proc.stdin.write(u8.tobytes())

    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"Breakdown FFmpeg failed with code {rc}")
    mb = out_mp4.stat().st_size / (1024 * 1024)
    print(f"[OK] Breakdown 3D Explode MP4 -> {out_mp4} ({mb:.1f} MB in {time.time()-t0:.1f}s)", flush=True)
    return out_mp4


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--also-breakdown", action="store_true", help="Also auto-render 60fps 3D glass-explode breakdown reel")
    ap.add_argument("--also-card", action="store_true", help="Also generate single-file interactive 3D gyro/mouse holographic card HTML")
    args = ap.parse_args()

    cfg_path = Path(args.config).expanduser().resolve()
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    task_dir = cfg_path.parent
    layers_dir = task_dir / "layers"

    W, H = int(cfg.get("width", 1080)), int(cfg.get("height", 1920))
    loaded_layers = []
    for li, item in enumerate(cfg["layers"]):
        p = Path(item["file"])
        if not p.is_absolute():
            p = layers_dir / p
        loaded_layers.append((item, load_layer_premul(p, (W, H), is_base=(li == 0))))

    render_cinema_mp4(cfg, task_dir, loaded_layers, W, H)
    if args.also_breakdown:
        render_breakdown_mp4(cfg, task_dir, loaded_layers, W, H)
    if args.also_card:
        from build_interactive_card import build_card
        build_card(task_dir)


if __name__ == "__main__":
    main()
