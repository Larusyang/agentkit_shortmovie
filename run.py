#!/usr/bin/env python3
# Copyright (c) 2026 Short Drama Agent Project
# Licensed under the Apache License, Version 2.0

"""
短剧自动生成 Agent 运行入口

使用方法:
    python run.py                          # 交互模式
    python run.py "你的短剧主题"            # 直接生成
    python run.py --lite "你的短剧主题"     # 使用精简版（仅图片）
"""

import asyncio
import argparse
import json
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# 加载环境变量
env_path = Path(__file__).parent / ".env"
load_dotenv(env_path)


async def run_agent(topic: str, use_lite: bool = False, verbose: bool = False):
    """
    运行短剧生成 Agent

    Args:
        topic: 短剧主题
        use_lite: 是否使用精简版 Agent
        verbose: 是否显示详细日志
    """
    from veadk import Runner

    # 动态导入 Agent（避免在环境变量加载前导入）
    if use_lite:
        from agent import lite_agent as agent
        print("📽️  使用精简版 Agent（仅生成剧本和图片）")
    else:
        from agent import root_agent as agent
        print("🎬 使用完整版 Agent（生成剧本、图片和视频）")

    print(f"\n📝 短剧主题: {topic}")
    print("=" * 50)
    print("⏳ 开始生成短剧，请稍候...")
    print("   (图片生成约需 10-30 秒，视频生成约需 1-5 分钟)")
    print("=" * 50)

    # 创建 Runner
    runner = Runner(
        agent=agent,
        app_name="short_drama_app",
        user_id="drama_user",
    )

    # 运行 Agent
    result = await runner.run(
        messages=topic,
        session_id=f"drama-session-{os.urandom(4).hex()}",
    )

    print("\n" + "=" * 50)
    print("✅ 生成完成！")
    print("=" * 50)
    print(result)

    return result


async def interactive_mode():
    """
    交互模式：持续接收用户输入
    """
    print("\n" + "=" * 60)
    print("   🎬 短剧自动生成 Agent")
    print("   基于 VeADK 框架 + 火山引擎 AI 能力")
    print("=" * 60)
    print("\n欢迎使用短剧生成 Agent！")
    print("请输入短剧主题，例如：")
    print("  - 一只小猫意外成为公司CEO")
    print("  - 时间旅行者的咖啡店")
    print("  - 机器人学会了做饭")
    print("\n输入 'quit' 或 'exit' 退出程序")
    print("-" * 60)

    from veadk import Runner
    from agent import root_agent

    runner = Runner(
        agent=root_agent,
        app_name="short_drama_app",
        user_id="drama_user",
    )

    while True:
        try:
            topic = input("\n🎬 请输入短剧主题: ").strip()

            if not topic:
                print("⚠️  请输入有效的主题")
                continue

            if topic.lower() in ["quit", "exit", "q"]:
                print("\n👋 感谢使用，再见！")
                break

            print("\n⏳ 开始生成短剧...")
            print("   (这可能需要几分钟时间，请耐心等待)")

            result = await runner.run(
                messages=topic,
                session_id=f"drama-session-{os.urandom(4).hex()}",
            )

            print("\n" + "=" * 50)
            print("✅ 生成完成！")
            print("=" * 50)
            print(result)

        except KeyboardInterrupt:
            print("\n\n👋 用户中断，退出程序")
            break
        except json.JSONDecodeError as e:
            print(f"\n⚠️  JSON 解析错误: {e}")
            print("这通常是 LLM 返回的响应格式问题，请重试")
        except Exception as e:
            error_msg = str(e)
            print(f"\n❌ 发生错误: {error_msg}")
            
            # 提供更具体的错误提示
            if "Expecting ',' delimiter" in error_msg or "JSONDecodeError" in error_msg:
                print("💡 这是 LLM 响应的 JSON 格式错误，通常重试即可解决")
            elif "API" in error_msg or "key" in error_msg.lower():
                print("💡 请检查 API Key 配置")
            else:
                print("💡 请重试，如果持续出错请检查日志")


def check_environment():
    """
    检查必要的环境变量配置
    """
    required_vars = ["MODEL_AGENT_API_KEY"]
    optional_vars = ["MODEL_IMAGE_API_KEY", "MODEL_VIDEO_API_KEY"]

    missing_required = []
    missing_optional = []

    for var in required_vars:
        value = os.getenv(var)
        if not value or value.startswith("your_"):
            missing_required.append(var)

    for var in optional_vars:
        value = os.getenv(var)
        if not value or value.startswith("your_"):
            missing_optional.append(var)

    if missing_required:
        print("❌ 缺少必要的环境变量配置:")
        for var in missing_required:
            print(f"   - {var}")
        print("\n请在 .env 文件中配置您的火山引擎 API Key")
        print("获取地址: https://console.volcengine.com/ark/region:ark+cn-beijing/apiKey")
        return False

    if missing_optional:
        print("⚠️  以下可选环境变量未配置（将使用默认 API Key）:")
        for var in missing_optional:
            print(f"   - {var}")
        print()

    return True


def main():
    parser = argparse.ArgumentParser(
        description="短剧自动生成 Agent",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python run.py                              # 交互模式
  python run.py "小猫成为CEO的故事"           # 直接生成
  python run.py --lite "时间旅行的咖啡店"     # 使用精简版
        """,
    )

    parser.add_argument(
        "topic",
        nargs="?",
        default=None,
        help="短剧主题（如不提供则进入交互模式）",
    )

    parser.add_argument(
        "--lite",
        "-l",
        action="store_true",
        help="使用精简版 Agent（仅生成剧本和图片，不生成视频）",
    )

    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="显示详细日志",
    )

    args = parser.parse_args()

    # 检查环境配置
    if not check_environment():
        sys.exit(1)

    # 运行 Agent
    if args.topic:
        asyncio.run(run_agent(args.topic, use_lite=args.lite, verbose=args.verbose))
    else:
        asyncio.run(interactive_mode())


if __name__ == "__main__":
    main()
