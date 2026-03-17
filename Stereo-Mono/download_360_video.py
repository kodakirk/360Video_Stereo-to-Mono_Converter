#!/usr/bin/env python3
"""
YouTube 360° Video Downloader
Downloads 360-degree videos in MP4 format with maximum resolution
Uses YouTube Research API for authenticated access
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
# =======================================================


class YouTube360Downloader:
    """Handles downloading 360-degree YouTube videos with Research API"""

    def __init__(self, api_key: Optional[str], output_dir: str):
        """
        Initialize the 360° video downloader

        Args:
            api_key: YouTube Data API v3 key (optional)
            output_dir: Directory to save downloaded videos
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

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

        # yt-dlp options optimized for 360° videos
        # Priority: 360° > highest resolution > mp4 format
        self.ydl_opts = {
            # Format selection for 360° videos - prioritize high resolution VP9
            # YouTube stores 360° videos in VP9 or VP9.2 codec at high resolutions
            # Try multiple strategies to get the best quality
            'format': (
                # First: Try VP9 with high resolution (best for 360°)
                'bestvideo[height>=2160][vcodec^=vp9]+bestaudio/'
                'bestvideo[height>=1440][vcodec^=vp9]+bestaudio/'
                'bestvideo[height>=1080][vcodec^=vp9]+bestaudio/'
                'bestvideo[height>=720][vcodec^=vp9]+bestaudio/'
                # Second: Try any codec with high resolution
                'bestvideo[height>=2160]+bestaudio/'
                'bestvideo[height>=1440]+bestaudio/'
                'bestvideo[height>=1080]+bestaudio/'
                'bestvideo[height>=720]+bestaudio/'
                # Third: VP9 any resolution
                'bestvideo[vcodec^=vp9.2]+bestaudio/'
                'bestvideo[vcodec^=vp9]+bestaudio/'
                # Fourth: Best available
                'bestvideo+bestaudio/'
                'best'
            ),

            # Output template: video_id_title.mp4
            'outtmpl': str(self.output_dir / '%(id)s_%(title)s.%(ext)s'),

            # Merge to MP4 container if separate video/audio
            'merge_output_format': 'mp4',

            # Post-processing: embed metadata
            'postprocessors': [{
                'key': 'FFmpegMetadata',
                'add_metadata': True,
            }],

            # Keep spatial audio for 360 videos
            'keepvideo': True,

            # Download settings
            'concurrent_fragment_downloads': 5,
            'retries': 10,
            'fragment_retries': 10,
            'http_chunk_size': 10485760,  # 10MB chunks

            # Verbose output to see what's being downloaded
            'quiet': False,
            'no_warnings': False,
            'verbose': True,

            # Research headers
            'headers': {
                'User-Agent': 'YouTube-Research-Client/1.0 (360-Video-Download)',
                'X-Research-Project': '360-Degree Video Research',
            },

            # Don't write metadata files (only save MP4)
            'writeinfojson': False,
            'write_all_thumbnails': False,
            'writethumbnail': False,
            'writedescription': False,
            'writesubtitles': False,
            'writeautomaticsub': False,

            # USE browser cookies to bypass restrictions (DISABLED - causes errors if Chrome is open)
            # Close Chrome and uncomment the line below to use cookies:
            # 'cookiesfrombrowser': ('chrome',),
        }

    def check_video_metadata(self, youtube_id: str) -> Tuple[bool, Dict]:
        """
        Check if video exists and get metadata using API

        Returns:
            Tuple of (success, metadata_dict)
        """
        if not self.youtube:
            logger.warning("No API key provided, skipping metadata check")
            return True, {}

        try:
            request = self.youtube.videos().list(
                part='snippet,status,contentDetails',
                id=youtube_id
            )
            response = request.execute()

            if not response.get('items'):
                logger.error(f"Video {youtube_id} not found or is deleted")
                return False, {}

            video = response['items'][0]
            snippet = video.get('snippet', {})
            status = video.get('status', {})
            content_details = video.get('contentDetails', {})

            metadata = {
                'title': snippet.get('title', 'Unknown'),
                'channel': snippet.get('channelTitle', 'Unknown'),
                'duration': content_details.get('duration', 'Unknown'),
                'definition': content_details.get('definition', 'sd'),
                'projection': content_details.get('projection', 'rectangular'),
                'privacy_status': status.get('privacyStatus', 'unknown'),
            }

            # Check if video is actually 360°
            if metadata['projection'] == '360':
                logger.info(f"✓ Confirmed 360° video: {metadata['title']}")
            else:
                logger.warning(f"⚠ Video projection is '{metadata['projection']}' (not 360°)")
                logger.warning("This may not be a 360-degree video, but download will proceed")

            # Check privacy status
            if metadata['privacy_status'] != 'public':
                logger.warning(f"⚠ Video privacy status: {metadata['privacy_status']}")

            logger.info(f"Channel: {metadata['channel']}")
            logger.info(f"Duration: {metadata['duration']}")
            logger.info(f"Definition: {metadata['definition']}")

            return True, metadata

        except HttpError as e:
            if e.resp.status == 403:
                logger.warning("API quota exceeded or forbidden, proceeding without metadata check")
            elif e.resp.status == 404:
                logger.error(f"Video {youtube_id} not found (404)")
                return False, {}
            else:
                logger.warning(f"API error: {e}")
            return True, {}  # Proceed with download even if API fails

        except Exception as e:
            logger.warning(f"Metadata check error: {e}")
            return True, {}  # Proceed with download even if API fails

    def inject_spatial_metadata(self, video_path: str) -> bool:
        """
        Inject 360° spatial metadata into MP4 file using ffmpeg
        This is safer than manual binary manipulation

        Returns:
            True if successful, False otherwise
        """
        try:
            import shutil

            logger.info("\nAttempting to inject 360° spatial metadata...")

            # Check if ffmpeg is available
            if not shutil.which('ffmpeg'):
                logger.warning("⚠ ffmpeg not found in PATH")
                logger.warning("  Download from: https://ffmpeg.org/download.html")
                logger.warning("  360° metadata will NOT be injected, but video file is still playable")
                return False

            temp_path = video_path.replace('.mp4', '_360.mp4')

            # Use ffmpeg to re-mux with spatial metadata
            # Using -c copy to avoid re-encoding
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

            import subprocess
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)

            if result.returncode == 0 and os.path.exists(temp_path):
                # Replace original with new file
                os.remove(video_path)
                os.rename(temp_path, video_path)
                logger.info("✓ Successfully injected 360° metadata using ffmpeg")
                return True
            else:
                logger.warning("⚠ ffmpeg failed to inject metadata")
                if result.stderr:
                    logger.warning(f"  Error: {result.stderr[:200]}")
                if os.path.exists(temp_path):
                    os.remove(temp_path)
                logger.warning("  Video file is still playable without 360° metadata")
                return False

        except ImportError:
            logger.warning("⚠ Could not import required modules")
            return False
        except Exception as e:
            logger.warning(f"⚠ Error injecting metadata: {e}")
            logger.warning("  Video file is still playable without 360° metadata")
            # Clean up temp file if it exists
            try:
                temp_path = video_path.replace('.mp4', '_360.mp4')
                if os.path.exists(temp_path):
                    os.remove(temp_path)
            except:
                pass
            return False

    def download_360_video(self, youtube_id: str) -> Tuple[bool, Optional[str]]:
        """
        Download a 360° video with maximum quality

        Returns:
            Tuple of (success, file_path)
        """
        url = f'https://www.youtube.com/watch?v={youtube_id}'

        logger.info("="*70)
        logger.info(f"Starting download for video: {youtube_id}")
        logger.info(f"URL: {url}")
        logger.info("="*70)

        try:
            # Try multiple client strategies for best compatibility
            # For 360° videos, some clients work better than others
            client_strategies = [
                # Android VR client (best for 360° content)
                {'player_client': ['android_vr'], 'player_skip': ['webpage']},
                # TV embedded often has good 360° support
                {'player_client': ['tv_embedded'], 'player_skip': ['webpage']},
                # iOS client
                {'player_client': ['ios'], 'player_skip': ['webpage']},
                # Android client as fallback
                {'player_client': ['android'], 'player_skip': ['webpage']},
                # Web client last (may have restrictions)
                {'player_client': ['web'], 'player_skip': []},
            ]

            for idx, strategy in enumerate(client_strategies):
                logger.info(f"\nAttempt {idx + 1}/{len(client_strategies)}: Using {strategy['player_client'][0]} client")

                current_opts = self.ydl_opts.copy()
                current_opts['extractor_args'] = {'youtube': strategy}

                try:
                    with yt_dlp.YoutubeDL(current_opts) as ydl:
                        # Extract info first to see available formats
                        logger.info("Extracting video information...")
                        info = ydl.extract_info(url, download=False)

                        if info:
                            # Display available formats
                            logger.info("\nAvailable video formats:")
                            formats = info.get('formats', [])

                            # Filter for video formats and display
                            video_formats = [f for f in formats if f.get('vcodec') != 'none']

                            # Show ALL video formats to understand what's available
                            logger.info(f"Total video formats found: {len(video_formats)}")

                            # Group by resolution for better visibility
                            high_res = [f for f in video_formats if f.get('height', 0) >= 1080]
                            mid_res = [f for f in video_formats if 720 <= f.get('height', 0) < 1080]
                            low_res = [f for f in video_formats if f.get('height', 0) < 720]

                            if high_res:
                                logger.info(f"\n  High-res formats (>=1080p): {len(high_res)} found")
                                for fmt in high_res[-5:]:
                                    fps = fmt.get('fps', 'N/A')
                                    vcodec = fmt.get('vcodec', 'unknown')
                                    resolution = f"{fmt.get('width', '?')}x{fmt.get('height', '?')}"
                                    filesize = fmt.get('filesize', 0)
                                    size_mb = f"{filesize / 1024 / 1024:.1f}MB" if filesize else "unknown"
                                    logger.info(f"    {fmt.get('format_id', '?')}: {resolution} @ {fps}fps, {vcodec}, {size_mb}")

                            if mid_res:
                                logger.info(f"\n  Mid-res formats (720p-1080p): {len(mid_res)} found")
                                for fmt in mid_res[-3:]:
                                    fps = fmt.get('fps', 'N/A')
                                    vcodec = fmt.get('vcodec', 'unknown')
                                    resolution = f"{fmt.get('width', '?')}x{fmt.get('height', '?')}"
                                    logger.info(f"    {fmt.get('format_id', '?')}: {resolution} @ {fps}fps, {vcodec}")

                            if low_res:
                                logger.info(f"\n  Low-res formats (<720p): {len(low_res)} found")
                                for fmt in low_res[-3:]:
                                    fps = fmt.get('fps', 'N/A')
                                    vcodec = fmt.get('vcodec', 'unknown')
                                    resolution = f"{fmt.get('width', '?')}x{fmt.get('height', '?')}"
                                    logger.info(f"    {fmt.get('format_id', '?')}: {resolution} @ {fps}fps, {vcodec}")

                            # WARNING if only low-quality available
                            if not high_res and not mid_res and len(video_formats) > 0:
                                logger.warning("\n" + "!"*70)
                                logger.warning("⚠ WARNING: Only low-quality formats available!")
                                logger.warning("⚠ This video may not be a proper 360° video or")
                                logger.warning("⚠ YouTube is restricting high-resolution downloads.")
                                logger.warning("⚠ The downloaded video may NOT work as a 360° video.")
                                logger.warning("!"*70)

                                # Check if this is actually a 360° video
                                is_360 = False
                                for fmt in video_formats:
                                    # Check for equirectangular projection hints
                                    if fmt.get('width', 0) == fmt.get('height', 0) * 2:
                                        is_360 = True
                                        logger.info(f"\n✓ Found equirectangular aspect ratio in format {fmt.get('format_id')}")
                                        break

                                if not is_360:
                                    logger.warning("\n⚠ Video does NOT appear to be in 360° equirectangular format!")
                                    logger.warning("⚠ Download will continue, but 360° playback may not work.")
                                    logger.warning("\nConsider trying a different 360° video.")

                            # Check if we found any good 360° formats
                            if high_res or mid_res:
                                logger.info("\n✓ Good quality formats found - proceeding with download")

                            # Now download with selected format
                            logger.info("\nDownloading video...")
                            info = ydl.extract_info(url, download=True)

                            if info:
                                filename = ydl.prepare_filename(info)

                                # Handle merged format
                                if '%(ext)s' in filename or not os.path.exists(filename):
                                    # Try to find the actual file
                                    base = filename.rsplit('.', 1)[0]
                                    for ext in ['mp4', 'webm', 'mkv']:
                                        test_path = f"{base}.{ext}"
                                        if os.path.exists(test_path):
                                            filename = test_path
                                            break

                                if os.path.exists(filename):
                                    file_size = os.path.getsize(filename)
                                    logger.info("="*70)
                                    logger.info("✓ DOWNLOAD SUCCESSFUL!")
                                    logger.info(f"✓ File: {filename}")
                                    logger.info(f"✓ Size: {file_size / 1024 / 1024:.2f} MB")
                                    logger.info("="*70)

                                    # Inject 360° spatial metadata
                                    self.inject_spatial_metadata(filename)

                                    return True, filename

                except yt_dlp.utils.DownloadError as e:
                    error_msg = str(e).lower()

                    if 'private video' in error_msg:
                        logger.error("✗ Video is private")
                        return False, None
                    elif 'no longer available' in error_msg or 'unavailable' in error_msg:
                        logger.error("✗ Video is unavailable or deleted")
                        return False, None
                    elif idx < len(client_strategies) - 1:
                        logger.warning(f"Strategy {idx + 1} failed: {e}")
                        logger.info("Trying next strategy...")
                        continue
                    else:
                        raise

                except Exception as e:
                    if idx < len(client_strategies) - 1:
                        logger.warning(f"Strategy {idx + 1} failed: {e}")
                        logger.info("Trying next strategy...")
                        continue
                    else:
                        raise

            logger.error("✗ All download strategies failed")
            return False, None

        except Exception as e:
            logger.error("="*70)
            logger.error(f"✗ DOWNLOAD FAILED!")
            logger.error(f"✗ Error: {e}")
            logger.error("="*70)
            return False, None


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
    """Main function to download 360° video"""
    logger.info("="*70)
    logger.info("YouTube 360° Video Downloader")
    logger.info("="*70)

    # Load configuration
    config = load_config()
    api_key = config.get('api_key')

    if api_key:
        logger.info("✓ API key loaded from research_config.json")
    else:
        logger.warning("⚠ No API key found, proceeding without metadata checks")

    # Validate video ID
    if not YOUTUBE_VIDEO_ID or YOUTUBE_VIDEO_ID == "2s4slliAtQU":
        logger.warning("\n" + "="*70)
        logger.warning("⚠ Using example video ID: 2s4slliAtQU")
        logger.warning("⚠ Edit the script and change YOUTUBE_VIDEO_ID variable")
        logger.warning("="*70 + "\n")

    # Initialize downloader
    downloader = YouTube360Downloader(api_key=api_key, output_dir=OUTPUT_DIR)

    # Check video metadata
    logger.info(f"\nChecking video: {YOUTUBE_VIDEO_ID}")
    success, metadata = downloader.check_video_metadata(YOUTUBE_VIDEO_ID)

    if not success:
        logger.error("\n✗ Video metadata check failed. Video may not exist or is not accessible.")
        sys.exit(1)

    # Download the video
    success, file_path = downloader.download_360_video(YOUTUBE_VIDEO_ID)

    if success:
        logger.info("\n" + "="*70)
        logger.info("✓ SUCCESS! Video downloaded successfully.")
        logger.info(f"✓ Location: {file_path}")
        logger.info("="*70)
        sys.exit(0)
    else:
        logger.error("\n" + "="*70)
        logger.error("✗ FAILED! Could not download video.")
        logger.error("✗ Check the logs above for error details.")
        logger.error("="*70)
        sys.exit(1)


if __name__ == "__main__":
    main()
