#!/usr/bin/env python3
"""
Native 2K / 4K Generator & True-Transparent RGBA Layer Extractor via Gemini Nano Banana 3 API
(Google official v1beta/interactions endpoint with native `background: "transparent"` support!)

Reads API key from standard GEMINI_API_KEY / GOOGLE_API_KEY environment variables (or custom --api-key-env, never logged).
Supports two modes:
  1) Layer Extraction Mode (`--task-dir <dir> --tier 4k`):
     Reads prompts.json + original_clean.png and extracts L1 (opaque) + L2..L5 (native RGBA alpha=0)
     at native 2K or 4K resolution into `<task-dir>/layers/L1.png..L5.png`.
  2) Direct Generation Mode (`--prompt <text> --out <path> [--refs r1 r2 ...] [--bg opaque|transparent]`):
     Generates a native 2K or 4K image (e.g., Hero artwork from multiple reference images).
"""
from __future__ import annotations
import argparse
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image
import io


DEFAULT_MODEL = "gemini-nano-banana-3"
INTERACTIONS_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"


def resolve_gemini_key(extra_env: str | None = None) -> str:
    candidates = tuple(k for k in (extra_env, "GEMINI_API_KEY", "GOOGLE_API_KEY") if k)
    for k in candidates:
        v = os.environ.get(k)
        if v and v.strip():
            return v.strip()
    if sys.platform == "win32":
        import winreg
        for root, sub in [
            (winreg.HKEY_CURRENT_USER, r"Environment"),
            (winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment"),
        ]:
            try:
                with winreg.OpenKey(root, sub) as h:
                    for k in candidates:
                        try:
                            val, _ = winreg.QueryValueEx(h, k)
                            if val and str(val).strip():
                                return str(val).strip()
                        except FileNotFoundError:
                            pass
            except OSError:
                pass
    raise RuntimeError("Missing Gemini API key! Set GEMINI_API_KEY (or GOOGLE_API_KEY) environment variable.")


def resolve_proxy() -> str | None:
    for k in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy"):
        v = os.environ.get(k)
        if v and v.strip():
            return v.strip()
    if sys.platform == "win32":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Internet Settings") as h:
                enabled, _ = winreg.QueryValueEx(h, "ProxyEnable")
                if enabled:
                    srv, _ = winreg.QueryValueEx(h, "ProxyServer")
                    if srv:
                        return srv if "://" in srv else f"http://{srv}"
        except OSError:
            pass
    return None


def mime_for_path(p: Path) -> str:
    ext = p.suffix.lower()
    if ext in (".jpg", ".jpeg"):
        return "image/jpeg"
    if ext == ".webp":
        return "image/webp"
    return "image/png"


def extract_image_bytes(body: dict) -> bytes | None:
    if isinstance(body.get("output_image"), dict) and body["output_image"].get("data"):
        return base64.b64decode(body["output_image"]["data"])
    for out in body.get("outputs", []) or []:
        if isinstance(out, dict) and out.get("type") == "image" and out.get("data"):
            return base64.b64decode(out["data"])
    for step in body.get("steps", []) or []:
        if step.get("type") != "model_output":
            continue
        for blk in step.get("content", []) or []:
            if isinstance(blk, dict) and blk.get("type") == "image" and blk.get("data"):
                return base64.b64decode(blk["data"])
    return None


def call_nano_banana_3(
    api_key: str,
    model: str,
    ref_paths: list[Path],
    prompt: str,
    aspect_ratio: str,
    image_size: str,
    background: str,
    proxy_url: str | None,
    thinking_level: str = "medium",
) -> bytes:
    inputs = []
    for rp in ref_paths:
        inputs.append({
            "type": "image",
            "mime_type": mime_for_path(rp),
            "data": base64.b64encode(rp.read_bytes()).decode("ascii"),
        })
    inputs.append({"type": "text", "text": prompt})

    payload = {
        "model": model,
        "input": inputs,
        "generation_config": {"thinking_level": thinking_level},
        "response_format": {
            "type": "image",
            "background": background,
            "mime_type": "image/png",
            "aspect_ratio": aspect_ratio,
            "image_size": image_size,
        },
    }
    data = json.dumps(payload).encode("utf-8")
    handlers = []
    if proxy_url:
        handlers.append(urllib.request.ProxyHandler({"http": proxy_url, "https": proxy_url}))
    opener = urllib.request.build_opener(*handlers)

    backoffs = [0, 3, 7, 15]
    last_err = None
    for attempt, delay in enumerate(backoffs, 1):
        if delay:
            time.sleep(delay)
        req = urllib.request.Request(
            INTERACTIONS_URL,
            data=data,
            method="POST",
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": api_key,
            },
        )
        try:
            with opener.open(req, timeout=480) as resp:
                body = json.loads(resp.read().decode("utf-8"))
            img = extract_image_bytes(body)
            if img:
                return img
            last_err = RuntimeError(f"Empty image payload (attempt {attempt}): {str(body)[:350]}")
            print(f"    [WARN] {last_err}", flush=True)
        except urllib.error.HTTPError as e:
            err_body = ""
            try:
                err_body = e.read().decode("utf-8", errors="ignore")[:350]
            except Exception:
                pass
            last_err = RuntimeError(f"HTTP {e.code} (attempt {attempt}): {err_body}")
            if 400 <= e.code < 500 and e.code not in (408, 409, 429):
                raise last_err
            print(f"    [RETRY] {last_err}", flush=True)
        except Exception as e:
            last_err = e
            print(f"    [RETRY] attempt {attempt}: {e}", flush=True)
    raise last_err or RuntimeError("Unknown error calling Nano Banana 3 API")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task-dir", default=None, help="Task folder containing task_meta.json & prompts.json")
    ap.add_argument("--prompt", default=None, help="Direct single-image generation prompt")
    ap.add_argument("--prompt-file", default=None, help="UTF-8 text file containing generation prompt")
    ap.add_argument("--refs", nargs="*", default=[], help="Reference image paths for direct generation")
    ap.add_argument("--out", default=None, help="Output PNG path for direct generation")
    ap.add_argument("--bg", choices=["auto", "transparent", "opaque"], default="opaque")
    ap.add_argument("--aspect", default="9:16")
    ap.add_argument("--tier", choices=["1k", "2k", "4k"], default="4k")
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--thinking", choices=["minimal", "medium", "high"], default="medium")
    ap.add_argument("--concurrency", type=int, default=2)
    ap.add_argument("--overwrite", action="store_true")
    ap.add_argument("--only", nargs="*", default=None, help="Optional subset of layer IDs e.g. L3 L5")
    ap.add_argument("--api-key-env", default=None, help="Optional custom environment variable name for Gemini API key")
    args = ap.parse_args()

    image_size = args.tier.upper()
    api_key = resolve_gemini_key(args.api_key_env)
    proxy_url = resolve_proxy()
    print(f"[NB3-API] model={args.model} tier={image_size} proxy={'yes' if proxy_url else 'none'}", flush=True)

    # Mode 2: Direct Single-Image Generation
    if args.prompt or args.prompt_file:
        prompt_text = Path(args.prompt_file).read_text(encoding="utf-8") if args.prompt_file else args.prompt
        if not args.out:
            raise ValueError("--out is required in direct generation mode")
        out_p = Path(args.out).expanduser().resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)
        ref_paths = [Path(r).expanduser().resolve() for r in args.refs]
        t0 = time.time()
        raw = call_nano_banana_3(
            api_key, args.model, ref_paths, prompt_text,
            args.aspect, image_size, args.bg, proxy_url, args.thinking
        )
        out_p.write_bytes(raw)
        im = Image.open(io.BytesIO(raw))
        print(f"[OK] {out_p} ({len(raw)//1024} KB, {im.size[0]}x{im.size[1]}, mode={im.mode}, {time.time()-t0:.1f}s)", flush=True)
        return

    # Mode 1: Task 5-Layer Extraction
    if not args.task_dir:
        raise ValueError("Specify either --task-dir or --prompt/--prompt-file")
    task_dir = Path(args.task_dir).expanduser().resolve()
    meta = json.loads((task_dir / "task_meta.json").read_text(encoding="utf-8"))
    prompts = json.loads((task_dir / "prompts.json").read_text(encoding="utf-8"))
    layers_dir = task_dir / "layers"
    layers_dir.mkdir(parents=True, exist_ok=True)

    ref_path = Path(meta["clean_image"])
    if not ref_path.exists():
        ref_path = task_dir / "original_clean.png"
    aspect_ratio = meta.get("aspect_ratio", args.aspect)

    only_set = set(args.only) if args.only else None
    todo = [l for l in prompts["layers"] if (only_set is None or l["id"] in only_set)]
    print(f"[TASK] {task_dir.name} | layers={[l['id'] for l in todo]} | aspect={aspect_ratio} | concurrency={args.concurrency}", flush=True)

    def run_one(layer: dict):
        lid = layer["id"]
        out_p = layers_dir / f"{lid}.png"
        if out_p.exists() and not args.overwrite:
            print(f"  [SKIP] {out_p.name} exists", flush=True)
            return
        bg = "opaque" if lid == "L1" else "transparent"
        print(f"  [START] {task_dir.name}/{out_p.name} (bg={bg})...", flush=True)
        t0 = time.time()
        raw = call_nano_banana_3(
            api_key, args.model, [ref_path], layer["prompt"],
            aspect_ratio, image_size, bg, proxy_url, args.thinking
        )
        out_p.write_bytes(raw)
        im = Image.open(io.BytesIO(raw))
        print(f"  [OK] {out_p.name} ({len(raw)//1024} KB, {im.size[0]}x{im.size[1]}, mode={im.mode}, bg={bg}, {time.time()-t0:.1f}s)", flush=True)

    with ThreadPoolExecutor(max_workers=max(1, min(5, args.concurrency))) as ex:
        list(ex.map(run_one, todo))

    # Align all layers to L1 exact 4K pixel dimensions if minor rounding differs
    l1_path = layers_dir / "L1.png"
    if l1_path.exists():
        base_size = Image.open(l1_path).size
        for layer in prompts["layers"]:
            p = layers_dir / f"{layer['id']}.png"
            if p.exists():
                im = Image.open(p)
                if im.size != base_size:
                    im = im.resize(base_size, Image.Resampling.LANCZOS)
                    im.save(p)
                    print(f"  [ALIGN] {p.name} resized to {base_size}", flush=True)
    print(f"[DONE] {task_dir.name} extraction complete!", flush=True)


if __name__ == "__main__":
    main()
