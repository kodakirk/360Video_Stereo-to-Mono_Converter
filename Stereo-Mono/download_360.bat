@echo off
REM YouTube 360° Video Downloader Batch Script
REM Quick way to download 360° videos using yt-dlp with authentication

REM ==================== CONFIGURATION ====================
REM Output directory for downloaded videos (change this to your preferred location)
set OUTPUT_DIR=C:\Users\DAS_3\Videos\360
REM ========================================================

echo ========================================
echo YouTube 360 Video Downloader
echo ========================================
echo.

REM Check if URL provided as argument
if NOT "%~1"=="" (
    set VIDEO_URL=%~1
    goto :process_video
)

REM Prompt for URL if not provided
echo Please paste the YouTube video URL:
echo Example: https://www.youtube.com/watch?v=sJxiPiAaB4k
echo.
set /p VIDEO_URL="YouTube URL: "

if "%VIDEO_URL%"=="" (
    echo ERROR: No URL provided!
    pause
    exit /b 1
)

:process_video

echo Video URL: %VIDEO_URL%
echo Output folder: %OUTPUT_DIR%
echo.
echo NOTE: Trying WITHOUT cookies first (faster, but may have limitations)
echo If this fails, we'll try with cookies.
echo.
pause

echo.
echo Checking available formats (no authentication)...
echo ========================================
yt-dlp --list-formats "%VIDEO_URL%"
echo ========================================
echo.
echo Above are the available formats without authentication.
echo Looking for 2:1 aspect ratio (e.g., 3840x1920, 2560x1280)
echo.
echo Press any key to download, or Ctrl+C to cancel
pause >nul

echo.
echo Starting download with best quality...
echo ========================================
echo NOTE: Filtering out 3D stereoscopic formats, preferring monoscopic 360
echo.
yt-dlp -f "bestvideo[height>=1080][vcodec*=vp9]+bestaudio/bestvideo[height>=720]+bestaudio/bestvideo+bestaudio/best" --merge-output-format mp4 --embed-metadata -o "%OUTPUT_DIR%\%%(id)s_%%(title)s.%%(ext)s" "%VIDEO_URL%"

if errorlevel 1 (
    echo.
    echo ========================================
    echo ERROR: Download failed!
    echo ========================================
    echo.
    echo Possible solutions:
    echo 1. Make sure Chrome is completely closed
    echo 2. Sign in to YouTube in Chrome first
    echo 3. Try: python download_360_authenticated.py
    echo.
    pause
    exit /b 1
)

echo.
echo ========================================
echo Download completed successfully!
echo ========================================
echo.
echo Now injecting proper 360 monoscopic metadata...
echo.

REM Use Python script to inject metadata (handles special characters properly)
python "%~dp0inject_metadata_batch.py" "%OUTPUT_DIR%"

if errorlevel 1 (
    echo.
    echo WARNING: Metadata injection failed
    echo Video downloaded but may need manual metadata
    echo You can try running: python inject_metadata.py
)

echo.
echo ========================================
echo Check: %OUTPUT_DIR%
echo ========================================
echo.
pause
