#!/usr/bin/env python3
# Copyright (c) 2026 Short Drama Agent Project
# Licensed under the Apache License, Version 2.0

"""
本地视频拼接工具（MoviePy 版）

功能：
1. 从 URL 下载视频到本地
2. 使用 MoviePy 拼接多个视频
3. 支持添加转场效果（淡入淡出）
4. 输出最终合成视频

依赖安装：
    pip install moviepy requests

使用方法：
    python video_stitcher.py video1.mp4 video2.mp4 video3.mp4 -o output.mp4
    python video_stitcher.py "https://..." "https://..." -o output.mp4
    python video_stitcher.py --help
"""

import os
import sys
import argparse
import tempfile
import requests
from pathlib import Path
from typing import List, Optional, Tuple
from urllib.parse import urlparse

# 尝试导入 moviepy (支持 v1.x 和 v2.x)
MOVIEPY_AVAILABLE = False
MOVIEPY_VERSION = 0
VideoFileClip = None
concatenate_videoclips = None

try:
    # MoviePy 2.x
    from moviepy import VideoFileClip, concatenate_videoclips
    from moviepy.video.fx.FadeIn import FadeIn
    from moviepy.video.fx.FadeOut import FadeOut
    MOVIEPY_AVAILABLE = True
    MOVIEPY_VERSION = 2
except ImportError:
    try:
        # MoviePy 1.x
        from moviepy.editor import VideoFileClip, concatenate_videoclips
        MOVIEPY_AVAILABLE = True
        MOVIEPY_VERSION = 1
    except ImportError:
        pass


def apply_fade(clip, fade_type: str, duration: float):
    """
    应用淡入淡出效果，兼容 MoviePy 1.x 和 2.x
    
    Args:
        clip: VideoFileClip 对象
        fade_type: "in" 或 "out"
        duration: 效果持续时间（秒）
    """
    if MOVIEPY_VERSION == 2:
        # MoviePy 2.x 使用 with_effects
        if fade_type == "in":
            return clip.with_effects([FadeIn(duration)])
        else:
            return clip.with_effects([FadeOut(duration)])
    else:
        # MoviePy 1.x 使用 fx 方法
        from moviepy.video.fx import fadein, fadeout
        if fade_type == "in":
            return fadein.fadein(clip, duration)
        else:
            return fadeout.fadeout(clip, duration)
    return clip


def check_dependencies() -> Tuple[bool, str]:
    """检查依赖是否安装"""
    if not MOVIEPY_AVAILABLE:
        return False, "moviepy 未安装，请运行: pip install moviepy"
    return True, "OK"


def download_video(url: str, output_dir: str, filename: Optional[str] = None) -> str:
    """
    从 URL 下载视频到本地
    
    Args:
        url: 视频 URL
        output_dir: 输出目录
        filename: 可选的文件名，如不提供则从 URL 提取
    
    Returns:
        下载后的本地文件路径
    """
    if not filename:
        parsed = urlparse(url)
        filename = os.path.basename(parsed.path) or f"video_{hash(url) % 10000}.mp4"
    
    output_path = os.path.join(output_dir, filename)
    
    print(f"📥 下载视频: {url[:80]}...")
    
    try:
        response = requests.get(url, stream=True, timeout=300)
        response.raise_for_status()
    except requests.RequestException as e:
        raise RuntimeError(f"下载失败: {e}")
    
    total_size = int(response.headers.get('content-length', 0))
    downloaded = 0
    
    with open(output_path, 'wb') as f:
        for chunk in response.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)
                downloaded += len(chunk)
                if total_size > 0:
                    progress = downloaded / total_size * 100
                    print(f"\r   进度: {progress:.1f}%", end="", flush=True)
    
    print(f"\n   ✅ 已保存到: {output_path}")
    return output_path


def stitch_videos_moviepy(
    video_paths: List[str],
    output_path: str,
    transition_duration: float = 0.5,
    add_fade: bool = True,
    fps: Optional[int] = None,
    codec: str = "libx264",
    audio_codec: str = "aac",
) -> str:
    """
    使用 MoviePy 拼接多个视频
    
    Args:
        video_paths: 视频文件路径列表
        output_path: 输出文件路径
        transition_duration: 转场时长（秒）
        add_fade: 是否添加淡入淡出效果
        fps: 输出帧率（默认使用第一个视频的帧率）
        codec: 视频编码器
        audio_codec: 音频编码器
    
    Returns:
        输出文件路径
    """
    if not MOVIEPY_AVAILABLE:
        raise ImportError("moviepy 未安装，请运行: pip install moviepy")
    
    print(f"\n🎬 开始拼接 {len(video_paths)} 个视频...")
    
    clips = []
    for i, path in enumerate(video_paths):
        print(f"   加载视频 {i+1}/{len(video_paths)}: {os.path.basename(path)}")
        
        try:
            clip = VideoFileClip(path)
        except Exception as e:
            raise RuntimeError(f"无法加载视频 {path}: {e}")
        
        # 添加淡入淡出效果
        if add_fade and transition_duration > 0:
            # 确保转场时长不超过视频时长的一半
            safe_duration = min(transition_duration, clip.duration / 2)
            
            # 第一个视频只加淡入
            if i == 0:
                clip = apply_fade(clip, "in", safe_duration)
            # 最后一个视频只加淡出
            elif i == len(video_paths) - 1:
                clip = apply_fade(clip, "out", safe_duration)
            # 中间的视频加淡入淡出
            else:
                clip = apply_fade(clip, "in", safe_duration)
                clip = apply_fade(clip, "out", safe_duration)
        
        clips.append(clip)
    
    print("\n🔗 合并视频片段...")
    
    try:
        final_clip = concatenate_videoclips(clips, method="compose")
    except Exception as e:
        # 清理已加载的 clips
        for clip in clips:
            try:
                clip.close()
            except:
                pass
        raise RuntimeError(f"合并视频失败: {e}")
    
    print(f"💾 导出最终视频: {output_path}")
    print("   (这可能需要几分钟，请耐心等待...)")
    
    # 获取输出帧率
    output_fps = fps if fps else clips[0].fps
    
    try:
        final_clip.write_videofile(
            output_path,
            fps=output_fps,
            codec=codec,
            audio_codec=audio_codec,
            temp_audiofile=tempfile.mktemp(suffix=".m4a"),
            remove_temp=True,
            logger="bar",  # 显示进度条
        )
    except Exception as e:
        raise RuntimeError(f"导出视频失败: {e}")
    finally:
        # 清理
        for clip in clips:
            try:
                clip.close()
            except:
                pass
        try:
            final_clip.close()
        except:
            pass
    
    file_size = os.path.getsize(output_path) / 1024 / 1024
    
    print(f"\n✅ 视频拼接完成！")
    print(f"   输出文件: {output_path}")
    print(f"   视频时长: {final_clip.duration:.2f} 秒")
    print(f"   文件大小: {file_size:.2f} MB")
    
    return output_path


def process_videos(
    video_sources: List[str],
    output_path: str,
    download_dir: Optional[str] = None,
    transition_duration: float = 0.5,
    add_fade: bool = True,
    keep_downloads: bool = False,
    fps: Optional[int] = None,
) -> str:
    """
    处理视频列表：下载（如果是 URL）并拼接
    
    Args:
        video_sources: 视频源列表（本地路径或 URL）
        output_path: 输出文件路径
        download_dir: 下载目录（默认使用临时目录）
        transition_duration: 转场时长
        add_fade: 是否添加淡入淡出效果
        keep_downloads: 是否保留下载的文件
        fps: 输出帧率
    
    Returns:
        输出文件路径
    """
    # 创建下载目录
    if download_dir:
        os.makedirs(download_dir, exist_ok=True)
        temp_dir = None
    else:
        temp_dir = tempfile.mkdtemp(prefix="video_stitch_")
        download_dir = temp_dir
    
    print(f"📁 工作目录: {download_dir}")
    
    try:
        local_paths = []
        
        for i, source in enumerate(video_sources):
            if source.startswith("http://") or source.startswith("https://"):
                # 下载视频
                filename = f"scene_{i+1}.mp4"
                local_path = download_video(source, download_dir, filename)
            else:
                # 本地文件
                if not os.path.exists(source):
                    raise FileNotFoundError(f"文件不存在: {source}")
                local_path = source
            
            local_paths.append(local_path)
        
        # 拼接视频
        result = stitch_videos_moviepy(
            local_paths,
            output_path,
            transition_duration=transition_duration,
            add_fade=add_fade,
            fps=fps,
        )
        
        return result
    
    finally:
        # 清理临时目录
        if temp_dir and not keep_downloads:
            import shutil
            try:
                shutil.rmtree(temp_dir)
                print(f"🗑️  已清理临时文件")
            except Exception as e:
                print(f"⚠️  清理临时文件失败: {e}")


def stitch_from_urls(
    urls: List[str],
    output_path: str = "final_output.mp4",
    transition_duration: float = 0.5,
    add_fade: bool = True,
) -> str:
    """
    便捷函数：从 URL 列表直接拼接视频
    
    可以在 Agent 中直接调用此函数。
    
    Args:
        urls: 视频 URL 列表
        output_path: 输出文件路径
        transition_duration: 转场时长（秒）
        add_fade: 是否添加淡入淡出
    
    Returns:
        输出文件的绝对路径
    
    Example:
        >>> result = stitch_from_urls([
        ...     "https://example.com/scene1.mp4",
        ...     "https://example.com/scene2.mp4",
        ... ])
        >>> print(result)  # 输出文件路径
    """
    ok, msg = check_dependencies()
    if not ok:
        raise ImportError(msg)
    
    return process_videos(
        video_sources=urls,
        output_path=output_path,
        transition_duration=transition_duration,
        add_fade=add_fade,
    )


def main():
    parser = argparse.ArgumentParser(
        description="本地视频拼接工具（MoviePy 版）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 拼接本地视频
  python video_stitcher.py scene_1.mp4 scene_2.mp4 scene_3.mp4 -o final.mp4
  
  # 从 URL 下载并拼接
  python video_stitcher.py \\
    "https://example.com/scene1.mp4" \\
    "https://example.com/scene2.mp4" \\
    -o final.mp4
  
  # 自定义转场时长
  python video_stitcher.py video1.mp4 video2.mp4 -o out.mp4 -t 1.0
  
  # 不添加转场效果
  python video_stitcher.py video1.mp4 video2.mp4 -o out.mp4 --no-fade
  
  # 保留下载的临时文件
  python video_stitcher.py "https://..." "https://..." -o out.mp4 --keep
        """,
    )
    
    parser.add_argument(
        "videos",
        nargs="+",
        help="视频文件路径或 URL（至少2个）",
    )
    
    parser.add_argument(
        "-o", "--output",
        default="output.mp4",
        help="输出文件路径（默认: output.mp4）",
    )
    
    parser.add_argument(
        "-t", "--transition",
        type=float,
        default=0.5,
        help="转场时长，单位秒（默认: 0.5）",
    )
    
    parser.add_argument(
        "--no-fade",
        action="store_true",
        help="不添加淡入淡出效果",
    )
    
    parser.add_argument(
        "-d", "--download-dir",
        help="下载目录（默认使用临时目录）",
    )
    
    parser.add_argument(
        "--keep",
        action="store_true",
        help="保留下载的临时文件",
    )
    
    parser.add_argument(
        "--fps",
        type=int,
        help="输出帧率（默认使用第一个视频的帧率）",
    )
    
    args = parser.parse_args()
    
    # 检查依赖
    ok, msg = check_dependencies()
    if not ok:
        print(f"❌ {msg}")
        sys.exit(1)
    
    if len(args.videos) < 2:
        print("❌ 至少需要2个视频才能拼接")
        sys.exit(1)
    
    print("=" * 60)
    print("   🎬 视频拼接工具 (MoviePy)")
    print("=" * 60)
    
    try:
        result = process_videos(
            video_sources=args.videos,
            output_path=args.output,
            download_dir=args.download_dir,
            transition_duration=args.transition,
            add_fade=not args.no_fade,
            keep_downloads=args.keep,
            fps=args.fps,
        )
        print(f"\n🎉 成功！输出文件: {os.path.abspath(result)}")
    except KeyboardInterrupt:
        print("\n\n⚠️  用户取消操作")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
