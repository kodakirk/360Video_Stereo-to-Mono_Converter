#!/usr/bin/env python3
"""
YouTube 360° Video Format Lister
Lists all available formats for a YouTube video to help identify 360° streams
"""

import sys
import yt_dlp
from pathlib import Path

# ==================== CONFIGURATION ====================
# PASTE YOUR YOUTUBE VIDEO ID HERE:
YOUTUBE_VIDEO_ID = "2bpICIClAIg"  # Replace with your video ID
# =======================================================


def list_all_formats(youtube_id: str):
    """
    List all available formats for a YouTube video
    Helps identify which formats are 360° compatible
    """
    url = f'https://www.youtube.com/watch?v={youtube_id}'

    print("="*80)
    print(f"YouTube Video Format Analyzer")
    print(f"Video ID: {youtube_id}")
    print(f"URL: {url}")
    print("="*80)

    # Try multiple clients to get maximum format availability
    clients = [
        ('android', {'player_client': ['android'], 'player_skip': ['webpage']}),
        ('web', {'player_client': ['web'], 'player_skip': []}),
        ('ios', {'player_client': ['ios'], 'player_skip': ['webpage']}),
        ('tv_embedded', {'player_client': ['tv_embedded'], 'player_skip': ['webpage']}),
    ]

    all_formats = {}

    for client_name, client_config in clients:
        print(f"\n{'='*80}")
        print(f"Trying {client_name.upper()} client...")
        print('='*80)

        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extractor_args': {'youtube': client_config},
            # Cookies disabled - close Chrome first if you want to use cookies
            # 'cookiesfrombrowser': ('chrome',),
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)

                if info and 'formats' in info:
                    formats = info['formats']
                    video_formats = [f for f in formats if f.get('vcodec') != 'none']

                    print(f"\n[OK] Found {len(video_formats)} video formats from {client_name} client\n")

                    # Store unique formats by format_id
                    for fmt in video_formats:
                        fmt_id = fmt.get('format_id')
                        if fmt_id not in all_formats:
                            all_formats[fmt_id] = fmt

                    # Display formats grouped by quality
                    ultra_hd = [f for f in video_formats if f.get('height', 0) >= 2160]
                    quad_hd = [f for f in video_formats if 1440 <= f.get('height', 0) < 2160]
                    full_hd = [f for f in video_formats if 1080 <= f.get('height', 0) < 1440]
                    hd = [f for f in video_formats if 720 <= f.get('height', 0) < 1080]
                    sd = [f for f in video_formats if f.get('height', 0) < 720]

                    if ultra_hd:
                        print(f"  4K/8K (2160p+): {len(ultra_hd)} formats")
                        for fmt in ultra_hd:
                            print_format_details(fmt, is_360=True)

                    if quad_hd:
                        print(f"\n  2K/QHD (1440p): {len(quad_hd)} formats")
                        for fmt in quad_hd:
                            print_format_details(fmt, is_360=True)

                    if full_hd:
                        print(f"\n  Full HD (1080p): {len(full_hd)} formats")
                        for fmt in full_hd:
                            print_format_details(fmt, is_360=True)

                    if hd:
                        print(f"\n  HD (720p): {len(hd)} formats")
                        for fmt in hd:
                            print_format_details(fmt, is_360=True)

                    if sd:
                        print(f"\n  SD (<720p): {len(sd)} formats")
                        for fmt in sd:
                            print_format_details(fmt, is_360=False)

        except Exception as e:
            print(f"[ERROR] Error with {client_name} client: {e}")
            continue

    # Summary
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    print(f"Total unique video formats found: {len(all_formats)}")

    # Check for 360 deg indicators
    print("\n360 deg Video Analysis:")
    possible_360 = []
    for fmt_id, fmt in all_formats.items():
        width = fmt.get('width', 0)
        height = fmt.get('height', 0)

        # 360° videos are typically 2:1 aspect ratio (equirectangular)
        if width == height * 2:
            possible_360.append(fmt)

    if possible_360:
        print(f"[OK] Found {len(possible_360)} formats with 2:1 aspect ratio (likely 360 deg):")
        for fmt in sorted(possible_360, key=lambda x: x.get('height', 0), reverse=True):
            print_format_details(fmt, is_360=True, verbose=True)
    else:
        print("[WARN] No formats with 2:1 aspect ratio found")
        print("  This may not be a true 360 deg equirectangular video")

    # Best format recommendation
    print("\n" + "="*80)
    print("RECOMMENDED FORMATS FOR 360 DEG DOWNLOAD:")
    print("="*80)

    if possible_360:
        best_360 = max(possible_360, key=lambda x: x.get('height', 0))
        print(f"\nBest quality 360 deg format:")
        print_format_details(best_360, is_360=True, verbose=True)
        print(f"\nTo download this specific format, use:")
        print(f"  yt-dlp -f {best_360.get('format_id')} {url}")
    else:
        print("\n[WARN] No clear 360 deg formats detected")
        print("  The video may not support 360 deg playback or may be region-restricted")

    print("\n" + "="*80)


def print_format_details(fmt, is_360=False, verbose=False):
    """Print detailed format information"""
    fmt_id = fmt.get('format_id', '?')
    width = fmt.get('width', 0)
    height = fmt.get('height', 0)
    fps = fmt.get('fps', 'N/A')
    vcodec = fmt.get('vcodec', 'unknown')
    filesize = fmt.get('filesize', 0)
    tbr = fmt.get('tbr', 0)

    # Calculate aspect ratio
    aspect_ratio = f"{width}:{height}" if height > 0 else "unknown"
    if width == height * 2:
        aspect_ratio += " (2:1 equirectangular)"

    # Format size
    if filesize:
        size_mb = f"{filesize / 1024 / 1024:.1f}MB"
    else:
        size_mb = "unknown"

    # Format line
    indicator = "[360]" if is_360 else "     "
    bitrate = f"{tbr:.0f}kbps" if tbr else "unknown"

    if verbose:
        print(f"    {indicator} Format {fmt_id}:")
        print(f"       Resolution: {width}x{height} ({aspect_ratio})")
        print(f"       Codec: {vcodec} @ {fps}fps")
        print(f"       Bitrate: {bitrate}")
        print(f"       Size: {size_mb}")
    else:
        print(f"    {indicator} {fmt_id}: {width}x{height} @ {fps}fps, {vcodec}, {bitrate}, {size_mb}")


def main():
    """Main function"""
    print("\n" + "="*80)
    print("This tool analyzes all available formats for a YouTube video")
    print("to help you identify which formats support 360 deg playback")
    print("="*80 + "\n")

    list_all_formats(YOUTUBE_VIDEO_ID)


if __name__ == "__main__":
    main()
