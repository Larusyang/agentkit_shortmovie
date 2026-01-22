# 🎬 短剧自动生成 Agent

基于 [VeADK](https://github.com/volcengine/veadk-python) 框架构建的 AI Agent，能够根据用户输入的主题自动生成完整的短剧内容。

## ✨ 功能特性

- 📝 **剧本自动生成**: 根据主题创作结构化的剧本，包含场景描述、动作和旁白
- 🎨 **分镜图片生成**: 使用 Seedream 4.0 为每个场景生成高质量分镜图片
- 🎥 **视频片段生成**: 使用 Seedance 1.5 Pro 将分镜转为 3-12 秒的视频片段
- 🔄 **端到端流程**: 从主题到视频的一站式生成

## 📋 前置要求

1. Python 3.10+
2. 火山引擎账号和 API Key
3. 已开通以下服务：
   - 火山方舟 (ARK) - 用于 LLM 对话
   - Seedream 4.0 - 用于图片生成
   - Seedance 1.5 Pro - 用于视频生成

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install veadk-python python-dotenv
```

### 2. 配置 API Key

编辑 `.env` 文件，填入您的 API Key：

```bash
# ARK API Key (必需)
MODEL_AGENT_API_KEY=your_ark_api_key_here

# 图片生成 API Key (可选，默认使用 AGENT API Key)
MODEL_IMAGE_API_KEY=your_image_api_key_here

# 视频生成 API Key (可选，默认使用 AGENT API Key)
MODEL_VIDEO_API_KEY=your_video_api_key_here
```

> 💡 获取 API Key: https://console.volcengine.com/ark/region:ark+cn-beijing/apiKey

### 3. 运行 Agent

```bash
cd short_drama_agent

# 交互模式
python run.py

# 直接生成
python run.py "一只小猫意外成为公司CEO的搞笑短剧"

# 使用精简版（仅生成图片，不生成视频）
python run.py --lite "时间旅行者的咖啡店"
```

## 📁 项目结构

```
short_drama_agent/
├── __init__.py           # 模块导出
├── agent.py              # Agent 定义
├── run.py                # 运行入口
├── config.yaml           # VeADK 配置
├── .env                  # API Key 配置
├── prompts/              # Prompt 模板
│   ├── __init__.py
│   └── drama_prompts.py  # 剧本生成提示词
├── tools/                # 自定义工具
│   ├── __init__.py
│   └── script_tools.py   # 剧本工具函数
└── README.md             # 本文档
```

## 🎯 使用示例

### Python 代码调用

```python
import asyncio
from veadk import Runner
from short_drama_agent import root_agent

async def generate_drama():
    runner = Runner(
        agent=root_agent,
        app_name="my_drama_app",
    )
    
    result = await runner.run(
        messages="请生成一个30秒的短剧，主题是：机器人学会做饭",
        session_id="my-session-001",
    )
    
    print(result)

asyncio.run(generate_drama())
```

### 输入示例

```
请帮我生成一个短剧，主题是：一只小猫意外成为了公司CEO

要求：
- 时长约30秒
- 风格：搞笑幽默
- 3-4个场景
```

### 输出示例

```
📝 剧本概要
-----------
标题: CEO喵喵
时长: 30秒
风格: 搞笑幽默

🎨 分镜图片
-----------
场景1: https://xxx.volces.com/scene_1.png
场景2: https://xxx.volces.com/scene_2.png
场景3: https://xxx.volces.com/scene_3.png

🎬 视频片段
-----------
片段1: https://xxx.volces.com/scene_1.mp4 (10秒)
片段2: https://xxx.volces.com/scene_2.mp4 (10秒)
片段3: https://xxx.volces.com/scene_3.mp4 (10秒)
```

## ⚙️ 配置说明

### config.yaml

```yaml
model:
  agent:
    provider: openai
    name: doubao-seed-1-6-250615      # LLM 模型
    api_base: https://ark.cn-beijing.volces.com/api/v3/
  
  video:
    name: doubao-seedance-1-5-pro-251215  # 视频生成模型
  
  image:
    name: doubao-seedream-4-0-250828      # 图片生成模型
```

### 模型参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| 图片尺寸 | 分镜图片分辨率 | 2560x1440 (16:9) |
| 视频分辨率 | 输出视频分辨率 | 720p |
| 视频时长 | 每个片段的时长 | 5秒 (范围 3-12秒) |
| 视频宽高比 | 输出视频的宽高比 | 16:9 |

## 🔧 自定义扩展

### 修改系统提示词

编辑 `prompts/drama_prompts.py` 中的 `DRAMA_DIRECTOR_INSTRUCTION` 来调整 Agent 的行为。

### 添加新工具

在 `tools/` 目录下创建新的工具函数，然后在 `agent.py` 中注册。

### 调整生成参数

修改 `tools/script_tools.py` 中的默认参数来调整图片和视频生成的设置。

## 🐛 常见问题

### Q: 视频生成失败，提示超时？

A: 视频生成可能需要较长时间（1-5分钟），请确保网络稳定。默认超时为 20 分钟。

### Q: 图片风格不一致？

A: 在剧本创作阶段添加更详细的风格描述，确保所有场景使用统一的视觉风格关键词。

### Q: API 调用失败？

A: 检查以下几点：
1. API Key 是否正确配置
2. 账户余额是否充足
3. 是否已开通对应的模型服务

## 📚 相关资源

- [VeADK 文档](https://volcengine.github.io/veadk-python/)
- [火山方舟控制台](https://console.volcengine.com/ark/)
- [Seedream 4.0 文档](https://www.volcengine.com/docs/82379/seedream)
- [Seedance 1.5 文档](https://www.volcengine.com/docs/82379/seedance)

## 📄 许可证

Apache License 2.0
