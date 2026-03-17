#!/usr/bin/env python3
"""
Inject 360° Monoscopic Metadata into Video Files

Use this script to add proper 360° metadata to videos that were downloaded
without it, or to fix videos that show top-bottom split.
"""

import os
import sys
import subprocess
import logging
from pathlib import Path
from typing import Optional

# Fix Unicode encoding for Windows console
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'ignore')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'ignore')

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ==================== CONFIGURATION ====================
# Set to specific file path, or leave as "latest" to auto-detect most recent MP4
INPUT_VIDEO = "latest"  # Or set to full path like: r"C:\path\to\video.mp4"

# Directory to search for videos (used when INPUT_VIDEO is "latest")
VIDEO_DIR = r"C:\Users\DAS_3\Videos\360"
# =======================================================


def find_latest_video(directory: str) -> Optional[Path]:
    """Find the most recently modified MP4 file"""
    video_dir = Path(directory)

    if not video_dir.exists():
        logger.error(f"Directory not found: {directory}")
        return None

    mp4_files = list(video_dir.glob("*.mp4"))

    if not mp4_files:
        logger.error(f"No MP4 files found in: {directory}")
        return None

    # Get most recent file
    latest = max(mp4_files, key=lambda p: p.stat().st_mtime)
    return latest


def inject_360_metadata(video_path: Path, stereo_mode: str = "mono") -> bool:
    """
    Inject 360° metadata into a video file

    Args:
        video_path: Path to video file
        stereo_mode: Either "mono" (single view) or "top-bottom" (stereoscopic)

    Returns:
        True if successful, False otherwise
    """
    if not video_path.exists():
        logger.error(f"Video file not found: {video_path}")
        return False

    logger.info("="*70)
    logger.info("360° Metadata Injector")
    logger.info("="*70)
    logger.info(f"Input file: {video_path.name}")
    logger.info(f"Full path: {video_path}")
    logger.info(f"File size: {video_path.stat().st_size / 1024 / 1024:.2f} MB")
    logger.info(f"Stereo mode: {stereo_mode}")
    logger.info("="*70)

    # Check for ffmpeg
    try:
        subprocess.run(['ffmpeg', '-version'],
                      capture_output=True,
                      timeout=5,
                      check=True)
    except:
        logger.error("ERROR: ffmpeg not found or not working!")
        logger.error("Please ensure ffmpeg is installed and in your PATH")
        return False

    # Create temp file in same directory
    temp_path = video_path.parent / f"temp_360_{video_path.name}"

    logger.info("\nInjecting metadata...")
    logger.info("This preserves video quality (no re-encoding)")

    # Build ffmpeg command
    cmd = [
        'ffmpeg',
        '-i', str(video_path),
        '-c', 'copy',  # Copy codec - no re-encoding
        '-metadata:s:v:0', f'stereo_mode={stereo_mode}',
        '-metadata:s:v:0', 'spherical-video=true',
        '-movflags', '+faststart',
        '-y',  # Overwrite output
        str(temp_path)
    ]

    try:
        # Run ffmpeg
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout
        )

        if result.returncode == 0 and temp_path.exists():
            # Success - replace original with new file
            logger.info("Replacing original file with metadata-injected version...")

            # Delete original
            video_path.unlink()

            # Rename temp to original name
            temp_path.rename(video_path)

            logger.info("\n" + "="*70)
            logger.info("✓ SUCCESS: Metadata injected!")
            logger.info("="*70)
            logger.info(f"File: {video_path.name}")
            logger.info(f"Location: {video_path.parent}")
            logger.info("")
            logger.info(f"The video should now play as {stereo_mode} 360°")
            if stereo_mode == "mono":
                logger.info("(single panoramic view, not split top/bottom)")
            else:
                logger.info("(stereoscopic 3D with top-bottom split)")
            logger.info("="*70)
            return True
        else:
            logger.error("\n✗ FAILED: ffmpeg returned an error")
            if result.stderr:
                logger.error(f"Error details: {result.stderr}")

            # Clean up temp file if it exists
            if temp_path.exists():
                temp_path.unlink()

            return False

    except subprocess.TimeoutExpired:
        logger.error("\n✗ FAILED: Operation timed out (took more than 5 minutes)")
        if temp_path.exists():
            temp_path.unlink()
        return False
    except Exception as e:
        logger.error(f"\n✗ FAILED: {e}")
        if temp_path.exists():
            temp_path.unlink()
        return False


def main():
    """Main function"""
    logger.info("\n" + "="*70)
    logger.info("360° Video Metadata Injector")
    logger.info("="*70)
    logger.info("\nThis script adds proper 360° metadata to video files.")
    logger.info("It works by:")
    logger.info("  - Copying the video stream (no quality loss)")
    logger.info("  - Adding spherical-video metadata")
    logger.info("  - Setting stereo mode (mono for single view)")
    logger.info("="*70 + "\n")

    # Determine input file
    if INPUT_VIDEO.lower() == "latest":
        logger.info("Finding most recent video in output directory...")
        video_path = find_latest_video(VIDEO_DIR)
        if not video_path:
            logger.error("Could not find any video files")
            logger.error(f"Please check directory: {VIDEO_DIR}")
            sys.exit(1)
        logger.info(f"Found: {video_path.name}\n")
    else:
        video_path = Path(INPUT_VIDEO)
        if not video_path.exists():
            logger.error(f"Video file not found: {INPUT_VIDEO}")
            logger.error("Please check the path and try again")
            sys.exit(1)

    # Ask user for stereo mode
    print("What type of 360° video is this?")
    print("  1. Monoscopic (single view - most common)")
    print("  2. Stereoscopic (top-bottom split for VR)")
    print()

    while True:
        choice = input("Enter choice (1 or 2, or press Enter for 1): ").strip()

        if choice == "" or choice == "1":
            stereo_mode = "mono"
            break
        elif choice == "2":
            stereo_mode = "top-bottom"
            break
        else:
            print("Invalid choice. Please enter 1 or 2.")

    # Inject metadata
    success = inject_360_metadata(video_path, stereo_mode)

    if success:
        logger.info("\n✓ Metadata injection completed successfully!")
        logger.info("\nYou can now:")
        logger.info("  - Play the video in a 360° player (VLC, GoPro VR Player)")
        logger.info("  - Upload to YouTube (will auto-detect as 360°)")
        logger.info("  - View in VR headset")
        sys.exit(0)
    else:
        logger.error("\n✗ Metadata injection failed!")
        logger.error("\nTroubleshooting:")
        logger.error("  1. Ensure ffmpeg is installed and in PATH")
        logger.error("  2. Check that the video file isn't open in another program")
        logger.error("  3. Verify you have write permissions in the directory")
        sys.exit(1)


if __name__ == "__main__":
    main()
