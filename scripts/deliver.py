#!/usr/bin/env python3
"""
Kyrie Cinema 2.5D · v2.0 One-Shot Deliverable Pipeline (`deliver.py`)
---------------------------------------------------------------------
Given any task folder whose `layers/L1.png..LN.png` have been extracted:
  1. Verifies native RGBA transparency & recomposite accuracy (`verify_layers.py`)
  2. Builds card HTML according to `--mode`:
       - `spatial` (default): Standalone Apple Spatial 3D Holographic Card (`build_interactive_card.py`)
       - `gacha`   (v2.0!)  : AAA WebGL 3D Mythic Gacha Collector Card (`build_gacha_card.py`)
       - `both`             : Builds BOTH Spatial 3D Card AND 3D Mythic Gacha Collector Card!
  3. Renders 4.0s @ 60fps seamless-loop Live Photo & Motion Photo bundle (`build_live_photo.py`) unless `--skip-live`
  4. Builds Apple VisionOS Liquid Glass Spatial & Live Gallery (`build_gallery_hub.py`)
  5. Generates verified LAN HTTPS QR code (`serve_lan_https.py`) — and optionally launches live dual HTTP+HTTPS server (`--serve`)!
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent


def run_step(cmd: list[str], title: str):
    print(f"\n=== [STEP] {title} ===", flush=True)
    subprocess.check_call(cmd)


def main():
    ap = argparse.ArgumentParser(description="One-shot deliver: Verify -> 3D Card / 3D Mythic Gacha -> 60fps Live Photo -> Gallery -> LAN QR/HTTPS")
    ap.add_argument("--task-dir", required=True, help="Task folder containing layers/L1.png..LN.png")
    ap.add_argument("--mode", choices=["spatial", "gacha", "both"], default="spatial", help="Card delivery mode (default: spatial; v2.0 adds gacha & both)")
    ap.add_argument("--gacha-theme", choices=["gold", "crimson", "emerald", "azure"], default="gold", help="Elemental VFX theme for gacha mode")
    ap.add_argument("--gacha-title", default=None, help="Optional nameplate title override for gacha mode")
    ap.add_argument("--gallery-dir", default=None, help="Output gallery folder (default: <task_dir>/../../gallery)")
    ap.add_argument("--solo", action="store_true", help="Include ONLY this single task in the gallery (default: include all built tasks in parent tasks dir)")
    ap.add_argument("--skip-live", action="store_true", help="Skip 60fps Live Photo rendering")
    ap.add_argument("--brand-left", default="Kyrie的AI实验室")
    ap.add_argument("--skill-name", default="kyrie-cinema-25d")
    ap.add_argument("--serve", action="store_true", help="Immediately launch live LAN dual HTTP+HTTPS server after building")
    ap.add_argument("--http-port", type=int, default=8125)
    ap.add_argument("--https-port", type=int, default=8443)
    args = ap.parse_args()

    py = sys.executable
    task_dir = Path(args.task_dir).expanduser().resolve()
    tasks_root = task_dir.parent
    gallery_dir = Path(args.gallery_dir).expanduser().resolve() if args.gallery_dir else (tasks_root.parent / "gallery")

    run_step([py, str(SCRIPTS_DIR / "verify_layers.py"), "--task-dir", str(task_dir)], "1/5 Verify RGBA Layers & Recomposite QA")

    if args.mode in ("spatial", "both"):
        run_step(
            [
                py, str(SCRIPTS_DIR / "build_interactive_card.py"),
                "--task-dir", str(task_dir),
                "--brand-left", args.brand_left,
                "--skill-name", args.skill_name,
            ],
            "2A/5 Build Interactive 4K 3D Holographic Card (HTML)",
        )

    if args.mode in ("gacha", "both"):
        gcmd = [
            py, str(SCRIPTS_DIR / "build_gacha_card.py"),
            "--task-dir", str(task_dir),
            "--theme", args.gacha_theme,
            "--brand-left", args.brand_left,
            "--https-port", str(args.https_port),
        ]
        if args.gacha_title:
            gcmd += ["--title", args.gacha_title]
        run_step(gcmd, "2B/5 Build AAA WebGL 3D Mythic Gacha Collector Card (HTML)")

    if not args.skip_live:
        run_step(
            [py, str(SCRIPTS_DIR / "build_live_photo.py"), "--task-dir", str(task_dir), "--fps", "60", "--duration", "4.0"],
            "3/5 Render 60fps Seamless-Loop Live Photo & Motion Photo Bundle",
        )

    gal_cmd = [
        py, str(SCRIPTS_DIR / "build_gallery_hub.py"),
        "--tasks-dir", str(tasks_root),
        "--out-dir", str(gallery_dir),
        "--brand-left", args.brand_left,
        "--skill-name", args.skill_name,
    ]
    if args.solo:
        gal_cmd += ["--task", task_dir.name]
    run_step(gal_cmd, "4/5 Build Apple Liquid Glass Spatial & Live Gallery")

    srv_cmd = [
        py, str(SCRIPTS_DIR / "serve_lan_https.py"),
        "--dir", str(gallery_dir),
        "--http-port", str(args.http_port),
        "--https-port", str(args.https_port),
    ]
    if not args.serve:
        srv_cmd.append("--qr-only")
        run_step(srv_cmd, "5/5 Generate Verified LAN HTTPS QR Code")
        print(f"\n[ALL DONE] Ready to launch mobile gyro gallery anytime:\n  python \"{SCRIPTS_DIR / 'serve_lan_https.py'}\" --dir \"{gallery_dir}\"", flush=True)
    else:
        run_step(srv_cmd, "5/5 Launch Dual HTTP + HTTPS Mobile Gyro Gallery Server")


if __name__ == "__main__":
    main()
