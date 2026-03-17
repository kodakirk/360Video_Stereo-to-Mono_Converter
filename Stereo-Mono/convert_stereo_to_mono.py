#!/usr/bin/env python3
"""
Convert Stereoscopic 360° Video to Monoscopic

If you downloaded a 3D stereoscopic 360° video (top-bottom split),
this script will extract just the top half (one eye view) and create
a proper monoscopic 360° video.

Stereoscopic: Two 360° views stacked (top = left eye, bottom = right eye)
Monoscopic: Single 360° view (no split)
"""

import os
import sys
import subprocess
import logging
from pathlib import Path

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
# Path to the stereoscopic video file (change this to your video)
INPUT_VIDEO = r"C:\Users\DAS_3\Videos\360\YOUR_VIDEO_FILE.mp4"

# Output directory for the converted monoscopic video
OUTPUT_DIR = r"C:\Users\DAS_3\Videos\360"
# =======================================================


def convert_stereo_to_mono(input_file: str, output_dir: str) -> bool:
    """
    Convert stereoscopic top-bottom 360° video to monoscopic

    Args:
        input_file: Path to stereoscopic video
        output_dir: Directory to save monoscopic version

    Returns:
        True if successful, False otherwise
    """
    input_path = Path(input_file)

    if not input_path.exists():
        logger.error(f"Input file not found: {input_file}")
        return False

    # Create output filename
    output_path = Path(output_dir) / f"{input_path.stem}_monoscopic.mp4"

    logger.info("="*70)
    logger.info("Stereoscopic to Monoscopic 360° Converter")
    logger.info("="*70)
    logger.info(f"Input:  {input_file}")
    logger.info(f"Output: {output_path}")
    logger.info("="*70)

    # Get video dimensions first
    logger.info("\nAnalyzing video dimensions...")

    probe_cmd = [
        'ffprobe',
        '-v', 'error',
        '-select_streams', 'v:0',
        '-show_entries', 'stream=width,height',
        '-of', 'csv=s=x:p=0',
        str(input_path)
    ]

    try:
        result = subprocess.run(probe_cmd, capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            dimensions = result.stdout.strip().split('x')
            if len(dimensions) == 2:
                width = int(dimensions[0])
                height = int(dimensions[1])
                logger.info(f"Original dimensions: {width}x{height}")

                # Calculate monoscopic dimensions (crop top half)
                new_height = height // 2
                logger.info(f"Monoscopic dimensions: {width}x{new_height}")

                # Check if it looks stereoscopic (height should be ~2x width for stereo)
                aspect_ratio = width / height
                logger.info(f"Aspect ratio: {aspect_ratio:.2f}:1")

                if aspect_ratio < 1.5:
                    logger.warning("\n⚠ WARNING: This video may already be monoscopic!")
                    logger.warning(f"Aspect ratio is {aspect_ratio:.2f}:1 (expected ~1:1 for stereoscopic)")
                    logger.warning("Stereoscopic 360° videos are typically 1:1 aspect ratio")
                    logger.warning("Monoscopic 360° videos are typically 2:1 aspect ratio")

                    response = input("\nContinue anyway? (y/n): ")
                    if response.lower() != 'y':
                        logger.info("Conversion cancelled")
                        return False
            else:
                logger.error("Could not parse video dimensions")
                return False
        else:
            logger.warning("Could not determine video dimensions, proceeding anyway...")
            new_height = None
    except Exception as e:
        logger.warning(f"Error analyzing video: {e}")
        new_height = None

    # Convert: Crop to top half and inject monoscopic metadata
    logger.info("\nConverting stereoscopic to monoscopic...")
    logger.info("This will:")
    logger.info("  1. Crop to top half only (left eye view)")
    logger.info("  2. Inject monoscopic 360° metadata")
    logger.info("  3. No re-encoding (copy codec for speed)")
    logger.info("")

    # Build ffmpeg command
    if new_height:
        # Crop to top half
        ffmpeg_cmd = [
            'ffmpeg',
            '-i', str(input_path),
            '-vf', f'crop={width}:{new_height}:0:0',  # Crop top half
            '-c:v', 'libx264',  # Need to re-encode when cropping
            '-preset', 'fast',
            '-crf', '18',  # High quality
            '-c:a', 'copy',  # Copy audio without re-encoding
            '-metadata:s:v:0', 'stereo_mode=mono',
            '-metadata:s:v:0', 'spherical-video=true',
            '-movflags', '+faststart',
            '-y',
            str(output_path)
        ]
    else:
        # Just inject metadata without cropping
        ffmpeg_cmd = [
            'ffmpeg',
            '-i', str(input_path),
            '-c', 'copy',
            '-metadata:s:v:0', 'stereo_mode=mono',
            '-metadata:s:v:0', 'spherical-video=true',
            '-movflags', '+faststart',
            '-y',
            str(output_path)
        ]

    logger.info("Running ffmpeg conversion...")
    logger.info("This may take a few minutes depending on video size...")

    try:
        result = subprocess.run(
            ffmpeg_cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=600  # 10 minute timeout
        )

        if result.returncode == 0 and output_path.exists():
            file_size = output_path.stat().st_size / 1024 / 1024
            logger.info("\n" + "="*70)
            logger.info("✓ CONVERSION SUCCESSFUL!")
            logger.info("="*70)
            logger.info(f"Output file: {output_path}")
            logger.info(f"File size: {file_size:.2f} MB")
            logger.info("\nThe video should now play as monoscopic 360°")
            logger.info("(single view, not split top/bottom)")
            logger.info("="*70)
            return True
        else:
            logger.error("\n✗ CONVERSION FAILED!")
            logger.error(f"ffmpeg error: {result.stderr}")
            return False

    except subprocess.TimeoutExpired:
        logger.error("\n✗ Conversion timed out (took more than 10 minutes)")
        return False
    except Exception as e:
        logger.error(f"\n✗ Conversion error: {e}")
        return False


def main():
    """Main function"""
    logger.info("\n" + "="*70)
    logger.info("Stereoscopic to Monoscopic 360° Video Converter")
    logger.info("="*70)
    logger.info("\nThis script converts 3D stereoscopic (top-bottom split)")
    logger.info("360° videos to monoscopic (single view) 360° videos.")
    logger.info("")
    logger.info("It will:")
    logger.info("  - Extract the top half of the video (left eye view)")
    logger.info("  - Create a proper 2:1 aspect ratio 360° video")
    logger.info("  - Inject correct monoscopic metadata")
    logger.info("="*70 + "\n")

    # Check if input file is set
    if "YOUR_VIDEO_FILE" in INPUT_VIDEO:
        logger.error("ERROR: Please edit this script first!")
        logger.error("Set INPUT_VIDEO in the CONFIGURATION section at the top of this file")
        logger.error("\nExample:")
        logger.error('  INPUT_VIDEO = r"C:\\Your\\Path\\video_file.mp4"')
        sys.exit(1)

    # Check ffmpeg
    try:
        subprocess.run(['ffmpeg', '-version'], capture_output=True, timeout=5)
    except:
        logger.error("ERROR: ffmpeg not found!")
        logger.error("Please install ffmpeg first")
        sys.exit(1)

    # Convert
    success = convert_stereo_to_mono(INPUT_VIDEO, OUTPUT_DIR)

    if success:
        logger.info("\n✓ Conversion completed successfully!")
        sys.exit(0)
    else:
        logger.error("\n✗ Conversion failed!")
        sys.exit(1)


if __name__ == "__main__":
    main()
