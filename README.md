# 🎬 短剧自动生成 Agent

基于 [VeADK](https://github.com/volcengine/veadk-python) 框架构建的 AI Agent，能够根据用户输入的主题自动生成完整的短剧内容，包括剧本、分镜图片、视频片段和最终合成视频。

## 🏗️ 设计思路

### 核心理念

本项目的设计目标是创建一个**端到端**的短剧生成流水线：

```
用户主题 → 剧本创作 → 分镜图片 → 视频片段 → 最终合成视频
```

### 面临的挑战与解决方案

| 挑战 | 解决方案 |
|------|----------|
| **角色一致性** | 使用参考图模式（single_image_to_single），第一张图作为后续所有场景的参考 |
| **视频合成** | 优先使用本地 MoviePy 拼接，自动下载视频并合成 |
| **多版本兼容** | 支持 MoviePy 1.x 和 2.x 两种 API |
| **环境隔离** | 支持系统 Python 和虚拟环境两种运行方式 |

### 工作流程

```
┌─────────────────────────────────────────────────────────────────┐
│                      用户输入主题                                │
└─────────────────────────┬───────────────────────────────────────┘
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│  Step 1: 剧本创作                                                │
│  - LLM 生成结构化剧本（3-5个场景）                                │
│  - 创建【角色档案】确保一致性                                     │
└─────────────────────────┬───────────────────────────────────────┘
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│  Step 2: 生成参考图（第一张图）                                   │
│  - 使用 text_to_single 模式                                      │
│  - 包含完整的角色描述                                            │
│  - 保存 URL 作为后续参考                                         │
└─────────────────────────┬───────────────────────────────────────┘
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│  Step 3: 生成其他场景图片                                         │
│  - 使用 single_image_to_single 模式                              │
│  - 输入参考图 URL 确保角色一致                                    │
└─────────────────────────┬───────────────────────────────────────┘
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│  Step 4: 图片转视频                                              │
│  - 使用 video_generate 工具                                      │
│  - 图片作为 first_frame                                          │
│  - 每段视频 5 秒左右                                              │
└─────────────────────────┬───────────────────────────────────────┘
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│  Step 5: 本地视频合成                                            │
│  - 自动下载所有视频片段                                          │
│  - 使用 MoviePy 拼接                                             │
│  - 添加淡入淡出转场效果                                          │
│  - 输出最终合成视频                                              │
└─────────────────────────────────────────────────────────────────┘
```

## 🛠️ 技术架构

### 核心技术栈

| 组件 | 技术 | 说明 |
|------|------|------|
| **Agent 框架** | VeADK | 火山引擎 Agent 开发框架 |
| **LLM** | doubao-seed-1-6 | 剧本创作和流程控制 |
| **图片生成** | Seedream 4.0 | 高质量分镜图生成 |
| **视频生成** | Seedance 1.5 Pro | 图片转视频 |
| **视频合成** | MoviePy | 本地视频拼接 |

### 项目结构

```
short_drama_agent/
├── agent.py              # 🎯 Agent 定义（核心）
├── run.py                # 🚀 运行入口
├── config.yaml           # ⚙️ VeADK 配置
├── .env                  # 🔑 API Key 配置
│
├── prompts/              # 📝 Prompt 模板
│   └── drama_prompts.py  # 系统指令 + 角色一致性策略
│
├── tools/                # 🔧 自定义工具
│   ├── script_tools.py   # 剧本生成/解析工具
│   ├── video_tools.py    # 视频拼接工具（Agent 可调用）
│   └── video_stitcher.py # 本地视频合成脚本（MoviePy）
│
└── README.md             # 📖 本文档
```

### Agent 工具列表

| 工具 | 来源 | 功能 |
|------|------|------|
| `image_generate` | VeADK 内置 | 生成分镜图片 |
| `video_generate` | VeADK 内置 | 图片生成视频 |
| `stitch_videos_local` | 自定义 | ⭐ 本地视频拼接 |
| `stitch_videos` | 自定义 | 云端视频拼接 |
| `check_stitch_result` | 自定义 | 查询云端拼接状态 |
| `get_available_transitions` | 自定义 | 获取转场效果 |
| `generate_script_outline` | 自定义 | 生成剧本大纲 |
| `parse_script_to_scenes` | 自定义 | 解析剧本为场景 |
| `format_image_prompt` | 自定义 | 格式化图片提示词 |
| `format_video_prompt` | 自定义 | 格式化视频提示词 |

## ✨ 功能特性

- 📝 **剧本自动生成**: 根据主题创作结构化剧本
- 🎨 **角色一致性**: 使用参考图确保角色外观统一
- 🎥 **视频自动合成**: 下载 + 拼接 + 转场一体化
- 📦 **多版本兼容**: 支持 MoviePy 1.x 和 2.x

## 📋 前置要求

1. Python 3.9+ (系统 Python 需安装 moviepy)
2. 火山引擎账号和 API Key
3. 已开通服务：火山方舟、Seedream 4.0、Seedance 1.5 Pro

## 🚀 快速开始

### 1. 安装依赖

```bash
# VeADK 框架
pip install veadk-python python-dotenv

# 视频合成（使用系统 Python）
pip3 install moviepy requests
```

### 2. 配置 API Key

编辑 `.env` 文件：

```bash
MODEL_AGENT_API_KEY=your_ark_api_key_here
MODEL_IMAGE_API_KEY=your_image_api_key_here
MODEL_VIDEO_API_KEY=your_video_api_key_here
```

### 3. 运行 Agent

```bash
cd short_drama_agent

# 交互模式
python run.py

# 直接生成
python run.py "一只小猫意外成为公司CEO的搞笑短剧"

# 使用精简版（仅图片）
python run.py --lite "时间旅行者的咖啡店"
```

### 4. 手动视频合成（可选）

如果 Agent 没有自动合成视频，使用以下命令：

```bash
# 使用系统 Python (有 moviepy 的版本)
/Library/Developer/CommandLineTools/usr/bin/python3 tools/video_stitcher.py \
  "视频1_URL" "视频2_URL" "视频3_URL" \
  -o "最终视频.mp4"

# 不添加转场效果（更快）
/Library/Developer/CommandLineTools/usr/bin/python3 tools/video_stitcher.py \
  "URL1" "URL2" "URL3" \
  -o output.mp4 --no-fade
```

## 📝 输出示例

```
📋 角色档案
-----------
【角色档案】
角色名称: 小橘
外观特征: 一只胖橘色虎斑猫，圆脸，金色眼睛，白色腹部
服装配饰: 深蓝色西装，红色领带，金框眼镜
艺术风格: 3D皮克斯动画风格，温暖明亮的色调

🎨 分镜图片
-----------
场景1: https://xxx.volces.com/scene_1.png
场景2: https://xxx.volces.com/scene_2.png
场景3: https://xxx.volces.com/scene_3.png

🎬 视频片段
-----------
片段1: https://xxx.volces.com/scene_1.mp4
片段2: https://xxx.volces.com/scene_2.mp4
片段3: https://xxx.volces.com/scene_3.mp4

🎥 最终合成视频
-----------
输出文件: /path/to/橘猫CEO奇遇记.mp4
视频时长: 30.25 秒
文件大小: 6.82 MB
```

## 🔧 自定义扩展

### 修改系统提示词

编辑 `prompts/drama_prompts.py` 中的 `DRAMA_DIRECTOR_INSTRUCTION`。

### 添加新工具

1. 在 `tools/` 目录下创建新文件
2. 在 `tools/__init__.py` 中导出
3. 在 `agent.py` 中添加到工具列表

### 调整生成参数

修改 `tools/script_tools.py` 中的默认参数。

## 🐛 常见问题

### Q: moviepy 未安装？
A: 需要使用安装了 moviepy 的 Python：
```bash
/Library/Developer/CommandLineTools/usr/bin/python3 tools/video_stitcher.py ...
```

### Q: 角色外观不一致？
A: 确保第一张图后使用 `single_image_to_single` 模式，并传入参考图 URL。

### Q: 视频合成失败？
A: 检查 MoviePy 版本兼容性，或使用 `--no-fade` 跳过转场效果。

## 📚 相关资源

- [VeADK 文档](https://volcengine.github.io/veadk-python/)
- [火山方舟控制台](https://console.volcengine.com/ark/)
- [Seedream 4.0 文档](https://www.volcengine.com/docs/82379/seedream)
- [Seedance 1.5 文档](https://www.volcengine.com/docs/82379/seedance)

## 📄 许可证

Apache License 2.0
