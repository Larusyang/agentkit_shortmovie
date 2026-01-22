# Copyright (c) 2026 Short Drama Agent Project
# Licensed under the Apache License, Version 2.0

"""
短剧自动生成 Agent 项目

使用 VeADK 框架构建的 AI Agent，能够根据用户输入的主题自动生成短剧内容，
包括剧本、分镜图片和视频片段。
"""

from .agent import root_agent

__all__ = ["root_agent"]
