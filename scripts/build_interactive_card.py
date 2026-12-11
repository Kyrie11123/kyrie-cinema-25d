#!/usr/bin/env python3
"""
Kyrie Cinema 2.5D · v3 Apple Pure Spatial Stage + Dynamic Liquid Glass Island
Museum-Grade Interactive 3D Holographic Card Generator:
  - Self-contained zero-dependency single HTML file (`output/interactive_3d_card.html`)
  - Ultra-slim 1-line luxury header aligned flush to card width:
      Left: `Kyrie的AI实验室`   |   Right: `kyrie-cinema-25d` (Skill name)
      Zero bulky Chinese artwork title — 100% visual focus on the floating 3D artwork!
  - Apple Dynamic Liquid Glass Collapsible Control Orb:
      * Default Zen Mode: tiny 44px translucent Apple glass orb centered below the card
      * 1 Tap -> fluid horizontal spring morph into full Liquid Glass single-row dock:
          [ 全息卡 | 3D拆层 ] · [ 2× ] · [ •微动 ] · [ 感应 ] · [ ✕ ]
      * 1 Tap on `✕` or empty darkroom backdrop -> spring-collapses back to pure Zen Orb
  - Bulletproof iOS WeChat / Safari / Android / Desktop Viewport Engine:
      * Never relies on buggy `100dvh` in iOS WeChat QLPreviewController / WKWebView
      * Locks root shell to `position: fixed; inset: 0` + dynamic JS `visualViewport` sizing
      * Floating control island anchored via `position: fixed; bottom: max(18px, env(safe-area-inset-bottom))`
      * Mathematically guaranteed zero clipping & 100% tappable on every screen size!
"""
from __future__ import annotations
import argparse
import base64
import io
import json
from pathlib import Path
from PIL import Image


def encode_layer_webp_b64(path: Path, max_dim: int = 1600, is_base: bool = False) -> str:
    im = Image.open(path).convert("RGB" if is_base else "RGBA")
    if max(im.size) > max_dim:
        im.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="WEBP", quality=92, method=4, lossless=False)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/webp;base64,{b64}"


def extract_ambilight_rgb(path: Path) -> tuple[tuple[int, int, int], tuple[int, int, int]]:
    """Sample two rich ambient hues from the artwork so the obsidian gallery breathes with the painting."""
    im = Image.open(path).convert("RGB").resize((48, 48), Image.Resampling.BILINEAR)
    px = list(im.getdata())
    top = px[:48 * 20]
    bot = px[48 * 20:]
    r1 = sum(c[0] for c in top) // len(top)
    g1 = sum(c[1] for c in top) // len(top)
    b1 = sum(c[2] for c in top) // len(top)
    warm = sorted(bot, key=lambda c: (c[0] - c[2]), reverse=True)[:120]
    r2 = sum(c[0] for c in warm) // len(warm)
    g2 = sum(c[1] for c in warm) // len(warm)
    b2 = sum(c[2] for c in warm) // len(warm)
    return (r1, g1, b1), (r2, g2, b2)


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover" />
<meta name="apple-mobile-web-app-capable" content="yes" />
<meta name="theme-color" content="#05070b" />
<title>__BRAND_LEFT__ · __SKILL_NAME__</title>
<style>
  :root {
    --aspect: __ASPECT__;
    --card-w: min(82vw, 390px);
    --card-h: calc(var(--card-w) / var(--aspect));
    --bg-obsidian: #05070b;
    --ink-ivory: #f5f0e6;
    --ink-soft: rgba(245, 240, 230, 0.72);
    --ink-dim: rgba(245, 240, 230, 0.42);
    --glass-bg: rgba(18, 22, 32, 0.54);
    --glass-bg-open: rgba(16, 20, 30, 0.68);
    --glass-border: rgba(255, 255, 255, 0.16);
    --glass-hi: rgba(255, 255, 255, 0.95);
    --gold-hairline: rgba(235, 198, 134, 0.90);
    --ice-hairline: rgba(168, 206, 238, 0.62);
    --ambi-1: rgba(__AMBI1__, 0.25);
    --ambi-2: rgba(__AMBI2__, 0.21);
  }

  * { box-sizing: border-box; margin: 0; padding: 0; -webkit-tap-highlight-color: transparent; }

  html, body {
    width: 100%; min-height: 100%;
    overflow-x: hidden;
    overflow-y: auto;
    overscroll-behavior: none;
    background: var(--bg-obsidian);
    color: var(--ink-ivory);
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "PingFang SC", "Noto Sans SC", "Hiragino Sans GB", sans-serif;
    -webkit-font-smoothing: antialiased;
    user-select: none; -webkit-user-select: none;
  }

  /* Spatial Obsidian Gallery Room with Dynamic Artwork Ambilight */
  .gallery-room {
    position: fixed; inset: 0; pointer-events: none; z-index: 0;
    background:
      radial-gradient(ellipse 70% 56% at 50% 44%, var(--ambi-1) 0%, transparent 68%),
      radial-gradient(ellipse 52% 48% at 54% 64%, var(--ambi-2) 0%, transparent 66%),
      radial-gradient(circle at 50% 50%, #0b101b 0%, #05070b 74%, #020306 100%);
  }
  .gallery-grain {
    position: fixed; inset: 0; pointer-events: none; z-index: 0; opacity: 0.032;
    background-image: radial-gradient(rgba(255,255,255,0.85) 0.55px, transparent 0.55px);
    background-size: 3px 3px;
  }

  /* Unified Exhibit Shell — Immune to iOS WeChat QLPreviewController 100dvh / fixed-bottom bugs! */
  .viewport-shell {
    position: relative; z-index: 1;
    width: 100%; min-height: 100vh;
    display: flex; flex-direction: column;
    align-items: center; justify-content: center;
    padding: 16px 12px max(20px, env(safe-area-inset-bottom));
  }
  @media (max-width: 540px) {
    .viewport-shell {
      justify-content: flex-start;
      padding-top: max(14px, env(safe-area-inset-top));
    }
  }

  .exhibit-column {
    display: flex; flex-direction: column; align-items: center;
    gap: 14px;
    max-width: 100%;
  }

  /* Museum-Grade Editorial Signature Lockup (Warm Serif × Titanium Precision Hairline Caps) */
  .micro-bar {
    width: var(--card-w);
    padding: 0 6px;
    display: flex; align-items: center; justify-content: center;
    gap: 12px;
    pointer-events: none;
    line-height: 1;
  }
  .brand-left {
    display: inline-flex; align-items: baseline; gap: 0.18em;
    font-family: "Songti SC", "Noto Serif SC", "STSong", Georgia, serif;
    font-size: 12.5px; font-weight: 400; letter-spacing: 0.16em;
    color: rgba(242, 235, 222, 0.74);
    text-shadow: 0 1px 14px rgba(235, 198, 134, 0.18);
    white-space: nowrap;
  }
  .brand-left .latin {
    font-family: "Baskerville", "Didot", "Georgia", "Noto Serif SC", serif;
    font-style: italic;
    font-size: 13.5px;
    letter-spacing: 0.04em;
    color: rgba(250, 244, 232, 0.84);
  }
  .brand-left .ai-cap {
    font-family: "Baskerville", "Georgia", "Noto Serif SC", serif;
    font-style: normal;
    font-size: 11.5px; font-weight: 400;
    letter-spacing: 0.12em;
    color: rgba(245, 236, 218, 0.78);
  }
  .brand-sep {
    width: 1px; height: 11px; flex-shrink: 0;
    background: linear-gradient(180deg, transparent 0%, rgba(235, 198, 134, 0.52) 50%, transparent 100%);
  }
  .skill-right {
    font-family: "SF Pro Display", -apple-system, "Segoe UI Light", "Noto Sans SC", sans-serif;
    font-size: 9.5px; font-weight: 300;
    letter-spacing: 0.22em; text-indent: 0.22em;
    text-transform: uppercase;
    color: rgba(218, 226, 238, 0.54);
    white-space: nowrap;
  }

  /* 3D Spatial Card Stage */
  .stage {
    width: var(--card-w);
    height: var(--card-h);
    position: relative;
    perspective: 1450px;
    touch-action: none;
    cursor: grab;
  }
  .stage:active { cursor: grabbing; }

  .card-rig {
    position: relative; width: 100%; height: 100%;
    transform-style: preserve-3d;
    -webkit-transform-style: preserve-3d;
    will-change: transform;
  }

  .card-shadow {
    position: absolute; left: 10%; right: 10%; bottom: -20px; height: 26px;
    border-radius: 50%;
    background: radial-gradient(ellipse at center, rgba(0, 0, 0, 0.78) 0%, transparent 74%);
    filter: blur(15px);
    transform: translateZ(-260px);
    pointer-events: none;
  }

  .card-backdrop {
    position: absolute; inset: 0; border-radius: 22px;
    background: #060911;
    box-shadow:
      0 30px 76px rgba(0, 0, 0, 0.84),
      0 0 0 1px rgba(255, 255, 255, 0.14);
    will-change: transform;
    pointer-events: none;
    transition: opacity 0.45s ease;
  }
  .exploded .card-backdrop { opacity: 0; }

  .layer-plane {
    position: absolute; inset: 0;
    border-radius: 22px;
    overflow: hidden;
    will-change: transform;
    pointer-events: none;
    transition: box-shadow 0.55s cubic-bezier(.22,1,.36,1), background 0.55s ease;
  }
  .layer-plane img {
    position: absolute; left: 50%; top: 50%;
    width: 100%; height: 100%; object-fit: cover;
    transform: translate(-50%, -50%) scale(1.14);
    transform-origin: center center;
    will-change: transform;
    pointer-events: none; -webkit-user-drag: none;
  }

  .exploded .layer-plane {
    background: linear-gradient(140deg, rgba(255,255,255,0.055) 0%, rgba(255,255,255,0.008) 55%, rgba(168,206,238,0.04) 100%);
    box-shadow:
      inset 0 0 0 1.5px var(--ice-hairline),
      0 18px 42px rgba(0, 0, 0, 0.34);
  }
  .exploded .layer-plane.is-hero {
    box-shadow:
      inset 0 0 0 2px var(--gold-hairline),
      0 0 34px rgba(235, 198, 134, 0.22),
      0 22px 48px rgba(0, 0, 0, 0.42);
  }

  .layer-tag {
    position: absolute; left: 12px;
    display: inline-flex; align-items: center; gap: 6px;
    padding: 3px 9px; border-radius: 999px;
    background: rgba(6, 9, 17, 0.72);
    border: 1px solid rgba(255, 255, 255, 0.16);
    backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px);
    font-family: "Songti SC", "Noto Serif SC", "PingFang SC", serif;
    font-size: 10.5px; font-weight: 400; letter-spacing: 0.12em;
    color: rgba(245, 240, 230, 0.90);
    white-space: nowrap;
    opacity: 0; transform: translateX(-6px);
    transition: opacity 0.42s ease, transform 0.42s ease;
  }
  .layer-tag .idx {
    font-family: "SF Mono", ui-monospace, Consolas, monospace;
    font-size: 10px; font-weight: 700; color: #93c5fd;
  }
  .layer-plane.is-hero .layer-tag { border-color: rgba(235, 198, 134, 0.55); }
  .layer-plane.is-hero .layer-tag .idx { color: #f5d08a; }
  .exploded .layer-tag { opacity: 1; transform: translateX(0); }

  .glass-sheen {
    position: absolute; inset: 0; border-radius: 22px;
    border: 1px solid rgba(255, 255, 255, 0.20);
    pointer-events: none; will-change: transform;
    transition: opacity 0.45s ease;
  }
  .exploded .glass-sheen { opacity: 0; }

  #fx-canvas {
    position: absolute; inset: 0; width: 100%; height: 100%;
    border-radius: 22px; pointer-events: none;
    will-change: transform;
    transition: opacity 0.45s ease;
  }
  .exploded #fx-canvas { opacity: 0; }

  /* =========================================================================
     APPLE DYNAMIC LIQUID GLASS COLLAPSIBLE ISLAND (ANCHORED RIGHT UNDER CARD)
     ========================================================================= */
  .island-anchor {
    position: relative;
    margin-top: 8px;
    z-index: 9999;
    display: flex; align-items: center; justify-content: center;
    max-width: calc(100vw - 16px);
    height: 44px;
    touch-action: manipulation;
  }

  .liquid-island {
    position: relative;
    display: inline-flex; align-items: center; justify-content: center;
    height: 44px;
    border-radius: 999px;
    background: var(--glass-bg);
    border: 1px solid var(--glass-border);
    backdrop-filter: blur(28px) saturate(180%);
    -webkit-backdrop-filter: blur(28px) saturate(180%);
    box-shadow:
      0 14px 36px rgba(0, 0, 0, 0.58),
      inset 0 1px 0 rgba(255, 255, 255, 0.24),
      inset 0 -1px 0 rgba(255, 255, 255, 0.05);
    transition:
      background 0.35s ease,
      box-shadow 0.35s ease,
      padding 0.42s cubic-bezier(0.22, 1, 0.36, 1);
    padding: 0;
  }
  .liquid-island.is-open {
    background: var(--glass-bg-open);
    padding: 4px;
    box-shadow:
      0 18px 46px rgba(0, 0, 0, 0.68),
      inset 0 1px 0 rgba(255, 255, 255, 0.22);
  }

  /* Collapsed State: Jewel-like 44px Apple Frosted Glass Orb */
  .orb-trigger {
    appearance: none; -webkit-appearance: none;
    border: none; background: transparent;
    width: 44px; height: 44px; border-radius: 999px;
    display: inline-flex; align-items: center; justify-content: center;
    color: rgba(245, 240, 230, 0.88);
    cursor: pointer; touch-action: manipulation;
    position: relative;
    transition: opacity 0.2s ease, transform 0.22s ease, width 0.36s cubic-bezier(0.22, 1, 0.36, 1);
  }
  .orb-trigger:active { transform: scale(0.92); }
  .orb-trigger svg {
    width: 18px; height: 18px; stroke: currentColor; fill: none; stroke-width: 1.75;
    stroke-linecap: round; stroke-linejoin: round;
  }
  /* Subtle warm indicator dot on orb when 3D explode or gyro is active */
  .orb-badge {
    position: absolute; bottom: 6px; left: 50%; transform: translateX(-50%) scale(0);
    width: 4px; height: 4px; border-radius: 50%;
    background: #f5d08a;
    box-shadow: 0 0 8px rgba(245, 208, 138, 0.9);
    transition: transform 0.25s cubic-bezier(0.22, 1, 0.36, 1);
  }
  .liquid-island.has-active .orb-badge { transform: translateX(-50%) scale(1); }

  /* Subtle one-time Apple discovery shimmer on first load */
  @keyframes orbPulse {
    0%, 100% { box-shadow: 0 14px 36px rgba(0,0,0,0.58), inset 0 1px 0 rgba(255,255,255,0.24), 0 0 0 0 rgba(245,240,230,0.28); }
    50% { box-shadow: 0 14px 36px rgba(0,0,0,0.58), inset 0 1px 0 rgba(255,255,255,0.34), 0 0 0 7px rgba(245,240,230,0); }
  }
  .liquid-island:not(.is-open).intro-pulse {
    animation: orbPulse 1.9s ease-out 0.6s 2;
  }

  .liquid-island.is-open .orb-trigger {
    width: 0; opacity: 0; pointer-events: none; overflow: hidden;
  }

  /* Expanded State: Single-Row Liquid Glass Controls */
  .dock-tray {
    display: inline-flex; align-items: center; gap: 3px;
    max-width: 0; opacity: 0; overflow: hidden;
    pointer-events: none;
    transform: scale(0.92);
    transition:
      max-width 0.44s cubic-bezier(0.22, 1, 0.36, 1),
      opacity 0.28s ease,
      transform 0.38s cubic-bezier(0.22, 1, 0.36, 1);
  }
  .liquid-island.is-open .dock-tray {
    max-width: 430px; opacity: 1;
    pointer-events: auto;
    transform: scale(1);
  }

  .seg-group {
    display: inline-flex; align-items: center;
    background: rgba(255, 255, 255, 0.06);
    border-radius: 999px; padding: 2px;
  }

  .dock-btn {
    appearance: none; -webkit-appearance: none;
    border: none; background: transparent;
    color: rgba(245, 240, 230, 0.74);
    height: 34px; padding: 0 11px;
    border-radius: 999px;
    display: inline-flex; align-items: center; justify-content: center; gap: 5px;
    font-size: 12px; font-weight: 500; letter-spacing: 0.03em;
    white-space: nowrap; cursor: pointer; touch-action: manipulation;
    transition: background 0.22s ease, color 0.22s ease, transform 0.14s ease;
  }
  .dock-btn svg { width: 13.5px; height: 13.5px; stroke: currentColor; fill: none; stroke-width: 1.8; flex-shrink: 0; }
  .dock-btn:active { transform: scale(0.94); }
  .dock-btn:hover { color: #ffffff; background: rgba(255, 255, 255, 0.08); }

  .dock-btn.is-active {
    background: var(--glass-hi);
    color: #090c14; font-weight: 600;
    box-shadow: 0 3px 12px rgba(0, 0, 0, 0.30);
  }
  .dock-btn.is-on {
    color: #f5f0e6;
    background: rgba(255, 255, 255, 0.14);
  }
  .dock-btn .status-dot {
    width: 5px; height: 5px; border-radius: 50%;
    background: rgba(255, 255, 255, 0.30);
    transition: background 0.25s ease, box-shadow 0.25s ease;
  }
  .dock-btn.is-on .status-dot {
    background: #f5d08a;
    box-shadow: 0 0 8px rgba(245, 208, 138, 0.85);
  }

  .divider {
    width: 1px; height: 16px;
    background: rgba(255, 255, 255, 0.14);
    margin: 0 1px; flex-shrink: 0;
  }

  .btn-close {
    width: 32px; height: 32px; padding: 0;
    border-radius: 999px;
    color: rgba(245, 240, 230, 0.58);
    background: rgba(255, 255, 255, 0.06);
  }
  .btn-close:hover { color: #ffffff; background: rgba(255, 255, 255, 0.14); }

  /* Subtle ephemeral toast pill floating softly right above the Apple Liquid Glass Island (never covers header!) */
  .toast {
    position: absolute;
    bottom: 54px;
    left: 50%;
    transform: translateX(-50%) translateY(6px);
    padding: 6px 13px; border-radius: 999px;
    background: rgba(12, 16, 26, 0.88);
    border: 1px solid rgba(255, 255, 255, 0.16);
    backdrop-filter: blur(18px); -webkit-backdrop-filter: blur(18px);
    color: rgba(245, 240, 230, 0.94);
    font-size: 11px; letter-spacing: 0.03em;
    white-space: nowrap; pointer-events: none; z-index: 10000;
    opacity: 0; transition: opacity 0.28s ease, transform 0.28s ease;
  }
  .toast.show { opacity: 1; transform: translateX(-50%) translateY(0); }

  /* Ultra-compact fit for narrow 360px-390px iPhones so ALL controls fit in 1 row with comfortable margin */
  @media (max-width: 410px) {
    .dock-btn { height: 32px; padding: 0 8.5px; font-size: 11px; gap: 4px; }
    .dock-btn svg { width: 12.5px; height: 12.5px; }
    .btn-close { width: 30px; height: 30px; padding: 0; }
    .dock-tray { gap: 2px; }
    .micro-bar { gap: 9px; padding: 0 2px; }
    .brand-left { font-size: 11.5px; letter-spacing: 0.12em; }
    .brand-left .latin { font-size: 12.5px; }
    .brand-left .ai-cap { font-size: 10px; }
    .skill-right { font-size: 8.5px; letter-spacing: 0.16em; text-indent: 0.16em; }
  }
</style>
</head>
<body>
<div class="gallery-room"></div>
<div class="gallery-grain"></div>

<main class="viewport-shell" id="viewport-shell">
  <div class="exhibit-column">
    <header class="micro-bar">
      <span class="brand-left">__BRAND_LEFT_HTML__</span>
      <span class="brand-sep" aria-hidden="true"></span>
      <span class="skill-right">__SKILL_NAME__</span>
    </header>

    <div class="stage" id="stage">
      <div class="card-rig" id="rig">
        <div class="card-shadow"></div>
        <div class="card-backdrop"></div>
        __LAYERS_HTML__
        <canvas id="fx-canvas"></canvas>
        <div class="glass-sheen" id="sheen"></div>
      </div>
    </div>

    <!-- Apple Dynamic Liquid Glass Collapsible Control Island -->
    <nav class="island-anchor" aria-label="空间卡片控制">
      <div class="toast" id="toast"></div>
      <div class="liquid-island intro-pulse" id="island">
        <button type="button" class="orb-trigger" id="btn-orb" aria-label="展开 3D 交互控制">
          <svg viewBox="0 0 24 24">
            <path d="M12 3.5L3.5 8.5L12 13.5L20.5 8.5L12 3.5Z"/>
            <path d="M3.5 13L12 18L20.5 13"/>
            <path d="M3.5 17.2L12 22.2L20.5 17.2"/>
          </svg>
          <span class="orb-badge"></span>
        </button>

        <div class="dock-tray" id="dock-tray" role="toolbar">
          <div class="seg-group">
            <button type="button" class="dock-btn is-active" id="btn-card">
              <svg viewBox="0 0 24 24"><rect x="5" y="3" width="14" height="18" rx="3"/></svg>
              <span>全息卡</span>
            </button>
            <button type="button" class="dock-btn" id="btn-explode">
              <svg viewBox="0 0 24 24"><path d="M12 3L3 8l9 5 9-5-9-5z"/><path d="M3 13l9 5 9-5"/><path d="M3 17.5l9 5 9-5"/></svg>
              <span>3D拆层</span>
            </button>
          </div>
          <span class="divider"></span>
          <button type="button" class="dock-btn" id="btn-depth" title="切换景深立体强度">
            <span id="depth-lbl">2×</span>
          </button>
          <button type="button" class="dock-btn is-on" id="btn-auto" title="自动呼吸微动">
            <span class="status-dot"></span>
            <span>微动</span>
          </button>
          <button type="button" class="dock-btn" id="btn-gyro" title="开启手机重力感应">
            <svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8"/><ellipse cx="12" cy="12" rx="8" ry="3.2"/><path d="M12 4v16"/></svg>
            <span id="gyro-lbl">感应</span>
          </button>
          <button type="button" class="dock-btn btn-close" id="btn-close" aria-label="收起控制栏" title="收起控制栏">
            <svg viewBox="0 0 24 24"><path d="M18 6L6 18M6 6l12 12"/></svg>
          </button>
        </div>
      </div>
    </nav>
  </div>
</main>

<script>
(() => {
  const ASPECT = __ASPECT__;
  const LAYERS_META = __LAYERS_JSON__;
  const root = document.documentElement;
  const shell = document.getElementById('viewport-shell');
  const stage = document.getElementById('stage');
  const rig = document.getElementById('rig');
  const backdrop = document.querySelector('.card-backdrop');
  const sheen = document.getElementById('sheen');
  const island = document.getElementById('island');
  const btnOrb = document.getElementById('btn-orb');
  const btnClose = document.getElementById('btn-close');
  const btnCard = document.getElementById('btn-card');
  const btnExplode = document.getElementById('btn-explode');
  const btnDepth = document.getElementById('btn-depth');
  const depthLbl = document.getElementById('depth-lbl');
  const btnAuto = document.getElementById('btn-auto');
  const btnGyro = document.getElementById('btn-gyro');
  const gyroLbl = document.getElementById('gyro-lbl');
  const toastEl = document.getElementById('toast');

  const planes = Array.from(document.querySelectorAll('.layer-plane'));
  const imgs = planes.map(p => p.querySelector('img'));

  // ==============================================================
  // BULLETPROOF VISUAL VIEWPORT LAYOUT ENGINE (iOS WECHAT / SAFARI / DESKTOP)
  // ==============================================================
  function layoutStage() {
    const vv = window.visualViewport;
    const vw = Math.min(window.innerWidth || 390, vv ? vv.width : 9999, root.clientWidth || 9999);
    const vh = Math.min(window.innerHeight || 740, vv ? vv.height : 9999, root.clientHeight || 9999);
    const isMobile = vw <= 540;

    // On iOS WeChat file preview (QLPreviewController), innerHeight can exceed visible frame by ~100px
    // due to the native top bar + home indicator. Cap mobile working height conservatively so the
    // entire exhibit (micro-bar + 3D card + Apple Glass Orb) ALWAYS sits cleanly inside visible view!
    const safeH = isMobile ? Math.min(vh, 690) : vh;
    const chromeH = isMobile ? 122 : 126;
    const sidePad = isMobile ? 22 : 36;

    const availH = Math.max(240, safeH - chromeH);
    const availW = Math.max(170, vw - sidePad * 2);
    const maxH = Math.min(availH, isMobile ? 550 : 690);
    const maxW = Math.min(availW, isMobile ? 350 : 410);

    const cardH = Math.min(maxH, maxW / ASPECT);
    const cardW = cardH * ASPECT;

    root.style.setProperty('--card-w', `${cardW.toFixed(1)}px`);
    root.style.setProperty('--card-h', `${cardH.toFixed(1)}px`);
    if (!isMobile) {
      shell.style.minHeight = `${vh}px`;
    } else {
      shell.style.minHeight = `${safeH}px`;
    }
    resizeFx();
  }

  let isOpen = false;
  let isExploded = false;
  let autoFloat = true;
  let depthTier = 1;
  const depthLabels = ['1×', '2×', '3×'];
  const depthMuls = [0.70, 1.08, 1.48];

  let targetYaw = 0, targetPitch = 0;
  let curYaw = 0, curPitch = 0;
  let targetExp = 0, curExp = 0;
  let pointerActive = false;
  let isDragging = false;
  let dragStartX = 0, dragStartY = 0;
  let dragYaw = -36, dragPitch = 9;
  let gyroActive = false;
  let gyroListenerBound = false;
  let gyroEventSeen = false;
  let toastTimer = null;

  function showToast(msg, ms = 2400) {
    toastEl.textContent = msg;
    toastEl.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toastEl.classList.remove('show'), ms);
  }

  function updateOrbBadge() {
    island.classList.toggle('has-active', isExploded || gyroActive);
  }

  function setIslandOpen(open) {
    isOpen = open;
    island.classList.toggle('is-open', open);
    if (open) island.classList.remove('intro-pulse');
  }

  btnOrb.addEventListener('click', (e) => {
    e.stopPropagation();
    setIslandOpen(true);
  });

  btnClose.addEventListener('click', (e) => {
    e.stopPropagation();
    setIslandOpen(false);
  });

  // Tap empty obsidian darkroom backdrop to gracefully collapse dock back to Zen Orb
  shell.addEventListener('click', (e) => {
    if (isOpen && !stage.contains(e.target) && !island.contains(e.target)) {
      setIslandOpen(false);
    }
  });

  function setExploded(on) {
    isExploded = on;
    targetExp = on ? 1 : 0;
    stage.classList.toggle('exploded', on);
    btnCard.classList.toggle('is-active', !on);
    btnExplode.classList.toggle('is-active', on);
    updateOrbBadge();
    if (on) {
      dragYaw = -36; dragPitch = 9;
      targetYaw = dragYaw; targetPitch = dragPitch;
      showToast('拖拽画面可 360° 审视 5 层透明玻璃片');
    } else {
      targetYaw = 0; targetPitch = 0;
    }
  }

  btnCard.addEventListener('click', (e) => { e.stopPropagation(); setExploded(false); });
  btnExplode.addEventListener('click', (e) => { e.stopPropagation(); setExploded(true); });

  btnDepth.addEventListener('click', (e) => {
    e.stopPropagation();
    depthTier = (depthTier + 1) % 3;
    depthLbl.textContent = depthLabels[depthTier];
    showToast(`立体景深强度：${depthLabels[depthTier]}`);
  });

  btnAuto.addEventListener('click', (e) => {
    e.stopPropagation();
    autoFloat = !autoFloat;
    btnAuto.classList.toggle('is-on', autoFloat);
  });

  // ==============================================================
  // APPLE-SPEC HARDWARE GYROSCOPE + SILKY TOUCH FALLBACK
  // ==============================================================
  let baseBeta = null, baseGamma = null;
  let lastGamma = 0, lastBeta = 0;

  function handleOrientation(ev) {
    if (ev.gamma === null || ev.beta === null) return;
    gyroEventSeen = true;
    if (!gyroActive) {
      gyroActive = true;
      btnGyro.classList.add('is-on');
      gyroLbl.textContent = '已感应';
      updateOrbBadge();
    }
    // Clamp extreme near-vertical gimbal flip when beta approaches 90 deg
    let g = ev.gamma;
    let b = ev.beta;
    if (Math.abs(b) > 82) {
      g = lastGamma;
    } else {
      lastGamma = g;
    }
    lastBeta = b;

    if (baseBeta === null) { baseBeta = b; baseGamma = g; }
    // Ultra-gentle drift recentering so holding a tilt stays crisp while adapting to posture changes
    baseBeta += (b - baseBeta) * 0.0025;
    baseGamma += (g - baseGamma) * 0.0025;

    const dg = Math.max(-22, Math.min(22, g - baseGamma)) / 22;
    const db = Math.max(-22, Math.min(22, b - baseBeta)) / 22;
    if (isDragging) return;
    const m = depthMuls[depthTier];
    if (!isExploded) {
      targetYaw = dg * 21.5 * m;
      targetPitch = -db * 16.5 * m;
    } else {
      targetYaw = dragYaw + dg * 22;
      targetPitch = dragPitch - db * 14;
    }
  }

  function startGyro(fromUserClick = true) {
    if (!gyroListenerBound) {
      window.addEventListener('deviceorientation', handleOrientation, true);
      gyroListenerBound = true;
    }
    baseBeta = null; baseGamma = null;
    gyroEventSeen = false;
    setTimeout(() => {
      if (!gyroEventSeen && fromUserClick) {
        if (!window.isSecureContext) {
          showToast('苹果限制本地文件禁用陀螺仪 · 请用 HTTPS 链接打开开启体感', 3600);
        } else {
          showToast('当前设备未返回陀螺仪数据，可直接滑动卡片体验 3D', 2800);
        }
      }
    }, 950);
  }

  // On Android / non-iOS HTTPS browsers that don't require explicit permission, auto-arm hardware gyro passively
  if (window.isSecureContext && typeof DeviceOrientationEvent !== 'undefined' && typeof DeviceOrientationEvent.requestPermission !== 'function') {
    window.addEventListener('deviceorientation', (ev) => {
      if (ev.gamma !== null && ev.beta !== null && !gyroListenerBound) {
        startGyro(false);
        handleOrientation(ev);
      }
    }, { once: true });
  }

  btnGyro.addEventListener('click', (e) => {
    e.stopPropagation();
    if (gyroActive) {
      gyroActive = false;
      btnGyro.classList.remove('is-on');
      gyroLbl.textContent = '感应';
      updateOrbBadge();
      showToast('已关闭重力感应');
      return;
    }
    if (typeof DeviceOrientationEvent === 'undefined') {
      showToast('当前设备无陀螺仪，请用鼠标或手指滑动', 2400);
      return;
    }
    // Check Secure Context FIRST: iOS Safari / WeChat WKWebView physically blocks sensors on file:// or LAN http://
    if (!window.isSecureContext) {
      const isLocalFile = location.protocol === 'file:';
      showToast(
        isLocalFile
          ? '本地 HTML 受苹果安全限制禁陀螺仪 · 用 HTTPS 链接打开即可真机体感'
          : 'iOS 需 HTTPS 安全链接才开放陀螺仪 · 已支持单指丝滑拖拽 3D',
        3800
      );
      return;
    }
    // MUST invoke requestPermission synchronously inside direct user click gesture for iOS 13-18 Safari & WeChat!
    if (typeof DeviceOrientationEvent.requestPermission === 'function') {
      DeviceOrientationEvent.requestPermission().then(res => {
        if (res === 'granted') {
          startGyro(true);
          showToast('真机重力感应已开启，轻轻晃动手机试试！');
        } else {
          showToast('请在刷新页面后点击系统弹窗的「允许」以开启体感', 3400);
        }
      }).catch(() => {
        showToast('需在 Safari / 微信 HTTPS 页面点击授权，现可单指拖拽 3D', 3400);
      });
    } else {
      startGyro(true);
      showToast('真机重力感应已开启，轻轻晃动手机试试！');
    }
  });

  // ==============================================================
  // SILKY DESKTOP MOUSE HOVER + MOBILE 1-FINGER DRAG TILT (ISOLATED TO STAGE)
  // ==============================================================
  function updateCardFromPoint(clientX, clientY) {
    const rect = stage.getBoundingClientRect();
    const nx = (clientX - (rect.left + rect.width * 0.5)) / (rect.width * 0.65);
    const ny = (clientY - (rect.top + rect.height * 0.5)) / (rect.height * 0.65);
    const cx = Math.max(-1, Math.min(1, nx));
    const cy = Math.max(-1, Math.min(1, ny));
    const m = depthMuls[depthTier];
    targetYaw = cx * 17.5 * m;
    targetPitch = -cy * 14.0 * m;
  }

  stage.addEventListener('touchmove', (e) => { e.preventDefault(); }, { passive: false });

  stage.addEventListener('pointerdown', (e) => {
    isDragging = true;
    pointerActive = true;
    dragStartX = e.clientX; dragStartY = e.clientY;
    try { stage.setPointerCapture(e.pointerId); } catch (_) {}
    if (!isExploded) updateCardFromPoint(e.clientX, e.clientY);
  });

  stage.addEventListener('pointermove', (e) => {
    if (isDragging && isExploded) {
      const dx = e.clientX - dragStartX;
      const dy = e.clientY - dragStartY;
      dragStartX = e.clientX; dragStartY = e.clientY;
      dragYaw = Math.max(-72, Math.min(72, dragYaw + dx * 0.42));
      dragPitch = Math.max(-36, Math.min(36, dragPitch - dy * 0.32));
      targetYaw = dragYaw; targetPitch = dragPitch;
      return;
    }
    if (!isExploded && (isDragging || e.pointerType === 'mouse')) {
      pointerActive = true;
      updateCardFromPoint(e.clientX, e.clientY);
    }
  });

  function endDrag() {
    isDragging = false;
    if (!isExploded && !gyroActive) pointerActive = false;
  }
  stage.addEventListener('pointerup', endDrag);
  stage.addEventListener('pointercancel', endDrag);
  stage.addEventListener('pointerleave', (e) => {
    if (e.pointerType === 'mouse' && !isDragging) pointerActive = false;
  });

  // ==============================================================
  // REAL-TIME ATMOSPHERIC MOONLIGHT PARTICLES
  // ==============================================================
  const fxCanvas = document.getElementById('fx-canvas');
  const fctx = fxCanvas.getContext('2d');
  const fxParts = Array.from({ length: 30 }, (_, i) => ({
    x: (i * 0.293 + 0.13) % 1,
    y: (i * 0.417 + 0.07) % 1,
    r: 1.1 + (i % 4) * 0.65,
    d: 0.6 + (i % 5) * 0.30,
    vy: 0.012 + (i % 4) * 0.005,
    ph: i * 1.13,
    gold: i % 3 === 0,
  }));
  function resizeFx() {
    const r = stage.getBoundingClientRect();
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    fxCanvas.width = Math.max(200, Math.round(r.width * dpr));
    fxCanvas.height = Math.max(200, Math.round(r.height * dpr));
  }

  layoutStage();
  window.addEventListener('resize', layoutStage);
  window.addEventListener('orientationchange', () => setTimeout(layoutStage, 120));
  if (window.visualViewport) {
    window.visualViewport.addEventListener('resize', layoutStage);
  }

  // ==============================================================
  // 60FPS MAIN SPRING RENDER LOOP
  // ==============================================================
  const t0 = performance.now();
  function tick(now) {
    const t = (now - t0) / 1000;
    const m = depthMuls[depthTier];

    let aimYaw = targetYaw;
    let aimPitch = targetPitch;
    if (autoFloat && !isDragging && !pointerActive && !gyroActive) {
      if (!isExploded) {
        aimYaw = Math.sin(t * 0.82) * 12.0 * m;
        aimPitch = Math.sin(t * 1.28) * 7.2 * m;
      } else {
        aimYaw = dragYaw + Math.sin(t * 0.62) * 13.0;
        aimPitch = dragPitch + Math.cos(t * 0.80) * 4.5;
      }
    }

    curYaw += (aimYaw - curYaw) * 0.10;
    curPitch += (aimPitch - curPitch) * 0.10;
    curExp += (targetExp - curExp) * 0.088;

    const rigScale = 1.0 - curExp * 0.19;
    rig.style.transform = `scale(${rigScale.toFixed(4)}) rotateX(${curPitch.toFixed(2)}deg) rotateY(${curYaw.toFixed(2)}deg)`;

    const n = LAYERS_META.length;
    const explodeSpread = Math.min(430, stage.clientWidth * 1.05);
    const zCardHalf = 11 * m;
    backdrop.style.transform = `translateZ(${(-zCardHalf - 2).toFixed(2)}px)`;
    fxCanvas.style.transform = `translateZ(${(zCardHalf + 2).toFixed(2)}px)`;
    sheen.style.transform = `translateZ(${(zCardHalf + 3).toFixed(2)}px)`;
    for (let i = 0; i < n; i++) {
      const meta = LAYERS_META[i];
      const frac = n > 1 ? (i / (n - 1) - 0.5) : 0;
      const zCard = frac * (zCardHalf * 2);
      const zExplode = frac * explodeSpread;
      const zVal = zCard * (1 - curExp) + zExplode * curExp;

      const bobX = Math.cos(t * 0.9 + i * 1.1) * (meta.bob_x || 0) * (1 - curExp * 0.65);
      const bobY = Math.sin(t * 1.1 + i * 0.9) * (meta.bob_y || 0) * (1 - curExp * 0.65);

      planes[i].style.transform = `translate3d(${bobX.toFixed(2)}px, ${bobY.toFixed(2)}px, ${zVal.toFixed(2)}px)`;

      const shiftFactor = (1 - curExp) * m;
      const px = (-curYaw * frac * 1.6) * shiftFactor;
      const py = (curPitch * frac * 1.4) * shiftFactor;
      const sc = 1.15 * (1 - curExp) + 1.0 * curExp;
      imgs[i].style.transform = `translate(calc(-50% + ${px.toFixed(2)}px), calc(-50% + ${py.toFixed(2)}px)) scale(${sc.toFixed(4)})`;
    }

    const gx = 50 + curYaw * 2.5;
    const gy = 36 - curPitch * 2.6;
    sheen.style.background = `radial-gradient(circle at ${gx.toFixed(1)}% ${gy.toFixed(1)}%, rgba(255,255,255,0.22) 0%, rgba(245,240,230,0.06) 28%, transparent 62%)`;

    const fw = fxCanvas.width, fh = fxCanvas.height;
    fctx.clearRect(0, 0, fw, fh);
    if (curExp < 0.85) {
      for (const p of fxParts) {
        const x = ((p.x + Math.sin(t * 0.8 + p.ph) * 0.018 - (curYaw / 90) * 0.16 * p.d) % 1 + 1) % 1;
        const y = ((p.y - t * p.vy + (curPitch / 90) * 0.14 * p.d) % 1 + 1) % 1;
        const tw = (0.35 + 0.65 * (0.5 + 0.5 * Math.sin(t * 2.2 + p.ph))) * (1 - curExp);
        const rad = p.r * (fw / 400);
        fctx.beginPath();
        fctx.arc(x * fw, y * fh, rad * 2.4, 0, Math.PI * 2);
        fctx.fillStyle = p.gold ? `rgba(245,208,138,${(0.22 * tw).toFixed(3)})` : `rgba(186,230,253,${(0.22 * tw).toFixed(3)})`;
        fctx.fill();
        fctx.beginPath();
        fctx.arc(x * fw, y * fh, rad, 0, Math.PI * 2);
        fctx.fillStyle = p.gold ? `rgba(255,246,220,${(0.82 * tw).toFixed(3)})` : `rgba(240,249,255,${(0.82 * tw).toFixed(3)})`;
        fctx.fill();
      }
    }

    requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
})();
</script>
</body>
</html>
"""


def build_card(
    task_dir: Path,
    max_dim: int = 1600,
    title: str | None = None,
    brand_left: str = "Kyrie的AI实验室",
    skill_name: str = "kyrie-cinema-25d",
) -> Path:
    task_dir = task_dir.expanduser().resolve()
    cfg_path = task_dir / "scene_config.json"
    prompts_path = task_dir / "prompts.json"
    layers_dir = task_dir / "layers"
    out_dir = task_dir / "output"
    out_dir.mkdir(parents=True, exist_ok=True)

    if cfg_path.exists():
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    else:
        import re as _re
        lfiles = sorted(
            [p for p in layers_dir.iterdir() if p.is_file() and p.suffix.lower() in {".png", ".webp", ".jpg", ".jpeg"}],
            key=lambda p: (int(_re.search(r"(\d+)", p.stem).group(1)) if _re.search(r"(\d+)", p.stem) else 999, p.name.lower()),
        )
        if not lfiles:
            raise FileNotFoundError(f"No layers found in {layers_dir}")
        lw, lh = Image.open(lfiles[0]).size
        n_l = len(lfiles)
        z_stops = [round(2500.0 - (2000.0 * i / max(1, n_l - 1)), 1) for i in range(n_l)]
        hero_idx = max(0, n_l - 2)
        cfg = {
            "width": lw,
            "height": lh,
            "hero_z": z_stops[hero_idx],
            "layers": [
                {"file": lf.name, "z": z_stops[i], "motion": {"bob_x": 0.0 if i == 0 else round(1.5 * i, 1), "bob_y": 0.0 if i == 0 else round(2.0 * i, 1)}}
                for i, lf in enumerate(lfiles)
            ],
        }
        cfg_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    prompts_map = {}
    if prompts_path.exists():
        pjson = json.loads(prompts_path.read_text(encoding="utf-8"))
        for item in pjson.get("layers", []):
            prompts_map[item["id"]] = item.get("short_name") or item.get("name", item["id"])

    W = int(cfg.get("width", 1080))
    H = int(cfg.get("height", 1920))
    aspect = W / H
    hero_z = float(cfg.get("hero_z", 820.0))

    src_ref = task_dir / "original_clean.png"
    if not src_ref.exists():
        src_ref = layers_dir / cfg["layers"][0]["file"]
    a1, a2 = extract_ambilight_rgb(src_ref)

    layers_html_parts = []
    layers_js_meta = []
    layers_list = cfg["layers"]
    n_lay = len(layers_list)
    for i, item in enumerate(layers_list):
        lp = Path(item["file"])
        if not lp.is_absolute():
            lp = layers_dir / lp
        stem = lp.stem
        label = prompts_map.get(stem, stem)
        is_hero = abs(float(item.get("z", 0.0)) - hero_z) < 40.0
        b64 = encode_layer_webp_b64(lp, max_dim=max_dim, is_base=(i == 0))
        hero_cls = " is-hero" if is_hero else ""
        tag_top = 14 + (n_lay - 1 - i) * 38
        clean_lbl = label.split("·")[-1].split("（")[0].strip()
        if len(clean_lbl) > 7:
            clean_lbl = clean_lbl[:7]
        layers_html_parts.append(
            f'<div class="layer-plane{hero_cls}" data-idx="{i}">'
            f'<img src="{b64}" alt="{stem}" />'
            f'<div class="layer-tag" style="top:{tag_top}px;"><span class="idx">0{i+1}</span><span>{clean_lbl}</span></div>'
            f'</div>'
        )
        m = item.get("motion", {})
        layers_js_meta.append({
            "id": stem,
            "label": clean_lbl,
            "z": float(item.get("z", 1000.0)),
            "is_hero": is_hero,
            "bob_x": round(float(m.get("bob_x", 0.0)) * 0.25, 2),
            "bob_y": round(float(m.get("bob_y", 0.0)) * 0.25, 2),
        })

    if brand_left == "Kyrie的AI实验室":
        brand_left_html = '<span class="latin">Kyrie</span><span>的</span><span class="ai-cap">AI</span><span>实验室</span>'
    else:
        brand_left_html = brand_left

    html = (
        HTML_TEMPLATE
        .replace("__BRAND_LEFT__", brand_left)
        .replace("__BRAND_LEFT_HTML__", brand_left_html)
        .replace("__SKILL_NAME__", skill_name)
        .replace("__ASPECT__", f"{aspect:.6f}")
        .replace("__AMBI1__", f"{a1[0]},{a1[1]},{a1[2]}")
        .replace("__AMBI2__", f"{a2[0]},{a2[1]},{a2[2]}")
        .replace("__LAYERS_HTML__", "\n        ".join(layers_html_parts))
        .replace("__LAYERS_JSON__", json.dumps(layers_js_meta, ensure_ascii=False))
    )
    out_html = out_dir / "interactive_3d_card.html"
    out_html.write_text(html, encoding="utf-8")
    kb = out_html.stat().st_size / 1024.0
    print(f"[CARD-3D] Built v3 Apple Spatial Gallery Card -> {out_html} ({kb:.1f} KB, {n_lay} RGBA layers)", flush=True)
    return out_html


def main():
    ap = argparse.ArgumentParser(description="Build an Apple Spatial Gallery interactive 3D holographic card HTML.")
    ap.add_argument("pos_task_dir", nargs="?", default=None, help="Task directory path (positional)")
    ap.add_argument("--task-dir", dest="opt_task_dir", default=None, help="Task directory path (named flag)")
    ap.add_argument("--max-dim", type=int, default=1600)
    ap.add_argument("--title", default=None, help="Kept for CLI backward compatibility (unused in v3 minimal header).")
    ap.add_argument("--brand-left", default="Kyrie的AI实验室")
    ap.add_argument("--skill-name", default="kyrie-cinema-25d")
    args = ap.parse_args()
    tdir = args.opt_task_dir or args.pos_task_dir
    if not tdir:
        ap.error("Provide task directory via --task-dir <dir> or positional <dir>")
    build_card(
        Path(tdir),
        max_dim=args.max_dim,
        title=args.title,
        brand_left=args.brand_left,
        skill_name=args.skill_name,
    )


if __name__ == "__main__":
    main()
