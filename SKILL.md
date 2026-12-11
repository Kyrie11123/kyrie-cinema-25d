---
name: kyrie-cinema-25d
description: >-
  Turn ONE flat static image (or a text prompt) into BOTH an interactive 4K 3D
  holographic HTML card (Apple Liquid Glass collapsible orb + 3D layer explode +
  desktop hover + real iOS/Android gyroscope over LAN HTTPS QR) AND a
  mathematically seamless 4.0s @ 60fps infinite-loop Live Photo (Android/XHS
  single-file MotionPhoto JPG + Apple Live Photo .livp / JPG+MOV with
  ContentIdentifier & mebx still-image-time track) using Nano Banana 3 native
  transparent RGBA decomposition. Supports 1K built-in (zero API key) and native
  2K / 4K via Gemini API.
---

# Kyrie Cinema 2.5D · 一图直出 2.5D 全息动态卡片 & 无限循环 Live 实况图 Skill

发给 Agent **任意一张静态图**（或一句话先生成 2.5D 景深原图），自动拆解为 **3–6 层原生真透明 RGBA 图层**（零图生视频重绘、人物五官与原画笔触 100% 不崩），**一次拆层同步双形态出片 + 自动生成同网 HTTPS 二维码手机扫码直玩**：

1. **交互式 4K 全息 3D 卡片（单文件 HTML + Apple 空间画廊）**：
   - Apple 暗房空间画廊 + 动态画面 Ambilight 氛围光 + 底部 **Apple Liquid Glass 可收起悬浮控制球**
   - 一键 **3D 拆层**（拖拽 360° 审视 5 层玻璃切片）、三档景深切换（`1× / 2× / 3×`）
   - 电脑端鼠标悬停体感；手机端同 Wi-Fi / 热点**扫码直开局域网 HTTPS 入口**，解锁 iOS Safari / 微信 / 安卓真机硬件陀螺仪重力感应
2. **首尾无缝无限循环 60fps Live 实况图（`4.0s @ 60fps` 电影呼吸微弧）**：
   - 采用优雅克制的电影呼吸微弧周期轨（无眩晕甩动，第 0 帧 == 末尾 4.0s 帧，数学接缝误差 `0.0000`）
   - 跨平台纯 Python（Windows / macOS / Linux 零 macOS 依赖）一次输出全平台原件：
     - **安卓 / 小红书单文件实况图**（`*_motion_live.jpg`，中性纯净 EXIF + 双写 Google V1 MicroVideo & V2 Container:Directory XMP）
     - **苹果原生实况包与原件**（`*_live.livp` 标准封装包 + `*_live.jpg` Apple MakerNote `0x0011` UUID + `*_live.mov` `com.apple.quicktime.content.identifier` & `mebx still-image-time` 轨道）
     - **60fps 无限循环视频**（`*_loop_60fps.mp4`）
   - 内置 **Apple VisionOS / iOS 26 Liquid Glass 实况预览与保存弹窗**（点击卡片右上角 `◉ LIVE` 预览并一键分平台保存）

---

## 前置依赖

```bash
pip install -r "<SKILL_DIR>/requirements.txt"
```
- Python `3.10+`（依赖：`pillow`、`numpy`、`opencv-python`、`cryptography`；二维码采用内置纯 Python ISO/IEC 18004 编码器，零额外二维码库依赖）
- 系统 `PATH` 中包含 `ffmpeg` / `ffprobe`（用于 60fps Live 实况封装与自检）

---

## 三档双引擎规格

| 档位 | 生图 / 拆层引擎 | API Key | 成片规格 | 适用场景 |
| :--- | :--- | :--- | :--- | :--- |
| **`1k`（默认）** | **Antigravity（反重力）内置 Nano Banana 3 生图**（≤3 路分批并发） | **免 API Key** | 交互式全息 3D 卡片 + 60fps Live 实况图 + 局域网扫码画廊 | 零门槛开箱即用、日常发图直出 |
| **`2k`** | Gemini API（`gemini-nano-banana-3`） | `GEMINI_API_KEY` 环境变量 | 原生 2K 透明拆层全息卡 + 60fps Live 实况图 | 抖音 / 小红书高清发布 |
| **`4k`** | Gemini API（`gemini-nano-banana-3`） | `GEMINI_API_KEY` 环境变量 | 原生 4K 发丝级全息卡 + 60fps Live 实况图 | 收藏级母版、商业与作品集展示 |

---

## 标准端到端工作流（一张静态图 → 全部成品）

### Step 1 — 初始化独立任务目录
若用户发来现成图片，直接初始化（自动检测并裁掉纯色画框边，识别最接近的画幅比例）：
```bash
python "<SKILL_DIR>/scripts/init_task.py" --image "<用户图片路径>" --base-dir "./cinema25d/tasks"
```
若用户只给了一句话创意而没有原图，先读取 [references/composition-and-depth.md](references/composition-and-depth.md) 生成一张强纵深、人物/主体占前景 55%–65% 的原图，再执行 `init_task.py`。

可选：在生成的 `<task_dir>/task_meta.json` 中补充展示标题与副标（空间画廊会自动读取）：
```json
{
  "display_title": "作品名（2–6字）",
  "display_sub": "简短氛围副标"
}
```

### Step 2 — 动态景深规划（写入 `prompts.json` 与 `scene_config.json`）
读取 [references/composition-and-depth.md](references/composition-and-depth.md)，先观察 `<task_dir>/original_clean.png` 的真实前后景层次，规划 **`3–6` 层**（推荐 5 层）并遵循四条铁律：
1. **`L1` 纯远景不透明底图**：完全擦除前景主体并自然补全被遮挡的背景；
2. **`L2..LN` 强制原生真透明 RGBA**：严禁绿幕或纯色背景兜底，Prompt 必须明确要求 `100% pure transparent RGBA alpha background (alpha = 0)`；
3. **Pixel-Lock 与连贯主体防断裂**：锁死原图机位、构图与像素坐标；整把武器、连贯手臂/飘带禁止被拆碎到两个深度层；
4. **遮挡区域主动补全（Inpainting）**：被前景挡住的中景主体必须补全被遮区域，防止 3D 大角度视差露洞。

在 `<task_dir>/prompts.json` 中写入（`extract_layers_api.py` 与 `build_interactive_card.py` 直接读取）：
```json
{
  "task": "<task_name>",
  "source_image": "original_clean.png",
  "aspect_ratio": "9:16",
  "layers": [
    { "id": "L1", "short_name": "远景天穹", "z": 2450, "prompt": "Edit the reference image to extract LAYER 1 (OPAQUE FAR BACKGROUND ONLY)... COMPLETELY REMOVE foreground subjects and seamlessly inpaint background..." },
    { "id": "L2", "short_name": "氛围云雾", "z": 1720, "prompt": "Edit the reference image to extract LAYER 2 ... as a true-transparent RGBA PNG ... everything else must be 100% pure transparent (alpha = 0)." },
    { "id": "L3", "short_name": "中景伴体", "z": 1150, "prompt": "..." },
    { "id": "L4", "short_name": "前景主角", "z": 780,  "prompt": "..." },
    { "id": "L5", "short_name": "破框前景", "z": 460,  "prompt": "..." }
  ]
}
```
在 `<task_dir>/scene_config.json` 中写入深度与呼吸微动参数（若省略，`build_interactive_card.py` 也会按图层数自动生成默认配置）：
```json
{
  "width": 1080,
  "height": 1920,
  "hero_z": 780.0,
  "layers": [
    { "file": "L1.png", "z": 2450.0, "motion": { "bob_x": 0.0, "bob_y": 0.0 } },
    { "file": "L2.png", "z": 1720.0, "motion": { "bob_x": 3.5, "bob_y": 4.0 } },
    { "file": "L3.png", "z": 1150.0, "motion": { "bob_x": 2.0, "bob_y": 3.0 } },
    { "file": "L4.png", "z": 780.0,  "motion": { "bob_x": 0.0, "bob_y": 1.6 } },
    { "file": "L5.png", "z": 460.0,  "motion": { "bob_x": 7.5, "bob_y": 8.5 } }
  ]
}
```

### Step 3 — 双引擎原生真透明拆层
- **`1k` 模式（免 API Key）**：使用 Agent 内置 Nano Banana 3 生图能力参考 `<task_dir>/original_clean.png` 分批并发（≤ 3 路）逐层生成并保存至 `<task_dir>/layers/L1.png..LN.png`（`L2..LN` 必须启用原生透明背景）。
- **`2k` / `4k` 模式（Gemini API）**：
```bash
python "<SKILL_DIR>/scripts/extract_layers_api.py" --task-dir "<task_dir>" --tier 4k --concurrency 2
```
> 若仅重跑某单层，可追加 `--only L5 --overwrite`。

### Step 4 — 一键验收 + 双形态出片 + 生成空间画廊与二维码
使用统一收口脚本 `deliver.py`，一条命令完成「RGBA 回叠质检 → 交互式 3D 全息卡 HTML → 4.0s @ 60fps 无缝 Live 实况全套 → Apple Liquid Glass 空间画廊 → 局域网 HTTPS 二维码」：
```bash
python "<SKILL_DIR>/scripts/deliver.py" --task-dir "<task_dir>" --solo
```
- 去掉 `--solo` 则自动汇总 `--tasks-dir` 下的全部已构建作品，生成多卡空间画廊；
- 如需分步调用，所有单脚本均独立可用：
  - `verify_layers.py --task-dir "<task_dir>"`（务必用视觉检查 `<task_dir>/qa/qa_layers_composite.png`，确认无白边、无主体断裂、无漏透明再交付）
  - `build_interactive_card.py --task-dir "<task_dir>"`
  - `build_live_photo.py --task-dir "<task_dir>" --fps 60 --duration 4.0`
  - `build_gallery_hub.py --tasks-dir "./cinema25d/tasks" --out-dir "./cinema25d/gallery"`

### Step 5 — 启动局域网双协议服务（手机扫码 & 真机重力感应必须开启！）
> **重要说明（必须向用户讲清）**：
> - 直接双击本地 `interactive_3d_card.html` 可以在电脑端鼠标预览，或在手机端单指拖拽 3D；
> - **但若要「手机扫码直接打开」并「开启 iOS / 安卓真机重力感应（陀螺仪）」，必须启动本步骤的本地局域网 HTTPS 服务！**（一是因为扫码访问需要本地服务托管网页，二是因为苹果 Safari / 微信及安卓浏览器安全策略强制规定 `file://` 与普通 `http://` 禁止读取陀螺仪，仅 `https://` 安全上下文才会放行体感授权）。
> - 在沙箱环境中运行 Agent 时，此服务必须启动在**宿主机网络**（非隔离沙箱）下，用户电脑浏览器和同 Wi-Fi 手机才能正常访问。

```bash
python "<SKILL_DIR>/scripts/serve_lan_https.py" --dir "./cinema25d/gallery" --http-port 8125 --https-port 8443
```
启动后会自动完成 4 件事：
1. 自动探测当前真实局域网 IP（自动过滤 WSL / Hyper-V / Docker 虚拟网卡）；
2. 自动签发包含该局域网 IP SAN 的自签 TLS 证书（`cryptography`，IP 变化自动重签）；
3. 实时生成经验证可扫的 `<gallery_dir>/mobile_qr.png`（指向 `https://<LAN_IP>:8443/`）并同步给网页端 `/api/lan-info.json`（禁用缓存，永不出现过期二维码）；
4. 同步开放：
   - **电脑端预览**：`http://localhost:8125/`（零证书弹窗，页面底部直接显示可点击放大的手机扫码二维码）
   - **手机端扫码真机体感**：`https://<LAN_IP>:8443/`（同一 Wi-Fi / 热点扫码，首次点「高级 → 继续访问 / 信任」即可解锁 iOS Safari / 微信 / 安卓真机重力感应，并可在画廊右上角点击 `◉ LIVE` 保存 60FPS 实况图）。
