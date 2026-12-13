# Kyrie Cinema 2.5D (v2.0) · 一图直出 3D 典藏抽卡闪卡 & 2.5D 全息卡片 / 60FPS Live 实况图 Skill

> **One Static Image → AAA WebGL 3D Mythic Gacha Collector Card (`v2.0 NEW!`) + Apple Spatial 3D Holographic Card + 60FPS Seamless-Loop Live Photo**  
> 基于 **Google Nano Banana 3 原生真透明 RGBA 图层拆解**，零图生视频重绘、人物五官与原画笔触 100% 不崩、0 抽卡。

---

## v2.0 重磅升级 · 核心亮点

- **🆕 1. 传世级 WebGL 3D 典藏抽卡闪卡（`--mode gacha`）**：
  - **4 拍电影级破封翻牌**：封印卡背悬停微颤与光涟漪 → 原地蓄力 3D 漩涡坍缩 → **真 3D 倾斜体积冲击波 + 丝带光轨 + 3D 飞溅碎晶**爆裂翻转 → 慢动作凌空亮相与重磅落卡光刃横扫
  - **实体收藏级 WebGL GLSL 折光工艺**：支持 **`幻彩 SAR`（物理薄膜干涉微刻纹）/ `炉石鎏金` / `纯净原画`** 三档切换，内置 **双人脸抗过曝保护**、实体拉丝金 3D 卡边厚度、**破框人物动态 3D 投影** 与 **7 层 3D 实体拆层**
  - **四大元素配色主题**：`gold`（鎏金传世）、`crimson`（烈焰赤金）、`emerald`（辟邪神雷青金）、`azure`（沧溟冰雷）
  - **开箱零配置 & 顶配全开放**：无需任何额外素材即可自动程序化生成宋式黑曜鎏金卡背、错金银开窗卡框，并内置无版权 Web Audio 东方战鼓/古筝/洪钟 4 拍合成音效；同时支持注入自定义 2K 卡背、2K 书法卡框、角色台词音轨与双字幕
- **2. 交互式 4K 全息 3D 空间卡片（`--mode spatial`）**：
  - Apple 暗房空间展台 + 动态 Ambilight 氛围光 + 底部 **Apple Liquid Glass 可收起液态玻璃球**
  - 一键 **3D 拆层**（360° 拖拽审视每一片悬浮透明玻璃层）+ `1× / 2× / 3×` 景深切换
- **3. 60FPS 首尾无缝无限循环 Live 实况图（`4.0s @ 60fps` 电影呼吸微弧）**：
  - 纯 Python 跨平台生成（Windows / macOS / Linux 均可运行，无需 Mac），一次导出 **安卓 / 小红书单文件实况图（`*_motion_live.jpg`）**、**苹果原生 `.livp` / `JPG+MOV`** 与 **60FPS 循环 MP4**
  - 画廊内置 VisionOS / iOS 26 风格 `◉ LIVE` 预览与分平台保存弹窗
- **4. 手机扫码直玩 & 真机重力感应（内置局域网 HTTPS 服务）**：
  - 自动探测真实 Wi-Fi 局域网 IP、自动签发局域网自签证书并生成可扫二维码，手机同一 Wi-Fi 扫码即解锁 **iOS Safari / 微信 / 安卓真机硬件陀螺仪 + 移动端无延迟抽卡音效**

---

## 双引擎模式说明（免 Key 直出 vs 超清 API）

> **重点说明**：
> - **Antigravity（反重力）用户可直接免 Key 使用**：本 Skill 默认走 **`1k` 内置模式**，在 **Antigravity（反重力）** 中安装后，**无需配置任何 API Key**，直接调用反重力内置的 Nano Banana 3 生图能力即可一图直出 3D 典藏抽卡闪卡、2.5D 全息空间卡、60FPS 无缝 Live 实况图与局域网扫码画廊！
> - **原生 `2K` / `4K` 超清母版需调用 Gemini API**：如果你追求发丝级、商业展示级的 **原生 2K 或 4K 超清透明拆层**，请配置 Google Gemini 官方 API Key（环境变量 `GEMINI_API_KEY`），Skill 会自动切换至官方 `gemini-nano-banana-3` 原生透明通道 API 拆层。

| 模式 | 生图 / 拆层引擎 | 是否需要 API Key | 交付成果 | 推荐场景 |
| :--- | :--- | :--- | :--- | :--- |
| **`1k`（默认）** | **Antigravity 内置 Nano Banana 3** | **不需要（0 门槛直出）** | 3D 典藏抽卡 / 全息空间卡 + 60FPS Live 实况 + 局域网扫码画廊 | 快速上手、日常发图体验、零成本创作 |
| **`2k`** | Google Gemini API（`gemini-nano-banana-3`） | 需要 `GEMINI_API_KEY` | 原生 2K 拆层 3D 典藏抽卡 / 全息卡 + Live 实况 + 扫码画廊 | 抖音 / 小红书高清内容创作 |
| **`4k`** | Google Gemini API（`gemini-nano-banana-3`） | 需要 `GEMINI_API_KEY` | 原生 4K 发丝级 3D 典藏抽卡 / 全息卡 + Live 实况 + 扫码画廊 | 收藏级母版、大屏 / 商业展示 |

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
- **🆕 3D 典藏抽卡闪卡（反重力零 Key 1K 直出）**：
  > 用 `kyrie-cinema-25d` 的抽卡模式，把这张图做成带冲击波翻牌和 3D 拆层的 3D 典藏抽卡闪卡，并启动局域网扫码服务。
- **🆕 4K 超清典藏抽卡（青金辟邪神雷 / 赤金烈焰 / 鎏金传世）**：
  > 用 `kyrie-cinema-25d` 跑 4K `gacha` 模式（主题选 `emerald` / `crimson` / `gold`），一图直出 4K 破框 3D 典藏抽卡闪卡！
- **标准 2.5D 全息卡 + 60FPS Live 实况图**：
  > 用 `kyrie-cinema-25d` 把这张图做成 2.5D 全息 3D 卡片和 60 帧 Live 实况图，并启动局域网扫码画廊。

### 5. 命令行独立构建 3D 典藏抽卡示例
```bash
# 零配置一键生成（自动生成宋式黑曜鎏金卡背、错金银卡框与东方合成音效）
python kyrie-cinema-25d/scripts/build_gacha_card.py \
  --task-dir ./cinema25d/tasks/my_hero_4k \
  --theme emerald \
  --title "凌云剑仙"

# 或通过统一收口管线一次同步输出「3D 典藏抽卡 + 空间卡 + 60fps Live 实况 + 局域网画廊」
python kyrie-cinema-25d/scripts/deliver.py \
  --task-dir ./cinema25d/tasks/my_hero_4k \
  --mode both \
  --gacha-theme gold \
  --solo --serve
```

---

## 手机扫码打开 & 开启真机重力感应（必读！）

> **常见疑问：直接双击打开生成的 HTML 文件，不启动本地 HTTPS 服务行不行？**
> - **电脑端直接双击 HTML**：**可以！** 单文件 HTML 无需任何服务器即可在电脑浏览器体验完整抽卡动效、鼠标 3D 视差、SAR 折光与 7 层 3D 拆层。
> - **手机端想「扫码打开」并「开启真机重力感应」**：**不行，必须启动内置的本地局域网 HTTPS 服务！** 苹果 Safari / 微信及安卓浏览器强制规定，**`file://` 与普通 HTTP 局域网地址一律屏蔽陀螺仪传感器**，仅通过 **HTTPS 安全链接**打开才解锁真机重力感应！

| 打开方式 | 电脑抽卡 / 3D 拆层 | 手机单指拖拽 | 手机扫码直开 | 真机重力感应（陀螺仪） |
| :--- | :---: | :---: | :---: | :---: |
| 直接双击 / 发送单文件 HTML | ✅ | ✅ | ❌ | ❌（受系统安全策略屏蔽） |
| 启动本 Skill 内置 `serve_lan_https.py`（推荐） | ✅（`http://localhost:8125/` 免警告） | ✅ | ✅（网页自带二维码） | ✅（`https://<LAN_IP>:8443/`） |

```bash
python kyrie-cinema-25d/scripts/serve_lan_https.py --dir ./cinema25d/gallery --http-port 8125 --https-port 8443
```
1. **电脑端预览**：浏览器打开 `http://localhost:8125/`（免证书弹窗）。
2. **手机端真机扫码**：确保手机与电脑连同一 Wi-Fi / 热点，扫描页面二维码打开 `https://<你的局域网IP>:8443/`，首次信任局域网自签证书即可解锁真机重力感应、移动抽卡原声与 `◉ LIVE` 实况保存。

---

## 目录结构

```text
kyrie-cinema-25d/
├── SKILL.md                          # Agent 标准执行规范与 v2.0 双模式协议
├── README.md                         # 项目介绍与快速上手指南
├── LICENSE                           # MIT 开源协议
├── requirements.txt                  # Python 依赖清单
├── references/
│   ├── composition-and-depth.md      # 2.5D 景深构图心法与 5 层拆解铁律
│   └── gacha-card-craft.md           # v2.0 3D 典藏抽卡破框规范、4 大主题与配置协议
└── scripts/
    ├── init_task.py                  # 任务目录初始化、黑边自动裁剪与画幅检测
    ├── extract_layers_api.py         # 2K / 4K Gemini Nano Banana 3 原生 RGBA 拆层器
    ├── verify_layers.py              # RGBA 透明通道质检与预乘回叠对比图生成
    ├── build_gacha_card.py           # 🆕 v2.0 通用 WebGL 3D 典藏抽卡闪卡生成器
    ├── build_interactive_card.py     # 单文件 Apple Liquid Glass 交互式 3D 全息卡生成器
    ├── build_live_photo.py           # 4.0s @ 60fps 呼吸微弧全平台 Live 实况图引擎
    ├── build_gallery_hub.py          # 通用空间画廊生成器（支持空间卡 / 抽卡切换 / LIVE 弹窗）
    ├── serve_lan_https.py            # 局域网 HTTP + HTTPS 双协议服务 & 纯 Python 自动二维码
    ├── deliver.py                    # 一键收口管线（--mode spatial | gacha | both）
    └── render_cinema_25d.py          # 可选：离线 60FPS 电影运镜 MP4 渲染器
```

---

## License

MIT License · Made with love by **Kyrie 的 AI 实验室**
