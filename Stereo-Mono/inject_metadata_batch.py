#!/usr/bin/env python3
"""
Inject 360° Metadata - Batch Helper Script
Called by download_360.bat to inject metadata
Handles special characters in filenames properly
"""

import sys
import subprocess
from pathlib import Path

# Fix Unicode encoding for Windows console
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'ignore')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'ignore')

def inject_metadata(video_dir: str) -> bool:
    """Inject metadata into most recent video"""
    video_path = Path(video_dir)

    # Find most recent MP4
    mp4_files = list(video_path.glob("*.mp4"))
    if not mp4_files:
        print("ERROR: No MP4 files found")
        return False

    latest = max(mp4_files, key=lambda p: p.stat().st_mtime)

    print(f"Processing: {latest.name}")
    print()

    # Create temp file
    temp = latest.parent / "temp_360.mp4"

    # Run ffmpeg
    cmd = [
        'ffmpeg',
        '-i', str(latest),
        '-c', 'copy',
        '-metadata:s:v:0', 'stereo_mode=mono',
        '-metadata:s:v:0', 'spherical-video=true',
        '-movflags', '+faststart',
        '-y',
        str(temp)
    ]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)

        if result.returncode == 0 and temp.exists():
            # Success - replace original
            latest.unlink()
            temp.rename(latest)

            print()
            print("="*70)
            print("SUCCESS: 360 metadata injected!")
            print("="*70)
            print(f"File: {latest.name}")
            print(f"Location: {latest.parent}")
            print()
            print("The video should now play as monoscopic 360")
            print("(single view, not split top/bottom)")
            return True
        else:
            print()
            print("ERROR: ffmpeg failed")
            if result.stderr:
                print(result.stderr)
            if temp.exists():
                temp.unlink()
            return False

    except Exception as e:
        print(f"ERROR: {e}")
        if temp.exists():
            temp.unlink()
        return False

# ==================== CONFIGURATION ====================
# Default video directory (used when no command-line argument is provided)
DEFAULT_VIDEO_DIR = r"C:\Users\DAS_3\Videos\360"
# =======================================================

if __name__ == "__main__":
    video_dir = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_VIDEO_DIR
    success = inject_metadata(video_dir)
    sys.exit(0 if success else 1)
