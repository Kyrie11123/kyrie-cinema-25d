#!/usr/bin/env python3
"""
Kyrie Cinema 2.5D · Universal Apple Spatial 3D & Live Gallery Builder
---------------------------------------------------------------------
Works seamlessly for BOTH:
  - A SINGLE user image (`--task <task_name>` or 1 task in `--tasks-dir`): centered solo hero pedestal
  - Multiple showcase cards (`2..N` tasks): responsive museum grid

Features:
  1. Interactive 4K 3D Holographic Card link per artwork (Apple Liquid Glass orb + 3D explode + gyro)
  2. VisionOS / iOS 26 Liquid Glass `◉ LIVE` preview & download modal (Android/XHS MotionPhoto + Apple .livp / JPG+MOV)
  3. Live Desktop LAN HTTPS QR card with click-to-zoom lightbox + `/api/lan-info.json` live URL display
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import time
from pathlib import Path
from PIL import Image


INDEX_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
<meta name="theme-color" content="#05070b" />
<title>__BRAND_LEFT__ · Spatial 3D &amp; Live Gallery</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; -webkit-tap-highlight-color: transparent; }
  html, body {
    min-height: 100%;
    background: #05070b;
    color: #f5f0e6;
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "PingFang SC", "Noto Sans SC", sans-serif;
    -webkit-font-smoothing: antialiased;
  }
  .room {
    position: fixed; inset: 0; pointer-events: none; z-index: 0;
    background:
      radial-gradient(ellipse 72% 48% at 50% 18%, rgba(56, 98, 152, 0.16) 0%, transparent 65%),
      radial-gradient(ellipse 60% 45% at 50% 85%, rgba(168, 92, 48, 0.12) 0%, transparent 65%),
      #05070b;
  }
  .grain {
    position: fixed; inset: 0; pointer-events: none; z-index: 0; opacity: 0.03;
    background-image: radial-gradient(rgba(255,255,255,0.85) 0.55px, transparent 0.55px);
    background-size: 3px 3px;
  }
  .wrap {
    position: relative; z-index: 1;
    max-width: __GRID_MAX_W__px;
    margin: 0 auto;
    padding: max(28px, env(safe-area-inset-top)) 18px max(40px, env(safe-area-inset-bottom));
    display: flex; flex-direction: column; align-items: center;
    gap: 26px;
  }
  .mast {
    display: flex; align-items: center; justify-content: center; gap: 14px;
    line-height: 1;
  }
  .brand-left {
    display: inline-flex; align-items: baseline; gap: 0.18em;
    font-family: "Songti SC", "Noto Serif SC", "STSong", Georgia, serif;
    font-size: 14px; font-weight: 400; letter-spacing: 0.16em;
    color: rgba(242, 235, 222, 0.80);
  }
  .brand-left .latin {
    font-family: "Baskerville", "Georgia", serif;
    font-style: italic; font-size: 15px; letter-spacing: 0.04em;
    color: rgba(252, 246, 234, 0.90);
  }
  .brand-left .ai-cap {
    font-family: "Baskerville", "Georgia", serif;
    font-size: 13px; letter-spacing: 0.12em;
  }
  .brand-sep {
    width: 1px; height: 12px;
    background: linear-gradient(180deg, transparent, rgba(235, 198, 134, 0.56), transparent);
  }
  .skill-right {
    font-family: "SF Pro Display", -apple-system, "Segoe UI Light", "Noto Sans SC", sans-serif;
    font-size: 10px; font-weight: 300;
    letter-spacing: 0.22em; text-indent: 0.22em;
    text-transform: uppercase;
    color: rgba(218, 226, 238, 0.56);
  }
  .grid {
    width: 100%;
    display: grid;
    grid-template-columns: repeat(__GRID_COLS__, minmax(0, 1fr));
    gap: 18px;
    justify-content: center;
  }
  .grid.is-solo {
    max-width: 340px;
    grid-template-columns: 1fr;
  }
  @media (max-width: 820px) {
    .grid { grid-template-columns: repeat(__MOBILE_COLS__, minmax(0, 1fr)); gap: 13px; }
    .grid.is-solo { max-width: 84vw; grid-template-columns: 1fr; }
    .wrap { gap: 20px; padding-left: 14px; padding-right: 14px; }
  }
  .card-wrap {
    position: relative;
    aspect-ratio: var(--card-aspect, 9 / 16);
  }
  .card {
    position: relative;
    display: block; width: 100%; height: 100%;
    text-decoration: none; color: inherit;
    border-radius: 20px;
    overflow: hidden;
    background: #0a0e18;
    border: 1px solid rgba(255, 255, 255, 0.12);
    box-shadow: 0 22px 54px rgba(0, 0, 0, 0.65);
    transition: transform 0.38s cubic-bezier(.22,1,.36,1), border-color 0.3s ease, box-shadow 0.38s ease;
  }
  .card:hover {
    transform: translateY(-6px);
    border-color: rgba(235, 198, 134, 0.55);
    box-shadow: 0 28px 66px rgba(0, 0, 0, 0.80);
  }
  .card:active { transform: scale(0.975); }
  .card img {
    width: 100%; height: 100%; object-fit: cover; display: block;
    transition: transform 0.6s cubic-bezier(.22,1,.36,1);
  }
  .card:hover img { transform: scale(1.04); }
  .card::after {
    content: ""; position: absolute; inset: 0; pointer-events: none;
    background: linear-gradient(180deg, rgba(5,7,11,0.16) 0%, transparent 40%, rgba(5,7,11,0.86) 100%);
  }
  .live-pill {
    position: absolute; top: 11px; right: 11px; z-index: 4;
    display: inline-flex; align-items: center; gap: 5px;
    padding: 5px 10px 5px 8px;
    border-radius: 999px;
    border: 0.5px solid rgba(255, 255, 255, 0.28);
    background: rgba(12, 16, 26, 0.44);
    backdrop-filter: blur(20px) saturate(160%); -webkit-backdrop-filter: blur(20px) saturate(160%);
    box-shadow: inset 0 0.5px 0 rgba(255,255,255,0.28), 0 6px 18px rgba(0,0,0,0.38);
    color: rgba(255, 252, 245, 0.94);
    font-size: 10px; font-weight: 500; letter-spacing: 0.12em;
    cursor: pointer;
    transition: transform 0.24s cubic-bezier(.22,1,.36,1), background 0.24s ease, border-color 0.24s ease;
  }
  .live-pill:hover {
    background: rgba(255, 255, 255, 0.16);
    border-color: rgba(255, 255, 255, 0.52);
    transform: scale(1.05);
  }
  .live-pill:active { transform: scale(0.96); }
  .live-icon {
    width: 13px; height: 13px; display: block;
    stroke: rgba(255, 252, 244, 0.95); fill: none; stroke-width: 1.5;
  }
  .gacha-pill {
    position: absolute; top: 11px; left: 11px; z-index: 4;
    display: inline-flex; align-items: center; gap: 4px;
    padding: 5px 10px;
    border-radius: 999px; text-decoration: none;
    border: 0.5px solid rgba(246, 206, 108, 0.52);
    background: rgba(22, 16, 8, 0.62);
    backdrop-filter: blur(20px) saturate(160%); -webkit-backdrop-filter: blur(20px) saturate(160%);
    box-shadow: inset 0 0.5px 0 rgba(255,244,206,0.34), 0 6px 18px rgba(0,0,0,0.42);
    color: #ffe8a6;
    font-size: 10px; font-weight: 500; letter-spacing: 0.10em;
    transition: transform 0.24s cubic-bezier(.22,1,.36,1), background 0.24s ease, border-color 0.24s ease;
  }
  .gacha-pill:hover {
    background: rgba(232, 174, 52, 0.28);
    border-color: rgba(255, 226, 136, 0.85);
    transform: scale(1.05);
  }
  .gacha-pill:active { transform: scale(0.96); }
  .card-meta {
    position: absolute; left: 14px; right: 14px; bottom: 14px; z-index: 2;
    display: flex; flex-direction: column; gap: 3px;
  }
  .card-num {
    font-family: "SF Mono", ui-monospace, Consolas, monospace;
    font-size: 9.5px; letter-spacing: 0.16em;
    color: rgba(235, 198, 134, 0.82);
  }
  .card-title {
    font-family: "Songti SC", "Noto Serif SC", Georgia, serif;
    font-size: 16px; font-weight: 500; letter-spacing: 0.12em;
    color: rgba(252, 248, 240, 0.96);
  }
  .card-sub {
    font-size: 10.5px; letter-spacing: 0.08em;
    color: rgba(226, 232, 240, 0.58);
  }
  .foot-hint {
    font-size: 11px; letter-spacing: 0.08em;
    color: rgba(218, 226, 238, 0.44);
    text-align: center;
  }

  /* Desktop LAN HTTPS QR Card (Clickable to Zoom!) */
  .qr-card { display: none; }
  @media (min-width: 821px) {
    .qr-card {
      display: inline-flex; align-items: center; gap: 14px;
      padding: 10px 18px 10px 10px;
      border-radius: 18px;
      background: rgba(18, 22, 32, 0.62);
      border: 0.5px solid rgba(255, 255, 255, 0.16);
      backdrop-filter: blur(24px); -webkit-backdrop-filter: blur(24px);
      cursor: pointer;
      transition: transform 0.25s cubic-bezier(.22,1,.36,1), border-color 0.25s ease;
    }
    .qr-card:hover {
      transform: translateY(-2px);
      border-color: rgba(235, 198, 134, 0.48);
    }
    .qr-card img {
      width: 72px; height: 72px; border-radius: 10px; display: block;
      background: #ffffff; padding: 3px;
    }
    .qr-text { display: flex; flex-direction: column; gap: 4px; text-align: left; }
    .qr-title { font-size: 12px; font-weight: 500; letter-spacing: 0.08em; color: rgba(245, 240, 230, 0.92); }
    .qr-desc { font-size: 10.5px; letter-spacing: 0.04em; color: rgba(218, 226, 238, 0.54); }
    .qr-url {
      font-family: "SF Mono", ui-monospace, Consolas, monospace;
      font-size: 10.5px; letter-spacing: 0.04em;
      color: rgba(235, 198, 134, 0.86);
    }
  }

  /* Shared Apple Liquid Glass Modal Backdrop */
  .modal-bg {
    position: fixed; inset: 0; z-index: 50;
    background: rgba(4, 6, 12, 0.72);
    backdrop-filter: blur(34px) saturate(150%);
    -webkit-backdrop-filter: blur(34px) saturate(150%);
    display: flex; align-items: center; justify-content: center;
    padding: max(18px, env(safe-area-inset-top)) 18px max(22px, env(safe-area-inset-bottom));
    opacity: 0; pointer-events: none;
    transition: opacity 0.30s cubic-bezier(.22,1,.36,1);
  }
  .modal-bg.open { opacity: 1; pointer-events: auto; }

  /* Zoomed QR Code Lightbox */
  .qr-modal-box {
    width: min(88vw, 340px);
    padding: 24px 22px 20px;
    border-radius: 28px;
    background: rgba(22, 26, 38, 0.74);
    border: 0.5px solid rgba(255, 255, 255, 0.22);
    box-shadow: 0 34px 90px rgba(0, 0, 0, 0.80), inset 0 0.5px 0 rgba(255,255,255,0.28);
    display: flex; flex-direction: column; align-items: center; gap: 14px;
    text-align: center;
    transform: translateY(12px) scale(0.96);
    transition: transform 0.36s cubic-bezier(.22,1,.36,1);
  }
  .modal-bg.open .qr-modal-box { transform: translateY(0) scale(1); }
  .qr-modal-box img {
    width: 240px; height: 240px; border-radius: 16px;
    background: #ffffff; padding: 8px;
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.45);
  }
  .qr-modal-title { font-size: 14px; font-weight: 500; letter-spacing: 0.08em; color: #f8fafc; }
  .qr-modal-url {
    font-family: "SF Mono", ui-monospace, Consolas, monospace;
    font-size: 12px; color: #f5d08a;
    padding: 4px 12px; border-radius: 999px;
    background: rgba(255, 255, 255, 0.07);
    border: 0.5px solid rgba(255, 255, 255, 0.14);
  }
  .qr-modal-tip { font-size: 11px; line-height: 1.55; color: rgba(218, 226, 238, 0.62); }

  /* Apple VisionOS / iOS 26 Liquid Glass Live Photo Theater Modal */
  .live-stage {
    width: min(88vw, 344px);
    display: flex; flex-direction: column; align-items: center;
    gap: 16px;
    transform: translateY(14px) scale(0.96);
    transition: transform 0.42s cubic-bezier(.22,1,.36,1);
  }
  .modal-bg.open .live-stage { transform: translateY(0) scale(1); }

  .live-frame {
    position: relative;
    width: 100%;
    max-height: 60vh;
    aspect-ratio: var(--modal-aspect, 9 / 16);
    border-radius: 28px;
    overflow: hidden;
    background: #070a12;
    box-shadow:
      0 34px 90px rgba(0, 0, 0, 0.85),
      0 0 0 0.5px rgba(255, 255, 255, 0.24),
      inset 0 1px 0 rgba(255, 255, 255, 0.34);
  }
  .live-frame video { width: 100%; height: 100%; object-fit: cover; display: block; }
  .frame-badge {
    position: absolute; top: 14px; left: 14px; z-index: 3;
    display: inline-flex; align-items: center; gap: 6px;
    padding: 6px 12px 6px 9px; border-radius: 999px;
    background: rgba(14, 18, 28, 0.42);
    border: 0.5px solid rgba(255, 255, 255, 0.26);
    backdrop-filter: blur(22px) saturate(170%); -webkit-backdrop-filter: blur(22px) saturate(170%);
    box-shadow: inset 0 0.5px 0 rgba(255,255,255,0.3);
    font-size: 11px; font-weight: 500; letter-spacing: 0.08em;
    color: rgba(255, 252, 245, 0.95);
  }
  .frame-badge .dot-sep { opacity: 0.45; }
  .frame-badge .loop-txt { color: rgba(252, 211, 77, 0.95); font-weight: 600; }
  .frame-close {
    position: absolute; top: 13px; right: 13px; z-index: 3;
    width: 32px; height: 32px; border-radius: 999px;
    border: 0.5px solid rgba(255, 255, 255, 0.24);
    background: rgba(14, 18, 28, 0.42);
    backdrop-filter: blur(22px); -webkit-backdrop-filter: blur(22px);
    box-shadow: inset 0 0.5px 0 rgba(255,255,255,0.28);
    color: rgba(255, 255, 255, 0.88);
    display: grid; place-items: center; cursor: pointer;
    transition: transform 0.2s ease, background 0.2s ease;
  }
  .frame-close:hover { background: rgba(255,255,255,0.20); transform: scale(1.06); }
  .frame-close:active { transform: scale(0.92); }
  .frame-caption {
    position: absolute; left: 0; right: 0; bottom: 0; z-index: 2;
    padding: 28px 18px 14px;
    background: linear-gradient(180deg, transparent 0%, rgba(5,7,12,0.72) 100%);
    display: flex; align-items: baseline; justify-content: space-between;
    pointer-events: none;
  }
  .frame-name {
    font-family: "Songti SC", "Noto Serif SC", Georgia, serif;
    font-size: 16px; letter-spacing: 0.14em; color: rgba(255,252,245,0.96);
  }
  .frame-spec {
    font-family: "SF Mono", ui-monospace, Consolas, monospace;
    font-size: 10px; letter-spacing: 0.10em; color: rgba(226,232,240,0.68);
  }
  .glass-dock {
    width: 100%; padding: 12px; border-radius: 26px;
    background: rgba(24, 28, 40, 0.56);
    border: 0.5px solid rgba(255, 255, 255, 0.18);
    backdrop-filter: blur(32px) saturate(180%); -webkit-backdrop-filter: blur(32px) saturate(180%);
    box-shadow: 0 24px 60px rgba(0, 0, 0, 0.55), inset 0 0.5px 0 rgba(255, 255, 255, 0.26);
    display: flex; flex-direction: column; gap: 10px;
  }
  .seg-wrap {
    position: relative; display: grid; grid-template-columns: 1fr 1fr; padding: 3px;
    border-radius: 999px; background: rgba(0, 0, 0, 0.34);
    border: 0.5px solid rgba(255, 255, 255, 0.08);
  }
  .seg-thumb {
    position: absolute; top: 3px; bottom: 3px; left: 3px; width: calc(50% - 3px);
    border-radius: 999px; background: rgba(255, 255, 255, 0.15);
    box-shadow: inset 0 0.5px 0 rgba(255,255,255,0.34), 0 4px 12px rgba(0,0,0,0.28);
    transition: transform 0.34s cubic-bezier(.22,1,.36,1);
  }
  .seg-wrap[data-mode="ios"] .seg-thumb { transform: translateX(100%); }
  .seg-btn {
    position: relative; z-index: 1; border: none; background: transparent;
    padding: 8px 0; font-size: 12px; font-weight: 500; letter-spacing: 0.06em;
    color: rgba(226, 232, 240, 0.58); cursor: pointer; transition: color 0.25s ease;
  }
  .seg-btn.active { color: #ffffff; }
  .primary-cta {
    display: flex; align-items: center; justify-content: center; gap: 8px;
    width: 100%; height: 46px; border-radius: 999px; text-decoration: none;
    background: linear-gradient(180deg, rgba(255,255,255,0.96) 0%, rgba(236,240,246,0.92) 100%);
    color: #0b0f19; font-size: 13.5px; font-weight: 600; letter-spacing: 0.06em;
    box-shadow: 0 10px 26px rgba(0,0,0,0.35), inset 0 1px 0 #ffffff;
    transition: transform 0.22s cubic-bezier(.22,1,.36,1), filter 0.2s ease;
  }
  .primary-cta:hover { filter: brightness(1.04); transform: translateY(-1px); }
  .primary-cta:active { transform: scale(0.975); }
  .primary-cta svg { width: 15px; height: 15px; stroke: #0b0f19; fill: none; stroke-width: 2.1; }
  .dock-foot {
    display: flex; align-items: center; justify-content: space-between;
    padding: 2px 6px 0; font-size: 10.5px; letter-spacing: 0.04em;
    color: rgba(218, 226, 238, 0.52);
  }
  .more-toggle {
    border: none; background: none; padding: 2px 0;
    color: rgba(235, 198, 134, 0.82); font-size: 10.5px; letter-spacing: 0.04em; cursor: pointer;
  }
  .more-toggle:hover { text-decoration: underline; }
  .pro-drawer {
    display: none; padding-top: 8px; border-top: 0.5px solid rgba(255, 255, 255, 0.10);
    justify-content: space-between; gap: 6px;
  }
  .pro-drawer.show { display: flex; }
  .pro-chip {
    flex: 1; text-align: center; padding: 7px 6px; border-radius: 999px; text-decoration: none;
    font-size: 10.5px; letter-spacing: 0.04em; color: rgba(232, 238, 246, 0.82);
    background: rgba(255, 255, 255, 0.06); border: 0.5px solid rgba(255, 255, 255, 0.11);
    transition: background 0.2s, color 0.2s;
  }
  .pro-chip:hover { background: rgba(255, 255, 255, 0.14); color: #ffffff; }
</style>
</head>
<body>
<div class="room"></div>
<div class="grain"></div>
<main class="wrap">
  <header class="mast">
    <span class="brand-left">__BRAND_LEFT_HTML__</span>
    <span class="brand-sep"></span>
    <span class="skill-right">__SKILL_UPPER__</span>
  </header>
  <section class="grid __GRID_CLASS__">
    __CARDS_HTML__
  </section>
  <p class="foot-hint">轻点藏品进入 4K 重力感应全息卡 · 点右上角 LIVE 保存 60FPS 无限循环实况图</p>
  <div class="qr-card" id="qrCard" onclick="openQrModal()" title="点击放大二维码，手机同网扫码即玩">
    <img id="qrThumb" src="mobile_qr.png?v=__CACHE_BUST__" alt="手机扫码开启真机体感" onerror="document.getElementById('qrCard').style.display='none'" />
    <div class="qr-text">
      <span class="qr-title">手机扫码 · 全息重力感应 + Live 实况图</span>
      <span class="qr-desc">同一 Wi-Fi / 热点扫码直开 · 点击放大二维码</span>
      <span class="qr-url" id="qrUrlText">自动同步局域网 HTTPS 入口…</span>
    </div>
  </div>
</main>

<!-- Zoomed QR Lightbox -->
<div class="modal-bg" id="qrModal" onclick="if(event.target===this) closeQrModal()">
  <div class="qr-modal-box">
    <div class="qr-modal-title">手机扫码 · 开启真机重力感应</div>
    <img id="qrBig" src="mobile_qr.png?v=__CACHE_BUST__" alt="手机扫码" />
    <div class="qr-modal-url" id="qrModalUrl">HTTPS 局域网直连</div>
    <div class="qr-modal-tip">手机与电脑连同一 Wi-Fi 或热点后扫码。<br/>首次进入自签 HTTPS 页点「高级 → 继续访问 / 信任」即可解锁苹果/安卓真机陀螺仪。</div>
  </div>
</div>

<!-- Apple VisionOS / iOS 26 Liquid Glass Live Photo Theater -->
<div class="modal-bg" id="liveModal" onclick="if(event.target===this) closeLive()">
  <div class="live-stage">
    <div class="live-frame" id="liveFrame">
      <div class="frame-badge">
        <svg class="live-icon" viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/><circle cx="12" cy="12" r="7" stroke-dasharray="2.4 2.4"/><circle cx="12" cy="12" r="10.5" stroke-dasharray="1.8 3"/></svg>
        <span>LIVE</span><span class="dot-sep">·</span><span class="loop-txt">循环</span>
      </div>
      <button class="frame-close" onclick="closeLive()" aria-label="关闭">
        <svg width="13" height="13" viewBox="0 0 14 14" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><line x1="2.5" y1="2.5" x2="11.5" y2="11.5"/><line x1="11.5" y1="2.5" x2="2.5" y2="11.5"/></svg>
      </button>
      <video id="liveVideo" autoplay loop muted playsinline></video>
      <div class="frame-caption">
        <span class="frame-name" id="liveName"></span>
        <span class="frame-spec">60 FPS · LOOP</span>
      </div>
    </div>

    <div class="glass-dock">
      <div class="seg-wrap" id="segWrap" data-mode="android">
        <div class="seg-thumb"></div>
        <button type="button" class="seg-btn active" id="btnAndroid" onclick="setPlatform('android')">安卓 · 小红书</button>
        <button type="button" class="seg-btn" id="btnIos" onclick="setPlatform('ios')">iPhone · Mac</button>
      </div>

      <a class="primary-cta" id="primaryDl" download>
        <svg viewBox="0 0 24 24" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12m0 0l-4.5-4.5M12 15l4.5-4.5M4 19h16"/></svg>
        <span id="primaryTxt">保存动态实况图</span>
      </a>

      <div class="dock-foot">
        <span id="footDesc">单文件实况 JPG · 安卓相册与小红书直认</span>
        <button type="button" class="more-toggle" id="moreBtn" onclick="togglePro()">原件 ▾</button>
      </div>

      <div class="pro-drawer" id="proDrawer">
        <a class="pro-chip" id="dlMp4" download>60FPS 循环片</a>
        <a class="pro-chip" id="dlJpg" download>AirDrop 静帧</a>
        <a class="pro-chip" id="dlMov" download>AirDrop 实况轨</a>
      </div>
    </div>
  </div>
</div>

<script>
const LIVE_MAP = __LIVE_MAP__;
let currentItem = null;
let currentMode = /iPhone|iPad|iPod|Macintosh/i.test(navigator.userAgent) ? 'ios' : 'android';

// Hydrate live LAN HTTPS URL from serve_lan_https.py when served locally
fetch('/api/lan-info.json', { cache: 'no-store' })
  .then(r => r.ok ? r.json() : null)
  .then(info => {
    if (!info || !info.https_url) return;
    document.getElementById('qrUrlText').textContent = info.https_url;
    document.getElementById('qrModalUrl').textContent = info.https_url;
    const bust = '?t=' + Date.now();
    document.getElementById('qrThumb').src = (info.qr_file || 'mobile_qr.png') + bust;
    document.getElementById('qrBig').src = (info.qr_file || 'mobile_qr.png') + bust;
  })
  .catch(() => {});

function openQrModal() { document.getElementById('qrModal').classList.add('open'); }
function closeQrModal() { document.getElementById('qrModal').classList.remove('open'); }

function updateDownloadUI() {
  if (!currentItem) return;
  const seg = document.getElementById('segWrap');
  seg.dataset.mode = currentMode;
  document.getElementById('btnAndroid').classList.toggle('active', currentMode === 'android');
  document.getElementById('btnIos').classList.toggle('active', currentMode === 'ios');

  const cta = document.getElementById('primaryDl');
  const txt = document.getElementById('primaryTxt');
  const desc = document.getElementById('footDesc');
  if (currentMode === 'android') {
    cta.href = 'live/' + currentItem.stem + '_motion_live.jpg';
    txt.textContent = '保存动态实况图';
    desc.textContent = '单文件实况 JPG · 安卓相册与小红书直认';
  } else {
    cta.href = 'live/' + currentItem.stem + '_live.livp';
    txt.textContent = '保存苹果实况包 (.livp)';
    desc.textContent = '网盘保存入相册 · 或点右侧下载 AirDrop 原件';
  }
}

function setPlatform(mode) { currentMode = mode; updateDownloadUI(); }

function togglePro() {
  const d = document.getElementById('proDrawer');
  const open = d.classList.toggle('show');
  document.getElementById('moreBtn').textContent = open ? '收起 ▴' : '原件 ▾';
}

function openLive(key) {
  currentItem = LIVE_MAP[key];
  if (!currentItem) return;
  document.getElementById('liveName').textContent = currentItem.title;
  if (currentItem.aspect) {
    document.getElementById('liveFrame').style.setProperty('--modal-aspect', currentItem.aspect);
  }
  const vid = document.getElementById('liveVideo');
  vid.src = 'live/' + currentItem.stem + '_loop_60fps.mp4';
  vid.play().catch(()=>{});
  document.getElementById('dlMp4').href = 'live/' + currentItem.stem + '_loop_60fps.mp4';
  document.getElementById('dlJpg').href = 'live/' + currentItem.stem + '_live.jpg';
  document.getElementById('dlMov').href = 'live/' + currentItem.stem + '_live.mov';
  document.getElementById('proDrawer').classList.remove('show');
  document.getElementById('moreBtn').textContent = '原件 ▾';
  updateDownloadUI();
  document.getElementById('liveModal').classList.add('open');
}

function closeLive() {
  document.getElementById('liveModal').classList.remove('open');
  setTimeout(() => {
    const vid = document.getElementById('liveVideo');
    vid.pause(); vid.removeAttribute('src');
  }, 260);
}
</script>
</body>
</html>
"""


def _safe_slug(name: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_\-]+", "_", name).strip("_") or "card"


def _has_card_output(p: Path) -> bool:
    return (p / "output" / "interactive_3d_card.html").exists() or (p / "output" / "legend_gacha_card.html").exists()


def _discover_tasks(tasks_dir: Path, only_tasks: list[str] | None = None, prefer_4k: bool = True) -> list[Path]:
    if only_tasks:
        found = []
        for t in only_tasks:
            p = Path(t)
            if not p.is_absolute():
                p = tasks_dir / t
            p = p.expanduser().resolve()
            if _has_card_output(p):
                found.append(p)
        return found

    if not tasks_dir.exists():
        return []
    candidates = sorted(
        [d for d in tasks_dir.iterdir() if d.is_dir() and _has_card_output(d)],
        key=lambda p: p.name.lower(),
    )
    if prefer_4k:
        names = {c.name for c in candidates}
        filtered = []
        for c in candidates:
            if c.name.endswith("_1k") and (c.name[:-3] + "_4k") in names:
                continue
            filtered.append(c)
        candidates = filtered
    return candidates


def _sync_live_bundle(task_dir: Path, gal_live_dir: Path, preferred_stem: str | None) -> str | None:
    """Locate or copy a task's 60fps Live Photo bundle into `<out_dir>/live/` and return its stem."""
    gal_live_dir.mkdir(parents=True, exist_ok=True)
    # 1. Check if preferred_stem already exists in gallery/live
    if preferred_stem and (gal_live_dir / f"{preferred_stem}_loop_60fps.mp4").exists():
        return preferred_stem

    # 2. Check inside `<task_dir>/output/live_photo/`
    src_live = task_dir / "output" / "live_photo"
    if src_live.exists():
        mp4s = sorted(src_live.glob("*_loop_60fps.mp4"))
        if mp4s:
            src_stem = mp4s[0].name[: -len("_loop_60fps.mp4")]
            dst_stem = preferred_stem or _safe_slug(src_stem)
            for suffix in ("_loop_60fps.mp4", "_motion_live.jpg", "_live.jpg", "_live.mov", "_live.livp"):
                sp = src_live / f"{src_stem}{suffix}"
                if sp.exists():
                    dp = gal_live_dir / f"{dst_stem}{suffix}"
                    if not dp.exists() or sp.stat().st_mtime > dp.stat().st_mtime:
                        shutil.copy2(sp, dp)
            if (gal_live_dir / f"{dst_stem}_loop_60fps.mp4").exists():
                return dst_stem

    # 3. Check `<task_dir.name>_loop_60fps.mp4` already inside gallery/live
    fallback_stem = _safe_slug(task_dir.name)
    if (gal_live_dir / f"{fallback_stem}_loop_60fps.mp4").exists():
        return fallback_stem
    return None


def build_gallery(
    tasks_dir: Path,
    out_dir: Path,
    only_tasks: list[str] | None = None,
    brand_left: str = "Kyrie的AI实验室",
    skill_name: str = "kyrie-cinema-25d",
) -> Path:
    tasks_dir = tasks_dir.expanduser().resolve()
    out_dir = out_dir.expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    gal_live = out_dir / "live"

    task_dirs = _discover_tasks(tasks_dir, only_tasks=only_tasks, prefer_4k=True)
    if not task_dirs:
        raise FileNotFoundError(f"No built tasks (with interactive_3d_card.html or legend_gacha_card.html) found in {tasks_dir}")

    parts = []
    live_map = {}
    for idx, tdir in enumerate(task_dirs, 1):
        meta_p = tdir / "task_meta.json"
        meta = json.loads(meta_p.read_text(encoding="utf-8")) if meta_p.exists() else {}
        cfg_p = tdir / "scene_config.json"
        cfg = json.loads(cfg_p.read_text(encoding="utf-8")) if cfg_p.exists() else {}

        num = f"{idx:02d}"
        slug = _safe_slug(tdir.name)
        html_name = f"card_{num}_{slug}.html"
        gacha_name = f"gacha_{num}_{slug}.html"
        thumb_name = f"thumb_{num}_{slug}.webp"

        src_html = tdir / "output" / "interactive_3d_card.html"
        src_gacha = tdir / "output" / "legend_gacha_card.html"
        gacha_pill = ""
        if src_gacha.exists():
            shutil.copy2(src_gacha, out_dir / gacha_name)
            src_qr = tdir / "output" / "legend_gacha_card_qr.png"
            if src_qr.exists():
                shutil.copy2(src_qr, out_dir / src_qr.name)
        if src_html.exists():
            shutil.copy2(src_html, out_dir / html_name)
            primary_href = html_name
            if src_gacha.exists():
                gacha_pill = f'<a class="gacha-pill" href="{gacha_name}" title="进入 3D 典藏抽卡模式">✦ 抽卡</a>'
        else:
            primary_href = gacha_name
            gacha_pill = f'<span class="gacha-pill">✦ 传世抽卡</span>'

        src_img = tdir / "original_clean.png"
        if not src_img.exists():
            src_img = tdir / "layers" / "L1.png"
        im = Image.open(src_img).convert("RGB")
        orig_w, orig_h = im.size
        im.thumbnail((720, 1280), Image.Resampling.LANCZOS)
        im.save(out_dir / thumb_name, format="WEBP", quality=88)

        n_layers = len(cfg.get("layers", [])) or len(list((tdir / "layers").glob("L*.png")))
        tier_lbl = "4K" if max(orig_w, orig_h) >= 2400 or "_4k" in tdir.name.lower() else ("2K" if max(orig_w, orig_h) >= 1600 else "HD")
        title = meta.get("display_title") or tdir.name
        sub = meta.get("display_sub") or f"原生透明拆层 · {n_layers} 层景深"
        aspect_css = f"{orig_w} / {orig_h}"

        live_stem = _sync_live_bundle(tdir, gal_live, meta.get("live_stem"))
        live_btn = ""
        if live_stem:
            live_map[live_stem] = {"title": title, "stem": live_stem, "aspect": aspect_css}
            live_btn = (
                f'<button type="button" class="live-pill" onclick="openLive(\'{live_stem}\')" title="预览并保存 60FPS 无限循环实况图">'
                f'<svg class="live-icon" viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/><circle cx="12" cy="12" r="7" stroke-dasharray="2.4 2.4"/><circle cx="12" cy="12" r="10.5" stroke-dasharray="1.8 3"/></svg>'
                f'<span>LIVE</span></button>'
            )

        parts.append(
            f'<div class="card-wrap" style="--card-aspect:{aspect_css};">{gacha_pill}{live_btn}'
            f'<a class="card" href="{primary_href}">'
            f'<img src="{thumb_name}" alt="{title}" loading="eager" />'
            f'<div class="card-meta">'
            f'<span class="card-num">{num} · {tier_lbl} · {n_layers} LAYERS</span>'
            f'<span class="card-title">{title}</span>'
            f'<span class="card-sub">{sub}</span>'
            f'</div></a></div>'
        )

    n_cards = len(parts)
    grid_cols = min(4, n_cards)
    mobile_cols = 1 if n_cards == 1 else 2
    grid_max_w = {1: 520, 2: 720, 3: 940}.get(n_cards, 1120)
    grid_cls = "is-solo" if n_cards == 1 else ""

    if brand_left == "Kyrie的AI实验室":
        brand_left_html = '<span class="latin">Kyrie</span><span>的</span><span class="ai-cap">AI</span><span>实验室</span>'
    else:
        brand_left_html = brand_left

    html = (
        INDEX_TEMPLATE
        .replace("__BRAND_LEFT__", brand_left)
        .replace("__BRAND_LEFT_HTML__", brand_left_html)
        .replace("__SKILL_UPPER__", skill_name.upper())
        .replace("__GRID_COLS__", str(grid_cols))
        .replace("__MOBILE_COLS__", str(mobile_cols))
        .replace("__GRID_MAX_W__", str(grid_max_w))
        .replace("__GRID_CLASS__", grid_cls)
        .replace("__CACHE_BUST__", str(int(time.time())))
        .replace("__CARDS_HTML__", "\n    ".join(parts))
        .replace("__LIVE_MAP__", json.dumps(live_map, ensure_ascii=False))
    )
    out_index = out_dir / "index.html"
    out_index.write_text(html, encoding="utf-8")
    print(f"[GALLERY] Built Spatial & Live Gallery -> {out_index} ({n_cards} card(s), {len(live_map)} Live Photo(s))", flush=True)
    return out_index


def main():
    ap = argparse.ArgumentParser(description="Build Apple Spatial 3D & Live Photo Gallery Hub (works for 1 or N tasks)")
    ap.add_argument("--tasks-dir", default="./cinema25d/tasks", help="Folder containing task directories")
    ap.add_argument("--out-dir", default="./cinema25d/gallery", help="Output gallery directory")
    ap.add_argument("--task", nargs="*", default=None, help="Optional specific task name(s) or path(s) to include")
    ap.add_argument("--brand-left", default="Kyrie的AI实验室")
    ap.add_argument("--skill-name", default="kyrie-cinema-25d")
    args = ap.parse_args()
    build_gallery(
        tasks_dir=Path(args.tasks_dir),
        out_dir=Path(args.out_dir),
        only_tasks=args.task,
        brand_left=args.brand_left,
        skill_name=args.skill_name,
    )


if __name__ == "__main__":
    main()
