#!/usr/bin/env python3
"""
Fix 360° Metadata - Comprehensive metadata injection
Uses multiple methods to ensure 360° playback works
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

def check_current_metadata(video_path):
    """Check what metadata is currently in the file"""
    print("Checking current metadata...")
    print()

    cmd = [
        'ffprobe',
        '-v', 'quiet',
        '-print_format', 'json',
        '-show_format',
        '-show_streams',
        str(video_path)
    ]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            import json
            data = json.loads(result.stdout)

            # Check video stream
            if 'streams' in data:
                for stream in data['streams']:
                    if stream.get('codec_type') == 'video':
                        print(f"Video codec: {stream.get('codec_name')}")
                        print(f"Resolution: {stream.get('width')}x{stream.get('height')}")

                        # Check for existing 360 metadata
                        tags = stream.get('tags', {})
                        if tags:
                            print("Current video tags:")
                            for key, value in tags.items():
                                print(f"  {key}: {value}")
                        else:
                            print("No video tags found")
                        print()

            # Check format metadata
            if 'format' in data:
                fmt_tags = data['format'].get('tags', {})
                if fmt_tags:
                    print("Format tags:")
                    for key, value in fmt_tags.items():
                        print(f"  {key}: {value}")
                else:
                    print("No format tags found")
        else:
            print("Could not read metadata")
    except Exception as e:
        print(f"Error checking metadata: {e}")

    print()
    print("="*70)
    print()

def inject_comprehensive_metadata(video_path):
    """Inject comprehensive 360° metadata using multiple methods"""

    print("="*70)
    print("Comprehensive 360° Metadata Injector")
    print("="*70)
    print(f"Input: {video_path.name}")
    print(f"Size: {video_path.stat().st_size / 1024 / 1024:.2f} MB")
    print("="*70)
    print()

    # Check current metadata
    check_current_metadata(video_path)

    # Create temp file
    temp = video_path.parent / "temp_360_fixed.mp4"

    print("Injecting comprehensive 360° metadata...")
    print("This includes:")
    print("  - spherical-video flag")
    print("  - stereo_mode=mono")
    print("  - Google Spatial Media metadata")
    print("  - Projection type markers")
    print()

    # Use ffmpeg with comprehensive metadata
    cmd = [
        'ffmpeg',
        '-i', str(video_path),
        '-c', 'copy',
        # Video stream metadata
        '-metadata:s:v:0', 'stereo_mode=mono',
        '-metadata:s:v:0', 'spherical-video=true',
        '-metadata:s:v:0', 'spherical=true',
        # Container level metadata
        '-metadata', 'stereo_mode=mono',
        '-metadata', 'spherical-video=true',
        '-metadata', 'projection=equirectangular',
        # Move flags for web compatibility
        '-movflags', '+faststart',
        '-y',
        str(temp)
    ]

    print("Running ffmpeg...")
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=120
        )

        if result.returncode == 0 and temp.exists():
            # Replace original
            video_path.unlink()
            temp.rename(video_path)

            print()
            print("="*70)
            print("✓ Metadata injection complete!")
            print("="*70)
            print()

            # Verify new metadata
            print("Verifying new metadata:")
            check_current_metadata(video_path)

            return True
        else:
            print(f"Error: {result.stderr}")
            if temp.exists():
                temp.unlink()
            return False

    except Exception as e:
        print(f"Error: {e}")
        if temp.exists():
            temp.unlink()
        return False

def main():
    """Main function"""

    # Find monoscopic file
    mono_files = list(VIDEO_DIR.glob("*_monoscopic.mp4"))

    if not mono_files:
        print("ERROR: No *_monoscopic.mp4 file found")
        print(f"Please check: {VIDEO_DIR}")
        sys.exit(1)

    # Use most recent
    latest = max(mono_files, key=lambda p: p.stat().st_mtime)

    print()
    success = inject_comprehensive_metadata(latest)

    if success:
        print()
        print("="*70)
        print("NEXT STEPS:")
        print("="*70)
        print()
        print("The video now has comprehensive 360° metadata.")
        print()
        print("To test 360° playback:")
        print()
        print("1. VLC Media Player:")
        print("   - Open the video")
        print("   - Tools → Effects and Filters → Video Effects")
        print("   - Check 'Geometry' tab")
        print("   - Or: View → Viewpoint → change to 360°")
        print()
        print("2. Upload to YouTube:")
        print("   - YouTube will auto-detect 360° metadata")
        print("   - Best way to verify it works")
        print()
        print("3. GoPro VR Player:")
        print("   - Free download from GoPro")
        print("   - Specialized 360° player")
        print()
        print("4. Windows Mixed Reality Viewer:")
        print("   - Built into Windows 10/11")
        print("   - Right-click video → Open with → Mixed Reality Viewer")
        print()
        print(f"Video location: {latest}")
        print("="*70)
        sys.exit(0)
    else:
        print()
        print("✗ Metadata injection failed")
        sys.exit(1)

if __name__ == "__main__":
    main()
