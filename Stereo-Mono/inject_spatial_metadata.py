#!/usr/bin/env python3
"""
Inject Google Spatial Media 360° Metadata
Properly embeds the sv3d/st3d atoms required for 360° playback
"""

import sys
import struct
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

def inject_spatial_metadata_atom(video_path):
    """
    Inject spatial media metadata into MP4 file
    This creates the proper sv3d and st3d atoms for 360° playback
    """

    print("="*70)
    print("Google Spatial Media 360° Metadata Injector")
    print("="*70)
    print(f"Video: {video_path.name}")
    print(f"Size: {video_path.stat().st_size / 1024 / 1024:.2f} MB")
    print("="*70)
    print()

    print("Reading MP4 file...")

    try:
        with open(video_path, 'rb') as f:
            data = f.read()

        print(f"File size: {len(data)} bytes")
        print()

        # Find the moov atom
        moov_start = data.find(b'moov')
        if moov_start == -1:
            print("ERROR: Could not find moov atom in MP4 file")
            return False

        # Adjust for size field (moov_start points to 'moov', but we need the box start)
        moov_start -= 4

        print(f"Found moov atom at offset: {moov_start}")

        # Create the spatial video metadata box (uuid + sv3d + st3d)
        # This is a simplified version that marks the video as equirectangular mono

        # UUID box for Google Spatial Media
        uuid = b'\xff\xcc\x82\x63\xf8\x55\x4a\x93\x88\x14\x58\x7a\x02\x52\x1f\xdd'

        # Spatial Video (sv3d) box
        sv3d_data = struct.pack('>I', 0)  # version and flags

        # Spherical Video V2 Header (svhd)
        svhd = b'svhd' + struct.pack('>I', 0)  # version/flags
        svhd_box = struct.pack('>I', len(svhd) + 4) + svhd

        # Projection (proj) box  - equirectangular
        # proj header
        proj_data = struct.pack('>I', 0)  # version/flags

        # prhd (projection header)
        prhd = b'prhd' + struct.pack('>I', 0)  # version/flags
        prhd += struct.pack('>i', 0)  # yaw (0 degrees)
        prhd += struct.pack('>i', 0)  # pitch (0 degrees)
        prhd += struct.pack('>i', 0)  # roll (0 degrees)
        prhd_box = struct.pack('>I', len(prhd) + 4) + prhd

        # equi (equirectangular projection)
        equi = b'equi' + struct.pack('>I', 0)  # version/flags
        equi += struct.pack('>I', 0)  # projection bounds top
        equi += struct.pack('>I', 0)  # projection bounds bottom
        equi += struct.pack('>I', 0)  # projection bounds left
        equi += struct.pack('>I', 0)  # projection bounds right
        equi_box = struct.pack('>I', len(equi) + 4) + equi

        # Complete proj box
        proj_content = proj_data + prhd_box + equi_box
        proj_box = struct.pack('>I', len(proj_content) + 8) + b'proj' + proj_content

        # Complete sv3d box
        sv3d_content = sv3d_data + svhd_box + proj_box
        sv3d_box = struct.pack('>I', len(sv3d_content) + 8) + b'sv3d' + sv3d_content

        # Stereo 3D (st3d) box - mono mode
        st3d_data = struct.pack('>I', 0)  # version/flags
        st3d_data += struct.pack('>B', 0)  # mono mode
        st3d_box = struct.pack('>I', len(st3d_data) + 8) + b'st3d' + st3d_data

        # Complete uuid box
        uuid_content = uuid + sv3d_box + st3d_box
        uuid_box = struct.pack('>I', len(uuid_content) + 8) + b'uuid' + uuid_content

        print(f"Created spatial metadata box: {len(uuid_box)} bytes")
        print()

        # Insert the uuid box at the end of moov
        # Find end of moov
        moov_size = struct.unpack('>I', data[moov_start:moov_start+4])[0]
        moov_end = moov_start + moov_size

        print(f"Moov size: {moov_size} bytes")
        print(f"Moov end: {moov_end}")
        print()

        # Insert uuid box before the end of moov
        new_data = data[:moov_end] + uuid_box + data[moov_end:]

        # Update moov size
        new_moov_size = moov_size + len(uuid_box)
        new_data = new_data[:moov_start] + struct.pack('>I', new_moov_size) + new_data[moov_start+4:]

        print(f"New moov size: {new_moov_size} bytes")
        print(f"New file size: {len(new_data)} bytes")
        print()

        # Write to new file
        output_path = video_path.parent / f"{video_path.stem}_360fixed.mp4"

        print(f"Writing to: {output_path.name}")

        with open(output_path, 'wb') as f:
            f.write(new_data)

        print()
        print("="*70)
        print("✓ SUCCESS: Spatial media metadata injected!")
        print("="*70)
        print(f"Output: {output_path}")
        print(f"Size: {output_path.stat().st_size / 1024 / 1024:.2f} MB")
        print()
        print("The video should now play as 360° in:")
        print("  - YouTube (upload to test)")
        print("  - VLC Media Player")
        print("  - GoPro VR Player")
        print("  - Windows Mixed Reality Viewer")
        print("  - Any 360° compatible player")
        print("="*70)

        return True

    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    # Find monoscopic file
    mono_files = list(VIDEO_DIR.glob("*_monoscopic.mp4"))

    if not mono_files:
        print("ERROR: No *_monoscopic.mp4 file found")
        sys.exit(1)

    latest = max(mono_files, key=lambda p: p.stat().st_mtime)

    success = inject_spatial_metadata_atom(latest)
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
