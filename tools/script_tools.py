# Copyright (c) 2026 Short Drama Agent Project
# Licensed under the Apache License, Version 2.0

"""
短剧剧本相关的自定义工具
"""

import json
from typing import Dict, List, Any, Optional
from google.adk.tools import ToolContext


def generate_script_outline(
    topic: str,
    duration: int = 30,
    num_scenes: int = 3,
    style: str = "温馨治愈",
    tool_context: Optional[ToolContext] = None,
) -> Dict[str, Any]:
    """
    根据主题生成短剧剧本大纲

    这是一个辅助工具，用于生成结构化的剧本大纲。
    实际的剧本内容由 LLM 填充。

    Args:
        topic: 短剧的主题或故事概要
        duration: 短剧的目标时长（秒），默认30秒
        num_scenes: 场景数量，默认3个
        style: 视觉风格，如"温馨治愈"、"搞笑幽默"、"悬疑惊悚"等
        tool_context: VeADK 工具上下文

    Returns:
        包含剧本大纲结构的字典

    Example:
        >>> outline = generate_script_outline(
        ...     topic="一只小猫意外成为公司CEO",
        ...     duration=30,
        ...     num_scenes=3,
        ...     style="搞笑幽默"
        ... )
    """
    # 计算每个场景的建议时长
    scene_duration = duration // num_scenes

    outline = {
        "topic": topic,
        "total_duration": duration,
        "style": style,
        "scenes": [
            {
                "scene_id": i + 1,
                "suggested_duration": scene_duration,
                "visual_description": "",  # 由 LLM 填充
                "action_description": "",  # 由 LLM 填充
                "narration": "",  # 由 LLM 填充
            }
            for i in range(num_scenes)
        ],
        "instructions": {
            "image_generation": {
                "recommended_size": "2560x1440",  # 16:9 横屏
                "task_type": "text_to_single",
            },
            "video_generation": {
                "resolution": "720p",
                "aspect_ratio": "16:9",
                "duration_range": "3-10",
            },
        },
    }

    return outline


def parse_script_to_scenes(
    script_json: str,
    tool_context: Optional[ToolContext] = None,
) -> List[Dict[str, Any]]:
    """
    将 JSON 格式的剧本解析为场景列表

    Args:
        script_json: JSON 格式的剧本字符串
        tool_context: VeADK 工具上下文

    Returns:
        解析后的场景列表，每个场景包含生成所需的所有信息

    Example:
        >>> script = '''
        ... {
        ...     "title": "CEO猫咪",
        ...     "scenes": [
        ...         {"scene_id": 1, "visual_description": "...", "action_description": "..."}
        ...     ]
        ... }
        ... '''
        >>> scenes = parse_script_to_scenes(script)
    """
    try:
        # 尝试解析 JSON
        if isinstance(script_json, str):
            # 处理可能包含 markdown 代码块的情况
            if "```json" in script_json:
                start = script_json.find("```json") + 7
                end = script_json.find("```", start)
                script_json = script_json[start:end].strip()
            elif "```" in script_json:
                start = script_json.find("```") + 3
                end = script_json.find("```", start)
                script_json = script_json[start:end].strip()

            script_data = json.loads(script_json)
        else:
            script_data = script_json

        scenes = script_data.get("scenes", [])
        style = script_data.get("style", "默认风格")
        title = script_data.get("title", "未命名短剧")

        processed_scenes = []
        for scene in scenes:
            processed_scene = {
                "scene_id": scene.get("scene_id", len(processed_scenes) + 1),
                "duration": scene.get("duration", 5),
                "visual_description": scene.get("visual_description", ""),
                "action_description": scene.get("action_description", ""),
                "narration": scene.get("narration", ""),
                "style": style,
                "title": title,
                # 为图片生成准备的参数
                "image_params": {
                    "task_type": "text_to_single",
                    "prompt": scene.get("visual_description", ""),
                    "size": "2560x1440",
                },
                # 为视频生成准备的参数
                "video_params": {
                    "video_name": f"scene_{scene.get('scene_id', len(processed_scenes) + 1)}.mp4",
                    "prompt": f"{scene.get('action_description', '')} --rs 720p --rt 16:9 --dur {scene.get('duration', 5)}",
                    "first_frame": None,  # 将在图片生成后填充
                },
            }
            processed_scenes.append(processed_scene)

        return processed_scenes

    except json.JSONDecodeError as e:
        return [{"error": f"JSON 解析错误: {str(e)}", "raw_input": script_json}]
    except Exception as e:
        return [{"error": f"处理错误: {str(e)}", "raw_input": script_json}]


def format_image_prompt(
    visual_description: str,
    style: str = "高清写实",
    color_tone: str = "自然温暖",
    additional_details: str = "",
) -> str:
    """
    格式化图片生成提示词

    Args:
        visual_description: 场景的视觉描述
        style: 画面风格
        color_tone: 色调
        additional_details: 额外的细节描述

    Returns:
        格式化后的提示词
    """
    prompt_parts = [visual_description]

    if style:
        prompt_parts.append(f"风格：{style}")

    if color_tone:
        prompt_parts.append(f"色调：{color_tone}")

    if additional_details:
        prompt_parts.append(additional_details)

    prompt_parts.append("高质量，细节丰富，专业摄影")

    return "，".join(prompt_parts)


def format_video_prompt(
    action_description: str,
    duration: int = 5,
    resolution: str = "720p",
    aspect_ratio: str = "16:9",
    camera_fixed: bool = False,
) -> str:
    """
    格式化视频生成提示词

    Args:
        action_description: 动作描述
        duration: 视频时长（秒），范围 3-12
        resolution: 分辨率，如 "720p", "1080p"
        aspect_ratio: 宽高比，如 "16:9", "9:16", "1:1"
        camera_fixed: 是否锁定镜头

    Returns:
        格式化后的视频生成提示词
    """
    # 确保时长在有效范围内
    duration = max(3, min(12, duration))

    prompt = f"{action_description} --rs {resolution} --rt {aspect_ratio} --dur {duration}"

    if camera_fixed:
        prompt += " --cf true"

    return prompt
