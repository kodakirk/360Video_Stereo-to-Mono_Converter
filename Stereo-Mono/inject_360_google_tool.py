#!/usr/bin/env python3
"""
Use Google's spatial-media tool to inject 360° metadata properly
"""

import sys
import os
import shutil
from pathlib import Path

# Fix Unicode encoding for Windows console
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'ignore')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'ignore')

# Add spatial-media to path
sys.path.insert(0, str(Path(__file__).parent / 'spatial-media'))

# ==================== CONFIGURATION ====================
# Directory containing your 360° video files
VIDEO_DIR = Path(r"C:\Users\DAS_3\Videos\360")

# Output filename for the final 360° video (change this to your preferred name)
OUTPUT_FILENAME = "Paris_Eiffel_Tower_360_FINAL.mp4"
# =======================================================

def inject_with_google_tool():
    """Use Google's spatial-media tool to inject metadata"""

    print("="*70)
    print("Google Spatial Media Tool - 360° Metadata Injection")
    print("="*70)
    print()

    # Find monoscopic file (not the 360fixed one)
    mono_files = [f for f in VIDEO_DIR.glob("*_monoscopic.mp4") if '360fixed' not in f.name]

    if not mono_files:
        print("ERROR: No *_monoscopic.mp4 file found (non-360fixed)")
        return False

    source = max(mono_files, key=lambda p: p.stat().st_mtime)

    print(f"Source: {source.name}")
    print(f"Size: {source.stat().st_size / 1024 / 1024:.2f} MB")
    print()

    # Create simpler temp filenames to avoid Unicode issues
    temp_input = VIDEO_DIR / "temp_input.mp4"
    temp_output = VIDEO_DIR / "temp_output.mp4"
    final_output = VIDEO_DIR / OUTPUT_FILENAME

    try:
        # Copy to temp name
        print("Creating temporary copy with simple filename...")
        shutil.copy2(source, temp_input)

        print("Injecting 360° metadata using Google spatial-media tool...")
        print()

        # Import and use the tool
        from spatialmedia import metadata_utils

        # Create metadata
        metadata = metadata_utils.Metadata()
        metadata.video = metadata_utils.generate_spherical_xml()

        # Inject metadata
        metadata_utils.inject_metadata(
            str(temp_input),
            str(temp_output),
            metadata,
            console_print_fn=print
        )

        if temp_output.exists():
            # Move to final location
            if final_output.exists():
                final_output.unlink()

            shutil.move(str(temp_output), str(final_output))

            # Clean up temp input
            temp_input.unlink()

            print()
            print("="*70)
            print("✓ SUCCESS: 360° metadata injected!")
            print("="*70)
            print(f"Output: {final_output.name}")
            print(f"Size: {final_output.stat().st_size / 1024 / 1024:.2f} MB")
            print(f"Location: {final_output.parent}")
            print()
            print("The video is ready for 360° playback!")
            print("="*70)

            return True
        else:
            print("ERROR: Output file was not created")
            if temp_input.exists():
                temp_input.unlink()
            return False

    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()

        # Clean up temp files
        if temp_input.exists():
            temp_input.unlink()
        if temp_output.exists():
            temp_output.unlink()

        return False

def main():
    success = inject_with_google_tool()

    if success:
        print()
        print("TESTING INSTRUCTIONS:")
        print()
        print("1. VLC Media Player:")
        print("   - Open: Paris_Eiffel_Tower_360_FINAL.mp4")
        print("   - View → Viewpoint → Enable 360° mode")
        print("   - Click and drag to look around")
        print()
        print("2. Upload to YouTube:")
        print("   - Upload the file")
        print("   - YouTube will auto-detect 360° metadata")
        print()
        print("3. Windows Mixed Reality Viewer:")
        print("   - Right-click → Open with → 3D Viewer")
        print()
        sys.exit(0)
    else:
        print()
        print("✗ Metadata injection failed")
        sys.exit(1)

if __name__ == "__main__":
    main()
