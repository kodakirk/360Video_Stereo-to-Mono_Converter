#!/usr/bin/env python3
"""
Auto-convert latest stereoscopic video to monoscopic
"""

import sys
import subprocess
from pathlib import Path

# Fix Unicode encoding for Windows console
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'ignore')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'ignore')

# ==================== CONFIGURATION ====================
# Directory containing your 360° video files
VIDEO_DIR = Path(r"C:\Users\DAS_3\Videos\360")
# =======================================================

def convert_stereo_to_mono():
    """Find latest video and convert from stereo to mono"""

    # Find all MP4 files
    mp4_files = list(VIDEO_DIR.glob("*.mp4"))

    if not mp4_files:
        print(f"ERROR: No MP4 files found in {VIDEO_DIR}")
        return False

    # Get most recent
    latest = max(mp4_files, key=lambda p: p.stat().st_mtime)

    print("="*70)
    print("Stereoscopic to Monoscopic Converter")
    print("="*70)
    print(f"Input: {latest.name}")
    print(f"Size: {latest.stat().st_size / 1024 / 1024:.2f} MB")
    print("="*70)
    print()

    # Get video dimensions
    print("Analyzing video dimensions...")
    probe_cmd = [
        'ffprobe',
        '-v', 'error',
        '-select_streams', 'v:0',
        '-show_entries', 'stream=width,height',
        '-of', 'csv=s=x:p=0',
        str(latest)
    ]

    try:
        result = subprocess.run(probe_cmd, capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            dimensions = result.stdout.strip().split('x')
            width = int(dimensions[0])
            height = int(dimensions[1])

            print(f"Original: {width}x{height}")

            # Calculate new height (crop to top half)
            new_height = height // 2
            print(f"Monoscopic: {width}x{new_height}")
            print()

            aspect_ratio = width / height
            print(f"Aspect ratio: {aspect_ratio:.2f}:1")

            if aspect_ratio > 1.5:
                print("⚠ WARNING: This video may already be monoscopic (2:1 ratio)")
                print("Aspect ratio suggests it's NOT stereoscopic")
                response = input("\nContinue anyway? (y/n): ")
                if response.lower() != 'y':
                    print("Cancelled")
                    return False
            else:
                print("✓ Looks like stereoscopic (1:1 ratio)")

            print()
        else:
            print("Could not determine dimensions, proceeding anyway...")
            width = None
            height = None
            new_height = None
    except Exception as e:
        print(f"Error analyzing: {e}")
        width = None
        height = None
        new_height = None

    # Create output filename
    output = latest.parent / f"{latest.stem}_monoscopic.mp4"

    print(f"Output: {output.name}")
    print()
    print("Converting...")
    print("This will:")
    print("  1. Crop to top half only (left eye view)")
    print("  2. Create proper 2:1 aspect ratio")
    print("  3. Inject monoscopic metadata")
    print()

    if width and height and new_height:
        # Crop to top half
        ffmpeg_cmd = [
            'ffmpeg',
            '-i', str(latest),
            '-vf', f'crop={width}:{new_height}:0:0',
            '-c:v', 'libx264',
            '-preset', 'fast',
            '-crf', '18',
            '-c:a', 'copy',
            '-metadata:s:v:0', 'stereo_mode=mono',
            '-metadata:s:v:0', 'spherical-video=true',
            '-movflags', '+faststart',
            '-y',
            str(output)
        ]
    else:
        # Just inject metadata
        print("⚠ Cannot crop - will only inject metadata")
        ffmpeg_cmd = [
            'ffmpeg',
            '-i', str(latest),
            '-c', 'copy',
            '-metadata:s:v:0', 'stereo_mode=mono',
            '-metadata:s:v:0', 'spherical-video=true',
            '-movflags', '+faststart',
            '-y',
            str(output)
        ]

    print("Running ffmpeg... (this may take a few minutes)")
    print()

    try:
        result = subprocess.run(
            ffmpeg_cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=600
        )

        if result.returncode == 0 and output.exists():
            size_mb = output.stat().st_size / 1024 / 1024
            print()
            print("="*70)
            print("✓ CONVERSION SUCCESSFUL!")
            print("="*70)
            print(f"Output: {output}")
            print(f"Size: {size_mb:.2f} MB")
            print()
            print("The new video should now play as monoscopic 360°")
            print("(single panoramic view, not split top/bottom)")
            print("="*70)
            return True
        else:
            print()
            print("✗ CONVERSION FAILED!")
            print(f"Error: {result.stderr}")
            return False

    except subprocess.TimeoutExpired:
        print("✗ Conversion timed out (took more than 10 minutes)")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

if __name__ == "__main__":
    success = convert_stereo_to_mono()
    sys.exit(0 if success else 1)
