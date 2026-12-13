---
name: kyrie-cinema-25d
description: >-
  Turn ONE flat static image (or a text prompt) into interactive 4K 3D cards AND
  a 60fps infinite-loop Live Photo using Nano Banana 3 native transparent RGBA
  decomposition. v2.0 supports TWO card engines: (1) Apple Liquid Glass 2.5D
  Holographic Spatial Card + 60fps seamless-loop Live Photo (Android/XHS
  MotionPhoto + Apple .livp/JPG+MOV), AND (2) AAA WebGL 3D Mythic Gacha
  Collector Card (4-beat shockwave flip reveal, SAR thin-film iridescence & gold
  foil toggle, break-frame 3D cast shadows, 7-layer 3D explode, optional custom
  card back/frame/dialogue audio, and LAN HTTPS mobile gyroscope QR). Supports
  1K built-in (zero API key) and native 2K / 4K via Gemini API.
---

# Kyrie Cinema 2.5D · v2.0 一图直出 2.5D 全息动态卡片 / 3D 典藏抽卡闪卡 & Live 实况图 Skill

发给 Agent **任意一张静态图**（或一句话先生成高纵深原图），自动拆解为 **3–6 层原生真透明 RGBA 图层**（零图生视频重绘、人物五官与原画笔触 100% 不崩），**一次拆层即可直出三大形态 + 自动生成局域网 HTTPS 二维码手机扫码直玩**：

1. **交互式 4K 全息 3D 空间卡片（`--mode spatial`）**：
   - Apple 暗房空间画廊 + 动态 Ambilight 氛围光 + 底部 **Apple Liquid Glass 可收起悬浮控制球**
   - 一键 **3D 拆层**（拖拽 360° 审视透明切片）、`1× / 2× / 3×` 景深强度切换
2. **传世级 WebGL 3D 典藏抽卡闪卡（`--mode gacha` · v2.0 新增！）**：
   - **4 拍电影级破封抽卡**：封印卡背悬停微颤与光涟漪 → 原地蓄力坍缩 3D 能量漩涡 → **3D 倾斜体积冲击波 + 丝带光轨 + 3D 碎晶**爆裂翻牌 → 慢动作凌空亮相与重磅落卡光刃横扫
   - **真实 WebGL SAR 物理薄膜干涉折光**：支持 **`幻彩 SAR` / `炉石鎏金` / `纯净原画`** 三档一键切换，内置 **双人脸抗过曝保护**、实体拉丝金 3D 卡边厚度、**L3/L4 破框人物动态投影** 以及 **7 层 3D 实体拆层模式**
   - **四大元素配色主题**：`gold`（鎏金传世）、`crimson`（烈焰赤金）、`emerald`（辟邪神雷青金）、`azure`（沧溟冰雷）
   - **开箱零配置 + 顶配可定制**：不提供额外素材时自动程序化生成宋式黑曜鎏金卡背、错金银开窗卡框与无版权 Web Audio 东方战鼓/古筝/洪钟 4 拍合成音效；也支持通过 `gacha_config.json` 或 CLI 注入自定义 2K 卡背、2K 书法卡框、开卡语音与双角色台词音轨/字幕
3. **首尾无缝无限循环 60fps Live 实况图（`4.0s @ 60fps` 电影呼吸微弧）**：
   - 跨平台纯 Python 一次输出安卓/小红书单文件实况（`*_motion_live.jpg`）、苹果原生 `.livp` / `JPG+MOV` 与 `60fps` 循环 MP4，并在画廊右上角内置 VisionOS 风格 `◉ LIVE` 预览与保存弹窗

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
| **`1k`（默认）** | **Antigravity（反重力）内置 Nano Banana 3 生图**（≤3 路分批并发） | **免 API Key** | 3D 典藏抽卡 / 2.5D 全息卡 + 60fps Live 实况图 + 局域网扫码画廊 | 零门槛开箱即用、日常发图直出 |
| **`2k`** | Gemini API（`gemini-nano-banana-3`） | `GEMINI_API_KEY` 环境变量 | 原生 2K 透明拆层抽卡 / 全息卡 + 60fps Live 实况图 | 抖音 / 小红书高清发布 |
| **`4k`** | Gemini API（`gemini-nano-banana-3`） | `GEMINI_API_KEY` 环境变量 | 原生 4K 发丝级典藏抽卡 / 全息卡 + 60fps Live 实况图 | 收藏级母版、商业与作品集展示 |

---

## 标准端到端工作流（一张静态图 → 全部成品）

### Step 1 — 初始化独立任务目录
若用户发来现成图片，直接初始化（自动裁掉纯色画框边并识别画幅比例）：
```bash
python "<SKILL_DIR>/scripts/init_task.py" --image "<用户图片路径>" --base-dir "./cinema25d/tasks"
```
若用户只给了一句话创意或想做特定角色 3D 典藏抽卡，先读取 [references/composition-and-depth.md](references/composition-and-depth.md) 与 [references/gacha-card-craft.md](references/gacha-card-craft.md) 生成一张强纵深、人物/武器具备破框张力的 9:16 原图，再执行 `init_task.py`。

### Step 2 — 动态景深规划（写入 `prompts.json` 与 `scene_config.json`）
观察 `<task_dir>/original_clean.png` 的真实前后景层次，规划 **`3–6` 层**（抽卡模式强烈推荐 **5 层**：`L1 远景`、`L2 中远景法阵/氛围`、`L3 破框主体 A`、`L4 破框前景 B`、`L5 极近景火花`），严格遵守四条铁律：
1. **`L1` 纯远景不透明底图**：彻底擦除前景主体并自然补全被遮挡的背景；
2. **`L2..LN` 强制原生真透明 RGBA**：严禁绿幕或纯色背景兜底，Prompt 明确要求 `100% pure transparent RGBA alpha background (alpha = 0)`；
3. **Pixel-Lock 与连贯主体防断裂**：锁死原图机位、构图与像素坐标；整把武器、连贯手臂/羽翼禁止拆碎；
4. **遮挡区域主动补全（Inpainting）**：被前景挡住的法阵/剑阵/中景主体必须完整补全，防止大角度视差露洞。

### Step 3 — 双引擎原生真透明拆层
- **`1k` 模式（免 API Key）**：使用 Agent 内置 Nano Banana 3 生图能力参考 `<task_dir>/original_clean.png` 分批并发（≤ 3 路）逐层生成并保存至 `<task_dir>/layers/L1.png..LN.png`（`L2..LN` 启用原生透明背景）。
- **`2k` / `4k` 模式（Gemini API）**：
```bash
python "<SKILL_DIR>/scripts/extract_layers_api.py" --task-dir "<task_dir>" --tier 4k --concurrency 2
```
> 若仅重跑某单层，可追加 `--only L3 --overwrite`。

### Step 4 — 一键验收 + 交付（空间卡 / 3D 典藏抽卡 / 双模式全出）
使用统一收口脚本 `deliver.py`，按用户需求选择 `--mode`：

- **生成「3D 典藏抽卡闪卡」（v2.0 新玩法！）**：
```bash
python "<SKILL_DIR>/scripts/deliver.py" --task-dir "<task_dir>" --mode gacha --gacha-theme emerald --gacha-title "作品名" --solo
```
- **生成「2.5D 空间卡 + 60fps Live 实况图」（经典 v1.0）**：
```bash
python "<SKILL_DIR>/scripts/deliver.py" --task-dir "<task_dir>" --mode spatial --solo
```
- **一次全出「空间卡 + 3D 典藏抽卡 + 60fps Live 实况 + 空间画廊」**：
```bash
python "<SKILL_DIR>/scripts/deliver.py" --task-dir "<task_dir>" --mode both --gacha-theme gold --solo
```
> 若需为抽卡定制 2K 卡背、2K 错金银卡框、角色台词音轨/字幕或人脸抗过曝坐标，可在 `<task_dir>/gacha_config.json` 中声明，或直接调用独立脚本 `build_gacha_card.py`（详见 [references/gacha-card-craft.md](references/gacha-card-craft.md)）。
> 务必在交付前视觉检查 `<task_dir>/qa/qa_layers_composite.png` 确认无白边、无主体断裂。

### Step 5 — 启动局域网双协议服务（手机扫码 & 真机重力感应必须开启！）
> **重要说明（必须向用户讲清）**：
> - 直接双击本地 HTML 可在电脑端鼠标体验完整 3D 视差、抽卡动效与 3D 拆层；
> - **但若要「手机扫码直接打开」并「开启 iOS / 安卓真机重力感应（陀螺仪）」，必须启动本步骤的本地局域网 HTTPS 服务！**（手机 Safari / 微信及安卓浏览器强制规定仅 `https://` 安全上下文才放行陀螺仪权限）。
> - 在沙箱环境中运行 Agent 时，此服务必须启动在**宿主机网络**下，用户电脑浏览器和同 Wi-Fi 手机才能正常访问。

```bash
python "<SKILL_DIR>/scripts/serve_lan_https.py" --dir "./cinema25d/gallery" --http-port 8125 --https-port 8443
```
启动后自动开放：
- **电脑端预览**：`http://localhost:8125/`（免证书警告，点击卡片右上角 `◉ LIVE` 或左上角 `✦ 抽卡` 即可切换，点击底部或右上角二维码可扫码）
- **手机端扫码真机体感**：`https://<LAN_IP>:8443/`（同一 Wi-Fi / 热点扫码，首次信任局域网自签证书即可解锁真机重力感应与移动音频）。
