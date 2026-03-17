#!/usr/bin/env python3
"""
YouTube 360° Video Downloader with Authentication
Uses browser cookies to bypass restrictions
IMPORTANT: Close Chrome completely before running this script!
"""

import os
import sys
import json
import logging
from pathlib import Path
from typing import Dict, Optional, Tuple
import yt_dlp
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ==================== CONFIGURATION ====================
# PASTE YOUR YOUTUBE VIDEO ID HERE:
YOUTUBE_VIDEO_ID = "sJxiPiAaB4k"  # Replace with your video ID

# Output directory for downloaded videos (change this to your preferred location)
OUTPUT_DIR = r"C:\Users\DAS_3\Videos\360"

# AUTHENTICATION METHOD
# Options: 'chrome', 'firefox', 'edge', 'cookiefile', 'none'
# 'cookiefile' = use youtube_cookies.txt file (avoids DPAPI errors)
BROWSER_FOR_COOKIES = 'firefox'  # Changed to Firefox to avoid DPAPI errors
# =======================================================


def check_browser_closed(browser: str) -> bool:
    """Check if browser is closed"""
    import psutil

    browser_processes = {
        'chrome': ['chrome.exe', 'msedge.exe'],
        'firefox': ['firefox.exe'],
        'edge': ['msedge.exe']
    }

    processes_to_check = browser_processes.get(browser.lower(), [])

    for proc in psutil.process_iter(['name']):
        try:
            if proc.info['name'].lower() in [p.lower() for p in processes_to_check]:
                return False
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    return True


class YouTube360AuthenticatedDownloader:
    """Downloads 360° videos with authentication"""

    def __init__(self, api_key: Optional[str], output_dir: str, browser: str = 'chrome'):
        """
        Initialize the downloader with authentication

        Args:
            api_key: YouTube Data API v3 key (optional)
            output_dir: Directory to save downloaded videos
            browser: Browser to extract cookies from ('chrome', 'firefox', 'edge', 'cookiefile')
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.browser = browser

        # Initialize YouTube API if key provided
        if api_key:
            try:
                self.youtube = build('youtube', 'v3', developerKey=api_key)
                logger.info("YouTube Data API initialized successfully")
            except Exception as e:
                logger.warning(f"Failed to initialize YouTube API: {e}")
                self.youtube = None
        else:
            self.youtube = None

        # yt-dlp options with AUTHENTICATION
        self.ydl_opts = {
            # Format selection - try EVERYTHING
            'format': (
                # Highest quality first
                'bestvideo[height>=2160]+bestaudio/'
                'bestvideo[height>=1440]+bestaudio/'
                'bestvideo[height>=1080]+bestaudio/'
                'bestvideo+bestaudio/'
                'best'
            ),

            # Output template
            'outtmpl': str(self.output_dir / '%(id)s_%(title)s.%(ext)s'),
            'merge_output_format': 'mp4',

            # Post-processing
            'postprocessors': [{
                'key': 'FFmpegMetadata',
                'add_metadata': True,
            }],

            # Download settings
            'concurrent_fragment_downloads': 5,
            'retries': 15,
            'fragment_retries': 15,
            'http_chunk_size': 10485760,

            # Verbose output
            'quiet': False,
            'no_warnings': False,
            'verbose': True,

            # Don't write extra files
            'writeinfojson': False,
            'write_all_thumbnails': False,
            'writethumbnail': False,

            # Additional options to bypass restrictions
            'extractor_args': {
                'youtube': {
                    'player_client': ['ios', 'android', 'web'],
                    'player_skip': [],
                }
            },
        }

        # AUTHENTICATION - Choose method based on browser setting
        if browser == 'cookiefile':
            # Use cookie file instead of browser extraction
            cookie_file = Path(__file__).parent / 'youtube_cookies.txt'
            if cookie_file.exists():
                self.ydl_opts['cookiefile'] = str(cookie_file)
                logger.info(f"Using cookie file: {cookie_file}")
            else:
                logger.warning(f"Cookie file not found: {cookie_file}")
                logger.warning("Download may fail or get low-quality formats only")
                logger.warning("See COOKIES_EXPORT_GUIDE.md for instructions")
        elif browser != 'none':
            # Use browser cookie extraction
            self.ydl_opts['cookiesfrombrowser'] = (browser,)

    def download_360_video(self, youtube_id: str) -> Tuple[bool, Optional[str]]:
        """Download a 360° video with authentication"""
        url = f'https://www.youtube.com/watch?v={youtube_id}'

        logger.info("="*70)
        logger.info(f"YouTube 360° Video Downloader (AUTHENTICATED)")
        logger.info(f"Video ID: {youtube_id}")
        logger.info(f"URL: {url}")
        logger.info(f"Using cookies from: {self.browser}")
        logger.info("="*70)

        try:
            with yt_dlp.YoutubeDL(self.ydl_opts) as ydl:
                # Extract info first
                logger.info("\nExtracting video information with authentication...")
                info = ydl.extract_info(url, download=False)

                if info:
                    # Display ALL available formats
                    logger.info("\n" + "="*70)
                    logger.info("AVAILABLE FORMATS (with authentication):")
                    logger.info("="*70)

                    formats = info.get('formats', [])
                    video_formats = [f for f in formats if f.get('vcodec') != 'none']

                    logger.info(f"\nTotal video formats found: {len(video_formats)}")

                    # Check for 360° formats
                    formats_360 = []
                    for fmt in video_formats:
                        width = fmt.get('width', 0)
                        height = fmt.get('height', 0)
                        if width == height * 2:  # 2:1 aspect ratio = 360°
                            formats_360.append(fmt)

                    if formats_360:
                        logger.info(f"\n✓ FOUND {len(formats_360)} TRUE 360° FORMATS (2:1 aspect ratio)!")
                        logger.info("\n360° Formats:")
                        for fmt in sorted(formats_360, key=lambda x: x.get('height', 0), reverse=True):
                            width = fmt.get('width', 0)
                            height = fmt.get('height', 0)
                            fps = fmt.get('fps', 'N/A')
                            vcodec = fmt.get('vcodec', 'unknown')
                            filesize = fmt.get('filesize', 0)
                            size_mb = f"{filesize / 1024 / 1024:.1f}MB" if filesize else "unknown"
                            logger.info(f"  [360] {fmt.get('format_id')}: {width}x{height} @ {fps}fps, {vcodec}, {size_mb}")
                    else:
                        logger.warning("\n⚠ NO 360° formats found (no 2:1 aspect ratio formats)")
                        logger.warning("This video may not be a true 360° video")

                    # Show top quality formats anyway
                    logger.info("\nTop 10 highest resolution formats:")
                    sorted_formats = sorted(video_formats, key=lambda x: x.get('height', 0), reverse=True)
                    for fmt in sorted_formats[:10]:
                        width = fmt.get('width', 0)
                        height = fmt.get('height', 0)
                        fps = fmt.get('fps', 'N/A')
                        vcodec = fmt.get('vcodec', 'unknown')
                        logger.info(f"    {fmt.get('format_id')}: {width}x{height} @ {fps}fps, {vcodec}")

                    # Download
                    logger.info("\n" + "="*70)
                    logger.info("Starting download...")
                    logger.info("="*70 + "\n")

                    info = ydl.extract_info(url, download=True)

                    if info:
                        filename = ydl.prepare_filename(info)

                        # Handle merged format
                        if not os.path.exists(filename):
                            base = filename.rsplit('.', 1)[0]
                            for ext in ['mp4', 'webm', 'mkv']:
                                test_path = f"{base}.{ext}"
                                if os.path.exists(test_path):
                                    filename = test_path
                                    break

                        if os.path.exists(filename):
                            file_size = os.path.getsize(filename)
                            logger.info("\n" + "="*70)
                            logger.info("✓ DOWNLOAD SUCCESSFUL!")
                            logger.info(f"✓ File: {filename}")
                            logger.info(f"✓ Size: {file_size / 1024 / 1024:.2f} MB")
                            logger.info("="*70)

                            # Inject 360° metadata if it looks like a 360° video
                            if formats_360:
                                self.inject_spatial_metadata(filename)
                            else:
                                logger.warning("\nSkipping 360° metadata injection (not a 360° video)")

                            return True, filename

            logger.error("✗ Download failed - file not found")
            return False, None

        except Exception as e:
            logger.error(f"\n✗ Download error: {e}")
            logger.error("\nPossible solutions:")
            logger.error(f"  1. Make sure {self.browser.title()} is COMPLETELY closed")
            logger.error("  2. Sign in to YouTube in your browser first")
            logger.error("  3. Try a different browser (edit BROWSER_FOR_COOKIES)")
            return False, None

    def inject_spatial_metadata(self, video_path: str) -> bool:
        """Inject 360° spatial metadata using ffmpeg"""
        try:
            import shutil
            import subprocess

            if not shutil.which('ffmpeg'):
                logger.warning("⚠ ffmpeg not found - skipping metadata injection")
                return False

            logger.info("\nInjecting 360° spatial metadata...")
            temp_path = video_path.replace('.mp4', '_360.mp4')

            cmd = [
                'ffmpeg',
                '-i', video_path,
                '-c', 'copy',
                '-metadata:s:v:0', 'spherical-video=true',
                '-metadata:s:v:0', 'stereo_mode=mono',
                '-movflags', '+faststart',
                '-loglevel', 'error',
                '-y',
                temp_path
            ]

            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)

            if result.returncode == 0 and os.path.exists(temp_path):
                os.remove(video_path)
                os.rename(temp_path, video_path)
                logger.info("✓ Successfully injected 360° metadata")
                return True
            else:
                logger.warning("⚠ Failed to inject metadata")
                if os.path.exists(temp_path):
                    os.remove(temp_path)
                return False

        except Exception as e:
            logger.warning(f"⚠ Error injecting metadata: {e}")
            return False


def load_config() -> Dict:
    """Load research configuration with API key"""
    config_path = Path(__file__).parent / 'research_config.json'

    if config_path.exists():
        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.warning(f"Failed to load config: {e}")

    return {}


def main():
    """Main function"""
    # Check if browser is closed (not needed for cookiefile)
    if BROWSER_FOR_COOKIES not in ['none', 'cookiefile']:
        try:
            import psutil

            logger.info(f"\nChecking if {BROWSER_FOR_COOKIES.title()} is closed...")
            if not check_browser_closed(BROWSER_FOR_COOKIES):
                logger.error("="*70)
                logger.error(f"✗ ERROR: {BROWSER_FOR_COOKIES.title()} is still running!")
                logger.error("="*70)
                logger.error(f"\nPlease close {BROWSER_FOR_COOKIES.title()} completely before running this script.")
                logger.error("This is required to access the browser's cookie database.")
                logger.error(f"\nSteps:")
                logger.error(f"  1. Close ALL {BROWSER_FOR_COOKIES.title()} windows")
                logger.error(f"  2. Check Task Manager - end {BROWSER_FOR_COOKIES.title()} processes if needed")
                logger.error(f"  3. Run this script again")
                sys.exit(1)
            else:
                logger.info(f"✓ {BROWSER_FOR_COOKIES.title()} is closed - proceeding")
        except ImportError:
            logger.warning("⚠ psutil not installed - skipping browser check")
            logger.warning("Install with: pip install psutil")
    elif BROWSER_FOR_COOKIES == 'cookiefile':
        logger.info("\nUsing cookie file for authentication (no browser check needed)")

    # Load config
    config = load_config()
    api_key = config.get('api_key')

    # Initialize downloader
    downloader = YouTube360AuthenticatedDownloader(
        api_key=api_key,
        output_dir=OUTPUT_DIR,
        browser=BROWSER_FOR_COOKIES
    )

    # Download
    success, file_path = downloader.download_360_video(YOUTUBE_VIDEO_ID)

    if success:
        logger.info("\n✓ Download completed successfully!")
        sys.exit(0)
    else:
        logger.error("\n✗ Download failed!")
        sys.exit(1)


if __name__ == "__main__":
    main()
