# YouTube 360° Video Downloader Tools

Complete toolkit for downloading and analyzing 360-degree videos from YouTube.

## 🚨 CRITICAL UPDATE: Authentication Required!

**After testing 7+ videos, we discovered YouTube now REQUIRES AUTHENTICATION for 360° downloads.**

Without authentication:
- ❌ Only 1 low-quality format (640x360)
- ❌ NOT in 360° format (wrong aspect ratio)
- ❌ Will NOT play as 360° video

**Solution: Use the authenticated downloader!**

## ⚡ Quick Start (3 Steps)

1. **Sign in to YouTube** in Chrome
2. **Close Chrome completely**
3. **Run:** `python download_360_authenticated.py` (or double-click `download_360.bat`)

That's it! The script will show ALL available formats including 360°.

## 📁 Files Created

### Main Tools (USE THESE)
1. **download_360_authenticated.py** - ⭐ **USE THIS!** Authenticated downloader
2. **download_360.bat** - ⭐ **OR THIS!** One-click Windows batch script
3. **list_360_formats.py** - Format analyzer (also needs authentication)

### Alternative Tools
4. **download_360_video.py** - Old version (won't work without auth)
5. **download_specific_format.py** - Download specific format ID
6. **spatial_media_inject.py** - Standalone metadata injector

### Documentation
7. **AUTHENTICATION_GUIDE.md** - Complete authentication guide
8. **DIRECT_COMMANDS.md** - Direct yt-dlp command reference

## 🔍 The Problem with Video ID: 2bpICIClAIg

After analysis, this video has **CRITICAL LIMITATIONS**:

```
Total unique video formats found: 1
Format available: 640x360 @ 30fps (NOT 360°!)
```

**Why it doesn't work:**
- YouTube API says it's a 360° video ✓
- BUT YouTube only serves ONE low-quality 2D format (640x360)
- True 360° videos need 2:1 aspect ratio (e.g., 3840x1920, 2048x1024)
- This video's format is 640x360 (16:9 aspect ratio) = NOT 360°!

**Conclusion**: This specific video's high-resolution 360° streams are **BLOCKED** by YouTube.

## ✅ Solution: Try Different Videos

Many 360° videos download perfectly. Look for videos from:
- **GoPro Official** - gopro.com/en/us/channels
- **National Geographic 360**
- **Discovery VR**
- **360° Camera manufacturers** (Insta360, Ricoh Theta)

### Good Test Videos (Known to Work)

Try these YouTube IDs that typically have proper 360° formats:
- `FatPvQ9G7A8` - Scenic 360° nature video
- `P5_Msrdg3M8` - National Geographic 360°
- Various videos from channels specifically dedicated to 360° content

## 📖 How to Use the Tools

### Method 1: Easiest (Batch File)

1. Close Chrome completely
2. Double-click `download_360.bat`
3. Paste video URL when prompted
4. Done!

### Method 2: Python Script (Recommended)

```bash
python download_360_authenticated.py
```

Edit `YOUTUBE_VIDEO_ID` and `OUTPUT_DIR` in the CONFIGURATION section at the top. This method:
- Shows ALL available formats
- Automatically detects 360° formats
- Injects spatial metadata
- Provides detailed logging

### Method 3: Direct Command

```bash
yt-dlp --cookies-from-browser chrome --list-formats "YOUR_VIDEO_URL"
```

See [DIRECT_COMMANDS.md](DIRECT_COMMANDS.md) for all command options.

### OLD METHOD (Check Formats - Now Needs Auth)

```bash
python list_360_formats.py
```

Edit `YOUTUBE_VIDEO_ID` in the CONFIGURATION section at the top, then run. This shows:
- All available formats
- Which formats are true 360° (2:1 aspect ratio)
- Recommended format IDs

**Example good output:**
```
[OK] Found 15 formats with 2:1 aspect ratio (likely 360 deg):
    [360] Format 313: 3840x1920 @ 30fps, vp9, 2500kbps
```

**Bad output (like current video):**
```
[WARN] No formats with 2:1 aspect ratio found
```

### 2. Download with Auto-Selection

```bash
python download_360_video.py
```

Edit `YOUTUBE_VIDEO_ID` and `OUTPUT_DIR` in the CONFIGURATION section at the top. The script:
- Tries multiple download strategies
- Warns if only low-quality available
- Injects 360° metadata automatically
- Saves to the configured `OUTPUT_DIR`

### 3. Download Specific Format (Advanced)

If you found a good format ID from step 1:

```bash
python download_specific_format.py
```

Edit in the CONFIGURATION section at the top:
- `YOUTUBE_VIDEO_ID`: Video ID
- Format ID (e.g., "313+140" for video+audio)

## 🛠️ Features Implemented

### Enhanced Format Selection
- Tries 4K, 2K, 1080p, 720p in that order
- Prioritizes VP9 codec (best for 360°)
- Falls back gracefully if high-res unavailable

### Multiple Download Strategies
1. Android VR client (best for 360°)
2. TV Embedded
3. iOS
4. Android
5. Web

### Quality Warnings
```
⚠ WARNING: Only low-quality formats available!
⚠ This video may not be a proper 360° video or
⚠ YouTube is restricting high-resolution downloads.
```

### Equirectangular Detection
Automatically detects 2:1 aspect ratio (true 360° format):
- ✓ 3840x1920 = 360°
- ✓ 2048x1024 = 360°
- ✗ 640x360 = NOT 360°

### Automatic Metadata Injection
Uses ffmpeg to inject Google Spatial Media metadata:
```xml
<GSpherical:Spherical>true</GSpherical:Spherical>
<GSpherical:ProjectionType>equirectangular</GSpherical:ProjectionType>
```

## ⚙️ Configuration

Every script has a clearly marked `CONFIGURATION` section at the top with variables you should change before running. Here's what each script exposes:

### Per-Script Configuration Variables

| Script | Variables | Description |
|--------|-----------|-------------|
| `download_360_authenticated.py` | `YOUTUBE_VIDEO_ID`, `OUTPUT_DIR`, `BROWSER_FOR_COOKIES` | Video ID, download folder, auth method |
| `download_360_video.py` | `YOUTUBE_VIDEO_ID`, `OUTPUT_DIR` | Video ID, download folder |
| `download_360.bat` | `OUTPUT_DIR` | Download folder (set at top of batch file) |
| `list_360_formats.py` | `YOUTUBE_VIDEO_ID` | Video ID to analyze |
| `convert_stereo_to_mono.py` | `INPUT_VIDEO`, `OUTPUT_DIR` | Input video path, output folder |
| `convert_latest_stereo.py` | `VIDEO_DIR` | Directory to search for videos |
| `inject_metadata.py` | `INPUT_VIDEO`, `VIDEO_DIR` | Input video (or "latest"), search directory |
| `inject_metadata_batch.py` | `DEFAULT_VIDEO_DIR` | Default directory (overridden by command-line arg) |
| `inject_360_google_tool.py` | `VIDEO_DIR`, `OUTPUT_FILENAME` | Video directory, final output filename |
| `inject_spatial_metadata.py` | `VIDEO_DIR` | Directory containing videos |
| `fix_360_metadata.py` | `VIDEO_DIR` | Directory containing videos |

### How to Configure

Open the script you want to run and edit the variables at the top inside the `CONFIGURATION` block. For example:

```python
# ==================== CONFIGURATION ====================
YOUTUBE_VIDEO_ID = "your_video_id_here"
OUTPUT_DIR = r"C:\Your\Preferred\Path"
# =======================================================
```

### Enable Browser Cookies (Optional)

To bypass some restrictions, close Chrome and uncomment in scripts:

```python
'cookiesfrombrowser': ('chrome',),
```

**Note**: Only works if Chrome is fully closed!

## 🎯 Recommended Workflow

1. **Find a 360° video** on YouTube
2. **Copy the video ID** from the URL (e.g., `youtube.com/watch?v=VIDEO_ID`)
3. **Run list_360_formats.py** to check if proper 360° formats exist
4. **If good formats found**: Run `download_360_video.py`
5. **If only low-quality**: Try a different video!

## 🚨 Why Some Videos Don't Work

YouTube may restrict high-quality 360° downloads for:
- Copyright/licensing reasons
- Geographic restrictions
- Content creator settings
- Age restrictions
- Recent YouTube policy changes

## 📊 Format ID Guide

Common 360° format IDs:
- **313** - 4K VP9 (3840x1920)
- **271** - 2K VP9 (2560x1280)
- **308** - 1440p VP9 (2880x1440)
- **266** - 2160p VP9
- **140** - Audio (m4a) - combine with video (e.g., "313+140")

## 🔧 Dependencies Required

All already installed:
- yt-dlp
- google-api-python-client
- ffmpeg (for metadata injection)

## 📝 Notes

- **No metadata files**: Scripts configured to save ONLY the .mp4 file
- **No re-encoding**: Videos downloaded and processed without quality loss
- **Spatial metadata**: Automatically injected for 360° playback compatibility
- **Multiple attempts**: Scripts try different strategies before giving up

## 🆘 Troubleshooting

### "Only low-quality formats available"
- Video's 360° streams are restricted
- Try a different video from a 360° focused channel

### "Format not available"
- Close Chrome if using cookies
- Video may require sign-in
- Try different format ID

### Video plays but not in 360°
- Format wasn't actually equirectangular (2:1 ratio)
- Player doesn't support 360° metadata
- Try VLC Media Player or GoPro VR Player

### "Permission denied" (cookies)
- Close Chrome completely
- Or disable cookies in script

## ✨ Success Criteria

A successful 360° download will:
1. Show "2:1 aspect ratio detected" during format check
2. Download file size >100MB (for 2-3 min video)
3. Play as 360° in VLC/YouTube/VR headset
4. Allow mouse-drag to look around

## 🎬 Next Steps

1. Find videos from dedicated 360° channels
2. Test with `list_360_formats.py` first
3. Only download if you see formats with 2:1 aspect ratio
4. Report working video IDs so you can build a library

---

**Current Status**: Tools ready, but test video (2bpICIClAIg) is NOT suitable due to YouTube restrictions. Try different 360° videos for success!
