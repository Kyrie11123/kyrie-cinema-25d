# Kyrie Cinema 2.5D · 一图直出 2.5D 全息动态卡片 & 无限循环 Live 实况图 Skill

> **One Static Image → 4K Interactive 3D Holographic Card (Mobile Gyroscope + 3D Layer Explode) + 60FPS Seamless-Loop Live Photo**  
> 基于 **Google Nano Banana 3 原生真透明 RGBA 图层拆解**，零图生视频重绘、人物五官与原画笔触 100% 不崩、0 抽卡。

---

## 核心亮点

- **一张静态图，同步双形态直出**：
  1. **交互式全息 3D 卡片（单文件 HTML + Apple 空间画廊）**：
     - Apple 暗房空间展台 + 随画作呼吸的 Ambilight 动态氛围光 + 底部 **Apple Liquid Glass 可收起液态玻璃球**
     - 一键 **3D 拆层**（支持 360° 拖拽审视每一片悬浮透明玻璃层）+ `1× / 2× / 3×` 景深强度切换
     - 电脑端鼠标悬停体感；手机端同一 Wi-Fi / 热点**扫描网页端自动生成的二维码**，直开局域网 HTTPS 入口，解锁 **iOS Safari / 微信 / 安卓真机硬件重力感应**
  2. **60FPS 首尾无缝无限循环 Live 实况图（`4.0s @ 60fps` 电影呼吸微弧）**：
     - 优雅克制的呼吸微弧视差轨，第 0 帧与结尾帧数学严格闭环（接缝误差 `0.0000`），告别眩晕甩动
     - 纯 Python 跨平台生成（Windows / macOS / Linux 均可运行，无需 Mac 电脑），一次导出全平台实况原件：
       - **安卓 / 小红书单文件实况图**（`*_motion_live.jpg`，纯净中性 EXIF + 双写 Google V1/V2 MotionPhoto XMP）
       - **苹果原生实况包与原件**（`*_live.livp` 封装包 + `*_live.jpg` Apple MakerNote `0x0011` UUID + `*_live.mov` `content.identifier` 与 `mebx still-image-time` 轨道）
       - **60FPS 无限循环高清视频**（`*_loop_60fps.mp4`）
     - 内置 **Apple VisionOS / iOS 26 风格 `◉ LIVE` 预览与分平台下载弹窗**

---

## 双引擎模式说明（免 Key 直出 vs 超清 API）

> **重点说明**：
> - **Antigravity（反重力）用户可直接免 Key 使用**：本 Skill 默认走 **`1k` 内置模式**，在 **Antigravity（反重力）** 中安装后，**无需配置任何 API Key**，直接调用反重力内置的 Nano Banana 3 生图能力即可一图直出完整的交互式 3D 全息卡片、60FPS 无缝 Live 实况图与局域网扫码画廊！
> - **原生 `2K` / `4K` 超清母版需调用 Gemini API**：如果你追求发丝级、商业展示级的 **原生 2K 或 4K 超清透明拆层**，请配置 Google Gemini 官方 API Key（环境变量 `GEMINI_API_KEY`），Skill 会自动切换至官方 `gemini-nano-banana-3` 原生透明通道 API 拆层。

| 模式 | 生图 / 拆层引擎 | 是否需要 API Key | 交付成果 | 推荐场景 |
| :--- | :--- | :--- | :--- | :--- |
| **`1k`（默认）** | **Antigravity 内置 Nano Banana 3** | **不需要（0 门槛直出）** | 全息 3D 卡片 HTML + 60FPS Live 实况全套 + 局域网 HTTPS 二维码画廊 | 快速上手、日常发图体验、零成本创作 |
| **`2k`** | Google Gemini API（`gemini-nano-banana-3`） | 需要 `GEMINI_API_KEY` | 原生 2K 拆层全息 3D 卡 + 60FPS Live 实况全套 + 局域网扫码画廊 | 抖音 / 小红书高清内容创作 |
| **`4k`** | Google Gemini API（`gemini-nano-banana-3`） | 需要 `GEMINI_API_KEY` | 原生 4K 发丝级全息 3D 卡 + 60FPS Live 实况全套 + 局域网扫码画廊 | 收藏级母版、大屏 / 商业展示 |

---

## 快速开始

### 1. 安装 Skill
将 `kyrie-cinema-25d` 文件夹放入你的 Agent Skills 目录（例如项目内 `.agents/skills/kyrie-cinema-25d/` 或全局 `~/.agents/skills/kyrie-cinema-25d/`）。

### 2. 安装 Python 依赖 & FFmpeg
```bash
pip install -r kyrie-cinema-25d/requirements.txt
```
- Python `3.10+`（依赖：`pillow`、`numpy`、`opencv-python`、`cryptography`；内置纯 Python 二维码编码器，无需额外安装 `qrcode`）
- 确保系统 `PATH` 中已安装 `ffmpeg` 与 `ffprobe`（用于封装 60FPS Live 实况图与轨道自检）

### 3. （仅 `2K` / `4K` 超清模式需要）配置 Gemini API Key
若仅使用反重力内置 `1K` 模式，**直接跳过此步**。如需原生 `2K` / `4K` 超清输出，设置标准环境变量：
```bash
# macOS / Linux
export GEMINI_API_KEY="your-gemini-api-key"

# Windows PowerShell
$env:GEMINI_API_KEY="your-gemini-api-key"
```

### 4. 一句话触发创作
直接把任意一张图片拖进对话窗口并发送：
- **反重力零 Key 直出（1K）**：
  > 用 `kyrie-cinema-25d` 把这张图做成 2.5D 全息 3D 卡片和 60 帧 Live 实况图，并启动局域网扫码画廊。
- **超清 4K 母版（需已配置 `GEMINI_API_KEY`）**：
  > 用 `kyrie-cinema-25d` 跑 4K 模式，把这张图做成 4K 全息 3D 卡片和 60 帧 Live 实况图。

---

## 手机扫码打开 & 开启真机重力感应（必读！）

> **常见疑问：直接双击打开生成的 HTML 文件，不启动本地 HTTPS 服务行不行？**
> - **电脑端直接双击 HTML**：**可以！** 单文件 `interactive_3d_card.html` 无需任何服务器即可在电脑浏览器打开，鼠标悬停 3D 视差、3D 拆层、景深调节全部正常。
> - **手机端想「扫码打开」并「开启真机重力感应」**：**不行，必须启动内置的本地局域网 HTTPS 服务！** 原因有两条硬限制：
>   1. **扫码直连前提**：手机扫描二维码访问电脑里的作品，电脑必须先运行本地服务，同一 Wi-Fi / 热点下的手机才能连进来；
>   2. **iOS / 安卓陀螺仪安全限制**：苹果 Safari / 微信内置浏览器与现代安卓浏览器强制规定，**本地文件（`file://`）和普通 HTTP 局域网地址一律禁用陀螺仪硬件传感器**，只有通过 **HTTPS 安全链接**打开页面，才会弹出「允许访问动作与方向」并解锁真机重力感应！

| 打开方式 | 电脑鼠标 3D & 拆层 | 手机单指拖拽 3D | 手机扫码直开 | 真机重力感应（陀螺仪） |
| :--- | :---: | :---: | :---: | :---: |
| 直接双击 / 发送单文件 `interactive_3d_card.html` | ✅ | ✅ | ❌ | ❌（受系统安全策略屏蔽） |
| 启动本 Skill 内置 `serve_lan_https.py`（默认推荐） | ✅（`http://localhost:8125/` 免警告） | ✅ | ✅（网页自带二维码） | ✅（`https://<LAN_IP>:8443/`） |

### 一条命令启动局域网双协议服务（Agent 也会自动帮你起）

```bash
python kyrie-cinema-25d/scripts/serve_lan_https.py --dir ./cinema25d/gallery --http-port 8125 --https-port 8443
```
脚本会自动识别你当前的真实 Wi-Fi 局域网 IP（自动忽略 WSL / Hyper-V / Docker 虚拟网卡）、自动签发局域网自签 TLS 证书、自动刷新页面里的二维码 `mobile_qr.png`：

1. **电脑端预览**：浏览器打开 `http://localhost:8125/`（免证书弹窗，画廊底部直接展示实时局域网二维码，点击二维码可弹出放大窗口方便扫）。
2. **手机端真机扫码**：
   - 确保手机与电脑连接在**同一个 Wi-Fi 或同一手机热点**下（且本服务保持运行中）；
   - 直接扫描网页底部的二维码，打开 `https://<你的局域网IP>:8443/`；
   - 首次进入自签 HTTPS 页面时，点浏览器提示的 **「高级 / 详细信息 → 继续访问 / 信任」** 即可解锁 iOS Safari / 微信 / 安卓真机硬件陀螺仪；
   - 点击画廊内任意卡片 → 点击底部液态玻璃球 → 开启 **「感应」** 或 **「3D拆层」**；点击卡片右上角 **`◉ LIVE`** 可预览并保存 60FPS 无限循环实况图。

> **关于苹果实况图的小提示**：受 iOS 网页下载机制限制，Safari 无法直接把实况照片写入系统相册。网页弹窗已为你自动打包好标准 `.livp`（可通过网盘 App 一键存为系统实况图）以及 `JPG + MOV` 配对原件（通过 Mac AirDrop 同时发给 iPhone 即可自动合成为原生 Live Photo）；安卓与小红书用户直接保存单文件 `*_motion_live.jpg` 即可识别为动态实况图。

---

## 目录结构

```text
kyrie-cinema-25d/
├── SKILL.md                          # Agent 标准执行规范与 JSON 协议
├── README.md                         # 项目介绍与上手指南
├── LICENSE                           # MIT 开源协议
├── requirements.txt                  # Python 依赖清单
├── references/
│   └── composition-and-depth.md      # 2.5D 景深构图心法与 5 层拆解铁律
└── scripts/
    ├── init_task.py                  # 任务目录初始化、黑边自动裁剪与画幅检测
    ├── extract_layers_api.py         # 2K / 4K Gemini Nano Banana 3 原生 RGBA 拆层器
    ├── verify_layers.py              # RGBA 透明通道质检与预乘回叠对比图生成
    ├── build_interactive_card.py     # 单文件 Apple Liquid Glass 交互式 3D 全息卡生成器
    ├── build_live_photo.py           # 4.0s @ 60fps 呼吸微弧全平台 Live 实况图引擎
    ├── build_gallery_hub.py          # 通用空间画廊生成器（单卡居中 / 多卡网格 + LIVE 弹窗）
    ├── serve_lan_https.py            # 局域网 HTTP + HTTPS 双协议服务 & 纯 Python 自动二维码
    ├── deliver.py                    # 一键收口管线（验收 → 3D卡 → Live实况 → 画廊 → 二维码）
    └── render_cinema_25d.py          # 可选：离线 60FPS 电影运镜 MP4 渲染器
```

---

## License

MIT License · Made with love by **Kyrie 的 AI 实验室**
