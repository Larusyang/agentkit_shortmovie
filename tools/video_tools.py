# Copyright (c) 2026 Short Drama Agent Project
# Licensed under the Apache License, Version 2.0

"""
视频处理工具

包含视频拼接、合成等功能，集成火山引擎视频编辑 MCP 服务。
"""

import os
import asyncio
from typing import Dict, List, Optional, Any
from google.adk.tools import ToolContext

# 默认转场效果ID
DEFAULT_TRANSITIONS = {
    "fade": "1182358",      # 泛开（淡入淡出）
    "alternate": "1182359",  # 交替出场
    "rotate": "1182360",    # 旋转放大
    "hexagon": "1182365",   # 六角形
    "glitch": "1182367",    # 故障转换
    "flying": "1182368",    # 飞眼
    "dream": "1182369",     # 梦幻放大
    "door": "1182370",      # 开门展现
    "cube": "1182373",      # 立方转换
    "lens": "1182374",      # 透镜变换
    "sunset": "1182375",    # 晚霞转场
    "circle": "1182378",    # 圆形交替
}

# 从环境变量获取默认点播空间名称
DEFAULT_VOD_SPACE_NAME = os.getenv("VOD_SPACE_NAME", "")


async def stitch_videos(
    video_urls: List[str],
    space_name: Optional[str] = None,
    transition_type: str = "fade",
    tool_context: Optional[ToolContext] = None,
) -> Dict[str, Any]:
    """
    将多个视频片段拼接成一个完整视频

    使用火山引擎 MCP 视频编辑服务进行视频拼接。

    Args:
        video_urls: 视频URL列表，按顺序拼接。支持以下格式：
            - http/https URL
            - vid://视频ID
        space_name: 火山引擎点播空间名称，合成后的视频将上传到此空间
        transition_type: 转场效果类型，可选值：
            - "fade": 淡入淡出（默认）
            - "alternate": 交替出场
            - "rotate": 旋转放大
            - "none": 无转场
        tool_context: VeADK 工具上下文

    Returns:
        包含任务信息的字典:
        {
            "status": "submitted" | "success" | "error",
            "task_id": "任务ID，用于查询结果",
            "message": "状态说明",
            "final_video_url": "最终视频URL（仅当 status=success 时）"
        }

    Example:
        >>> result = await stitch_videos(
        ...     video_urls=[
        ...         "https://example.com/scene1.mp4",
        ...         "https://example.com/scene2.mp4",
        ...         "https://example.com/scene3.mp4",
        ...     ],
        ...     space_name="my-vod-space",
        ...     transition_type="fade"
        ... )
    """
    if not video_urls or len(video_urls) < 2:
        return {
            "status": "error",
            "message": "至少需要2个视频才能进行拼接",
            "video_urls": video_urls,
        }

    # 使用环境变量中的默认值
    if not space_name:
        space_name = DEFAULT_VOD_SPACE_NAME

    if not space_name:
        return {
            "status": "error",
            "message": "必须提供 space_name（点播空间名称），请在 .env 文件中设置 VOD_SPACE_NAME 或在调用时传入",
        }

    # 格式化视频URL
    formatted_urls = []
    for url in video_urls:
        if url.startswith("http://") or url.startswith("https://"):
            formatted_urls.append(url)
        elif url.startswith("vid://"):
            formatted_urls.append(url)
        else:
            # 假设是 vid，添加前缀
            formatted_urls.append(f"vid://{url}")

    # 获取转场效果
    transitions = []
    if transition_type and transition_type != "none":
        transition_id = DEFAULT_TRANSITIONS.get(transition_type, DEFAULT_TRANSITIONS["fade"])
        transitions = [transition_id]

    try:
        # 尝试调用 MCP 视频拼接服务
        from veadk.tools.mcp_tool.mcp_tool import call_mcp_tool

        result = await call_mcp_tool(
            tool_name="audio_video_stitching",
            arguments={
                "type": "video",
                "SpaceName": space_name,
                "videos": formatted_urls,
                "transitions": transitions if transitions else None,
            },
        )

        if result.get("StatusCode") == 0:
            return {
                "status": "submitted",
                "task_id": result.get("VCreativeId"),
                "message": f"视频拼接任务已提交，共 {len(video_urls)} 个视频片段",
                "space_name": space_name,
            }
        else:
            return {
                "status": "error",
                "message": result.get("StatusMessage", "未知错误"),
                "raw_result": result,
            }

    except ImportError:
        # MCP 工具不可用，尝试使用本地 MoviePy 拼接
        try:
            from .video_stitcher import stitch_from_urls
            
            # 使用本地拼接（同步调用，包装为异步）
            output_path = f"final_drama_{hash(tuple(video_urls)) % 10000}.mp4"
            
            return {
                "status": "local_processing",
                "message": "MCP 服务不可用，将使用本地 MoviePy 进行视频拼接",
                "video_urls": video_urls,
                "local_stitcher_available": True,
                "usage": f"请运行: python -m tools.video_stitcher {' '.join(video_urls)} -o {output_path}",
            }
        except ImportError:
            concat_list = "|".join(video_urls)
            return {
                "status": "manual_required",
                "message": "MCP 服务和本地 MoviePy 均不可用，请手动合成视频",
                "video_urls": video_urls,
                "local_stitcher_available": False,
                "suggested_steps": [
                    "1. 安装依赖: pip install moviepy requests",
                    f"2. 运行: python tools/video_stitcher.py {' '.join(video_urls[:2])} ... -o output.mp4",
                ],
            }
    except Exception as e:
        return {
            "status": "error",
            "message": f"视频拼接失败: {str(e)}",
            "video_urls": video_urls,
        }


async def check_stitch_result(
    task_id: str,
    space_name: str,
    tool_context: Optional[ToolContext] = None,
) -> Dict[str, Any]:
    """
    查询视频拼接任务的执行结果

    Args:
        task_id: stitch_videos 返回的任务ID
        space_name: 点播空间名称
        tool_context: VeADK 工具上下文

    Returns:
        {
            "status": "running" | "success" | "failed",
            "video_url": "最终视频URL（成功时）",
            "duration": "视频时长（秒）",
            "message": "状态信息"
        }
    """
    try:
        from veadk.tools.mcp_tool.mcp_tool import call_mcp_tool

        result = await call_mcp_tool(
            tool_name="get_v_creative_task_result",
            arguments={
                "VCreativeId": task_id,
                "SpaceName": space_name,
            },
        )

        status = result.get("Status", "unknown")

        if status == "success":
            output = result.get("OutputJson", {})
            return {
                "status": "success",
                "video_url": output.get("url"),
                "vid": output.get("vid"),
                "duration": output.get("duration"),
                "resolution": output.get("resolution"),
                "message": "视频拼接完成！",
            }
        elif status == "running":
            return {
                "status": "running",
                "message": "视频拼接进行中，请稍后再查询...",
            }
        else:
            return {
                "status": "failed",
                "message": f"视频拼接失败: {status}",
                "raw_result": result,
            }

    except Exception as e:
        return {
            "status": "error",
            "message": f"查询失败: {str(e)}",
        }


def get_available_transitions() -> Dict[str, str]:
    """
    获取可用的转场效果列表

    Returns:
        转场效果名称到ID的映射字典
    """
    return DEFAULT_TRANSITIONS.copy()


def stitch_videos_local(
    video_urls: List[str],
    output_filename: str = "final_drama.mp4",
    output_dir: Optional[str] = None,
    transition_duration: float = 0.5,
    add_fade: bool = True,
    tool_context: Optional[ToolContext] = None,
) -> Dict[str, Any]:
    """
    本地视频拼接工具 - 自动下载视频并使用 MoviePy 拼接

    此工具会：
    1. 从 URL 下载所有视频片段到本地临时目录
    2. 使用 MoviePy 将视频拼接成一个完整视频
    3. 支持添加淡入淡出转场效果
    4. 返回最终视频的本地文件路径

    Args:
        video_urls: 视频 URL 列表，按顺序拼接
        output_filename: 输出文件名（默认: final_drama.mp4）
        output_dir: 输出目录，默认使用当前工作目录
        transition_duration: 转场时长（秒），默认 0.5
        add_fade: 是否添加淡入淡出效果，默认 True
        tool_context: VeADK 工具上下文

    Returns:
        包含结果的字典:
        {
            "status": "success" | "error",
            "output_path": "视频文件的绝对路径",
            "duration": "视频总时长（秒）",
            "file_size_mb": "文件大小（MB）",
            "message": "状态信息"
        }

    Example:
        >>> result = stitch_videos_local(
        ...     video_urls=[
        ...         "https://example.com/scene1.mp4",
        ...         "https://example.com/scene2.mp4",
        ...         "https://example.com/scene3.mp4",
        ...     ],
        ...     output_filename="my_drama.mp4"
        ... )
    """
    # 验证输入
    if not video_urls or len(video_urls) < 2:
        return {
            "status": "error",
            "message": "至少需要2个视频才能进行拼接",
            "video_urls": video_urls,
        }

    # 设置输出路径
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, output_filename)
    else:
        output_path = output_filename

    # 尝试使用本地 MoviePy 拼接器
    try:
        from .video_stitcher import process_videos, check_dependencies
        
        # 检查依赖
        ok, msg = check_dependencies()
        if not ok:
            return {
                "status": "error",
                "message": f"依赖检查失败: {msg}",
                "suggestion": "请安装 moviepy: pip install moviepy requests",
            }

        print(f"\n🎬 开始本地视频拼接...")
        print(f"   输入视频数量: {len(video_urls)}")
        print(f"   输出文件: {output_path}")
        
        # 调用本地拼接函数
        result_path = process_videos(
            video_sources=video_urls,
            output_path=output_path,
            transition_duration=transition_duration,
            add_fade=add_fade,
            keep_downloads=False,  # 自动清理下载的临时文件
        )

        # 获取文件信息
        abs_path = os.path.abspath(result_path)
        file_size_mb = os.path.getsize(abs_path) / 1024 / 1024

        return {
            "status": "success",
            "output_path": abs_path,
            "file_size_mb": round(file_size_mb, 2),
            "message": f"✅ 视频拼接完成！输出文件: {abs_path}",
            "video_count": len(video_urls),
        }

    except ImportError as e:
        return {
            "status": "error",
            "message": f"MoviePy 未安装或导入失败: {str(e)}",
            "suggestion": "请安装 moviepy: pip install moviepy requests",
            "video_urls": video_urls,
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"视频拼接失败: {str(e)}",
            "video_urls": video_urls,
        }

