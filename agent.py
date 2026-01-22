# Copyright (c) 2026 Short Drama Agent Project
# Licensed under the Apache License, Version 2.0

"""
短剧自动生成 Agent（优化版）

基于 VeADK 框架构建的 AI Agent，能够根据用户输入的主题
自动生成完整的短剧内容，包括剧本、分镜图片、视频片段和最终合成视频。

优化特性：
- 角色一致性：使用参考图模式确保角色外观一致
- 视频合成：自动将视频片段拼接成完整视频
"""

from veadk import Agent
from veadk.tools.builtin_tools.image_generate import image_generate
from veadk.tools.builtin_tools.video_generate import video_generate

# 支持作为包导入或直接运行
try:
    from .prompts.drama_prompts import (
        DRAMA_DIRECTOR_INSTRUCTION,
        CHARACTER_PROFILE_TEMPLATE,
    )
    from .tools.script_tools import (
        generate_script_outline,
        parse_script_to_scenes,
        format_image_prompt,
        format_video_prompt,
    )
    from .tools.video_tools import (
        stitch_videos,
        check_stitch_result,
        get_available_transitions,
        stitch_videos_local,
    )
except ImportError:
    from prompts.drama_prompts import (
        DRAMA_DIRECTOR_INSTRUCTION,
        CHARACTER_PROFILE_TEMPLATE,
    )
    from tools.script_tools import (
        generate_script_outline,
        parse_script_to_scenes,
        format_image_prompt,
        format_video_prompt,
    )
    from tools.video_tools import (
        stitch_videos,
        check_stitch_result,
        get_available_transitions,
        stitch_videos_local,
    )


# ============================================
# 短剧导演 Agent - 核心 Agent（优化版）
# ============================================

root_agent = Agent(
    name="short_drama_director",
    description="""
    短剧导演 AI Agent（优化版）。
    能够根据用户提供的主题或故事大纲，自动生成完整的短剧内容，
    包括剧本创作、分镜图片生成、视频片段生成和最终视频合成。
    
    特性：
    - 使用参考图模式确保角色一致性
    - 自动合成最终视频
    """,
    instruction=DRAMA_DIRECTOR_INSTRUCTION,
    model_name="doubao-seed-1-6-250615",
    tools=[
        # 内置工具：图片生成（Seedream 4.0）
        image_generate,
        # 内置工具：视频生成（Seedance 1.5 Pro）
        video_generate,
        # 新增：本地视频拼接（自动下载+MoviePy合成）
        stitch_videos_local,
        # 新增：云端视频拼接（MCP服务）
        stitch_videos,
        # 新增：查询拼接结果
        check_stitch_result,
        # 新增：获取可用转场效果
        get_available_transitions,
        # 自定义工具：剧本大纲生成
        generate_script_outline,
        # 自定义工具：剧本解析
        parse_script_to_scenes,
        # 自定义工具：图片提示词格式化
        format_image_prompt,
        # 自定义工具：视频提示词格式化
        format_video_prompt,
    ],
)


# ============================================
# 可选：创建简化版 Agent（仅生成剧本和图片）
# ============================================

LITE_INSTRUCTION = """
你是一个短剧导演助手（精简版）。根据用户的主题，创作剧本并生成分镜图片。

## 角色一致性策略

1. 首先创建角色档案，包含详细的外观描述
2. 第一张图使用 text_to_single 生成
3. 后续图使用 single_image_to_single，以第一张图为参考

## 工作流程

1. 创建角色档案
2. 生成场景1图片（作为参考图）
3. 使用参考图生成后续场景图片
4. 输出完整的剧本和图片链接

## 图片生成示例

第一张图：
```json
{
    "task_type": "text_to_single",
    "prompt": "[角色档案] + 场景描述，高清，细节丰富",
    "size": "2560x1440"
}
```

后续图片：
```json
{
    "task_type": "single_image_to_single",
    "image": "第一张图的URL",
    "prompt": "[角色档案] + 场景描述，保持角色一致",
    "size": "2560x1440"
}
```
"""

lite_agent = Agent(
    name="short_drama_lite",
    description="""
    短剧导演 AI Agent（精简版）。
    生成剧本和分镜图片，不包含视频生成。
    使用参考图模式确保角色一致性。
    """,
    instruction=LITE_INSTRUCTION,
    model_name="doubao-seed-1-6-250615",
    tools=[
        image_generate,
        generate_script_outline,
        parse_script_to_scenes,
        format_image_prompt,
    ],
)


# ============================================
# 导出
# ============================================

__all__ = ["root_agent", "lite_agent", "CHARACTER_PROFILE_TEMPLATE"]
