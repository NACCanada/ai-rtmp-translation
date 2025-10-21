# Quick Start Guide

Get up and running with AI RTMP Translation in 5 minutes!

## Prerequisites

- macOS or Linux
- Python 3.8 or higher
- Internet connection (for downloading models)

## Installation

### 1. Run Setup Script

```bash
chmod +x setup.sh
./setup.sh
```

This will:
- Check system requirements
- Create virtual environment
- Install Python dependencies
- Create necessary directories

### 2. Install RTMP Server

**MediaMTX (Easiest):**

Download from [MediaMTX Releases](https://github.com/bluenviron/mediamtx/releases)

```bash
# Extract and run
./mediamtx
```

Keep this terminal window open.

## Running the System

### 1. Start the Translation Service

In a new terminal:

```bash
source venv/bin/activate
python app.py
```

### 2. Open Web Interface

Open your browser and go to: `http://localhost:5000`

### 3. Initialize the System

1. Click **"Initialize"** button
2. Wait 1-2 minutes for models to load
3. Select your target language (e.g., French)
4. Choose voice gender (Male/Female)
5. Click **"Start Translation"**

## Testing with OBS Studio

### Send Stream to System (OBS Input)

1. Open OBS Studio
2. Go to **Settings → Stream**
3. Set:
   - Service: **Custom**
   - Server: `rtmp://localhost:1935/live`
   - Stream Key: `input`
4. Click **Start Streaming**

### View Translated Output (OBS Output)

1. In OBS, add a new source: **Media Source**
2. Uncheck **"Local File"**
3. Set Input to: `rtmp://localhost:1935/live/output`
4. Click **OK**

You should now see/hear the translated audio!

## Testing with FFmpeg

### Send test video:
```bash
ffmpeg -re -i test_video.mp4 -c:v copy -c:a aac -f flv rtmp://localhost:1935/live/input
```

### Play translated output:
```bash
ffplay rtmp://localhost:1935/live/output
```

## Troubleshooting

### "Connection refused" error
- Make sure MediaMTX/RTMP server is running
- Check RTMP ports (default: 1935)

### Slow processing
- In `.env`, change `WHISPER_MODEL=medium` (faster)
- Reduce `AUDIO_CHUNK_DURATION=2`

### No output audio
- Check web interface shows "Running" status
- Verify input stream has audio
- Check console for errors

## What's Next?

- Try different languages and voices
- Read full [README.md](README.md) for advanced features
- Learn about [fine-tuning with liturgy](README.md#fine-tuning-with-liturgy-documents)

## System Architecture

```
Your Source (OBS/FFmpeg)
    ↓
rtmp://localhost:1935/live/input
    ↓
[AI Translation System]
  • Extract audio
  • Transcribe (Whisper AI)
  • Translate to target language
  • Synthesize with AI voice
    ↓
rtmp://localhost:1935/live/output
    ↓
Your Destination (OBS/VLC/FFmpeg)
```

## Default Settings

- **Input:** `rtmp://localhost:1935/live/input`
- **Output:** `rtmp://localhost:1935/live/output`
- **Source Language:** English
- **Target Language:** French (changeable)
- **Voice:** Female (changeable)
- **Whisper Model:** Large-v3 (best quality)

## Need Help?

Check the main [README.md](README.md) for:
- Detailed configuration options
- Fine-tuning instructions
- API documentation
- Troubleshooting guide
