# Copyright (c) 2026 Short Drama Agent Project
# Licensed under the Apache License, Version 2.0

"""
Tools 模块初始化
"""

from .script_tools import generate_script_outline, parse_script_to_scenes
from .video_tools import (
    stitch_videos,
    check_stitch_result,
    get_available_transitions,
    stitch_videos_local,
)

# 尝试导入本地视频拼接器（需要 moviepy）
try:
    from .video_stitcher import stitch_from_urls, stitch_videos_moviepy
    LOCAL_STITCHER_AVAILABLE = True
except ImportError:
    LOCAL_STITCHER_AVAILABLE = False
    stitch_from_urls = None
    stitch_videos_moviepy = None

__all__ = [
    "generate_script_outline",
    "parse_script_to_scenes",
    "stitch_videos",
    "check_stitch_result",
    "get_available_transitions",
    "stitch_videos_local",
    "stitch_from_urls",
    "stitch_videos_moviepy",
    "LOCAL_STITCHER_AVAILABLE",
]
