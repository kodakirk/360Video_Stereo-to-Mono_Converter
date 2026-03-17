# Stereoscopic vs Monoscopic 360° Videos

## What You're Seeing: Top-Bottom Split

If your 360° video shows **two views stacked on top of each other** (split along the equator), you have a **stereoscopic 3D** video, not a **monoscopic 2D** video.

---

## The Difference

### Monoscopic 360° (What You Probably Want)
- ✅ **Single 360° panorama** - one continuous view
- ✅ **Aspect ratio: 2:1** (e.g., 3840x1920, 2560x1280)
- ✅ **No split** - seamless 360° experience
- ✅ **Standard 360° video** - what most people expect

**Looks like:** Normal 360° video that you can look around in

### Stereoscopic 360° (What You Got)
- 👁️ **Two 360° panoramas** - one for each eye (3D effect)
- 👁️ **Aspect ratio: 1:1 or close** (e.g., 3840x3840, 2048x2048)
- 👁️ **Top-bottom split:**
  - **Top half:** Left eye view
  - **Bottom half:** Right eye view
- 👁️ **For VR headsets** - creates depth perception

**Looks like:** Two separate 360° views stacked on top of each other

---

## Why This Happened

YouTube has BOTH types of 360° videos:

1. **Monoscopic**: Regular 360° videos (most common)
2. **Stereoscopic**: 3D 360° videos for VR headsets

When you downloaded, you got a **stereoscopic** version instead of monoscopic.

---

## Solutions

### Solution 1: Download Monoscopic Version (Best)

The updated `download_360.bat` now:
- ✅ Tries to filter stereoscopic formats
- ✅ Prefers VP9 codec (usually monoscopic)
- ✅ Injects proper monoscopic metadata

**Try again:**
1. Double-click `download_360.bat`
2. Paste your video URL
3. Look at the format list - avoid formats that are ~1:1 aspect ratio
4. Let it download - should get monoscopic version

### Solution 2: Convert Stereo to Mono

If only stereoscopic is available, convert it:

1. Edit `convert_stereo_to_mono.py`
2. Set your video file path in the `CONFIGURATION` section at the top:
   ```python
   INPUT_VIDEO = r"C:\Your\Path\YOUR_FILE.mp4"
   OUTPUT_DIR = r"C:\Your\Output\Path"
   ```
3. Run: `python convert_stereo_to_mono.py`
4. Get a new file: `YOUR_FILE_monoscopic.mp4`

This will:
- Extract the top half (left eye view)
- Create proper 2:1 aspect ratio
- Inject monoscopic metadata
- Give you a normal 360° video

### Solution 3: Manual Format Selection

If you want to manually choose:

1. Run this command to see ALL formats:
   ```bash
   yt-dlp --list-formats "YOUR_VIDEO_URL"
   ```

2. Look for formats with **2:1 aspect ratio**:
   - ✅ 3840x1920 (4K monoscopic)
   - ✅ 2560x1280 (2K monoscopic)
   - ❌ 3840x3840 (4K stereoscopic - avoid!)
   - ❌ 2048x2048 (2K stereoscopic - avoid!)

3. Download specific format:
   ```bash
   yt-dlp -f "FORMAT_ID+140" --merge-output-format mp4 "YOUR_URL"
   ```

---

## How to Identify What You Have

### Check Your Downloaded Video

**Monoscopic (good):**
- File dimensions: Width = 2 × Height
- Example: 3840x1920, 2560x1280, 4096x2048
- Plays as single 360° view

**Stereoscopic (3D):**
- File dimensions: Width ≈ Height
- Example: 3840x3840, 2048x2048, 2160x2160
- Shows split top/bottom when played normally

### Quick Check Command

```bash
ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=s=x:p=0 "YOUR_VIDEO.mp4"
```

**Output:**
- `3840x1920` → Monoscopic ✅
- `3840x3840` → Stereoscopic 👁️

---

## When to Use Each Type

### Use Monoscopic When:
- Watching on computer/phone
- Sharing with others
- General 360° viewing
- YouTube upload (standard)

### Use Stereoscopic When:
- Watching in VR headset (Oculus, Vive, etc.)
- Want 3D depth perception
- Creating VR experiences
- Professional VR content

---

## Format Selection Guide

When downloading, prefer these format characteristics:

**For Monoscopic:**
```
Format: 313 (3840x1920) ✅ - Perfect monoscopic 4K
Format: 271 (2560x1280) ✅ - Perfect monoscopic 2K
Format: 308 (2880x1440) ✅ - Perfect monoscopic 1440p
```

**Avoid for Monoscopic:**
```
Format: 272 (3840x3840) ❌ - Stereoscopic 4K
Format: 315 (2048x2048) ❌ - Stereoscopic 2K
```

---

## Updated Batch File Improvements

The `download_360.bat` now includes:

1. **Better format filtering:**
   - Prefers VP9 codec (usually monoscopic)
   - Targets height >= 1080p
   - Avoids stereoscopic-only formats

2. **Automatic metadata injection:**
   - Marks video as `stereo_mode=mono`
   - Ensures proper 360° playback
   - No manual post-processing needed

3. **Format display:**
   - Shows all available formats first
   - You can see aspect ratios before download
   - Helps you verify monoscopic vs stereoscopic

---

## Common YouTube Format IDs

### Monoscopic (2:1 aspect ratio)
| Format ID | Resolution | Notes |
|-----------|------------|-------|
| 313 | 3840x1920 | Best quality VP9 4K |
| 271 | 2560x1280 | VP9 2K |
| 308 | 2880x1440 | VP9 1440p |
| 266 | 3840x2160 | AVC 4K (if equirectangular) |

### Stereoscopic (1:1 aspect ratio)
| Format ID | Resolution | Notes |
|-----------|------------|-------|
| 272 | 3840x3840 | VP9 4K 3D |
| 315 | 2048x2048 | VP9 2K 3D |

---

## Troubleshooting

### "I still get stereoscopic video"
→ The video may only be available in 3D
→ Use `convert_stereo_to_mono.py` to convert it

### "Top-bottom split won't go away"
→ Your video player may not support 360° metadata
→ Try VLC, GoPro Player, or YouTube re-upload
→ Or convert to monoscopic format

### "Video is monoscopic but still looks wrong"
→ Check metadata is properly injected
→ Use `ffprobe` to verify dimensions
→ Try different 360° player

---

## Testing Your Download

After downloading, verify:

1. **Check dimensions:**
   ```bash
   ffprobe "YOUR_VIDEO.mp4" 2>&1 | findstr /i "Stream.*Video"
   ```

2. **Look for 2:1 ratio:**
   - Width should be 2× height
   - Example: 3840×1920 ✅
   - NOT: 3840×3840 ❌

3. **Play in 360° player:**
   - VLC Media Player
   - GoPro VR Player
   - YouTube (re-upload)
   - Should show single panorama, not split

---

## Quick Reference

**Problem:** Video shows top-bottom split
**Cause:** Downloaded stereoscopic instead of monoscopic
**Solution:** Use `download_360.bat` (updated) or `convert_stereo_to_mono.py`

**Want:** Single 360° view (monoscopic)
**Look for:** 2:1 aspect ratio (e.g., 3840×1920)
**Avoid:** 1:1 aspect ratio (e.g., 3840×3840)

---

## Next Steps

1. **Try the updated batch file** - `download_360.bat`
2. **Check format list** before download - look for 2:1 ratios
3. **If you got stereoscopic**, use `convert_stereo_to_mono.py`
4. **Test in 360° player** to verify it works

The updated tools should now properly handle monoscopic vs stereoscopic videos!
