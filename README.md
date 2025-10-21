# AI RTMP Translation

Real-time audio translation system that receives RTMP streams with video and audio, translates the audio from English to other languages, and outputs a new RTMP stream with translated audio using AI-powered realistic voices.

## Features

- Real-time RTMP stream processing with auto-reconnection
- Audio extraction (video is dropped)
- Speech-to-text using Whisper AI (configurable model size)
- Multi-language translation support
- AI text-to-speech using Google TTS
- Web-based control interface
- Custom fine-tuning capability for liturgical content
- Continuous audio streaming (no gaps or timeouts)
- Word replacement/correction system for improved accuracy

## Supported Languages

- French (fr)
- Spanish (es)
- German (de)
- Italian (it)
- Portuguese (pt)
- Russian (ru)
- Japanese (ja)
- Korean (ko)
- Chinese (zh-cn)
- Arabic (ar)
- Hindi (hi)
- Polish (pl)
- Dutch (nl)
- Turkish (tr)

## Architecture

```
RTMP Input (Video + Audio)
    ↓
Audio Extraction (Drop Video)
    ↓
Whisper AI Transcription (English → Text)
    ↓
Word Replacement/Correction (Optional)
    ↓
Translation (Text → Target Language)
    ↓
Google TTS (Text → Audio with realistic voice)
    ↓
RTMP Output (Continuous Audio Stream)
```

## Requirements

- Python 3.8+
- FFmpeg
- RTMP server (nginx-rtmp or MediaMTX)
- At least 8GB RAM (16GB recommended)
- Optional: GPU for faster processing

## Installation

### 1. Install System Dependencies

**macOS:**
```bash
brew install ffmpeg
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install ffmpeg
```

### 2. Install RTMP Server

**Option A: MediaMTX (Recommended)**
```bash
# macOS (Homebrew)
brew install mediamtx

# Or download from https://github.com/bluenviron/mediamtx/releases
```

**Create MediaMTX configuration file** (`mediamtx.yml`):
```yaml
rtmpAddress: :1935
paths:
  live/input:
    source: publisher
  live/output:
    source: publisher
```

**Option B: nginx-rtmp**
```bash
# macOS
brew install nginx-full --with-rtmp-module

# Linux
sudo apt install nginx libnginx-mod-rtmp
```

### 3. Install Python Dependencies

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install additional TTS dependency
pip install gTTS

# For ARM64 Macs, install espeak-ng (required dependency)
brew install espeak-ng
```

### 4. Configure Environment

```bash
cp .env.example .env
# Edit .env with your settings
```

## Usage

### Starting the System

1. **Start RTMP Server**
   ```bash
   # If using MediaMTX
   ./mediamtx
   ```

2. **Start Translation Service**
   ```bash
   python app.py
   ```

3. **Open Web Interface**
   - Navigate to `http://localhost:5000`
   - Click "Initialize" to load AI models (takes 1-2 minutes)
   - Select target language and voice gender
   - Click "Start Translation"

### Streaming to the System

**Using OBS Studio:**
1. Settings → Stream
2. Service: Custom
3. Server: `rtmp://localhost:1935/live`
4. Stream Key: `input`

**Using FFmpeg:**
```bash
ffmpeg -i input.mp4 -c:v copy -c:a aac -f flv rtmp://localhost:1935/live/input
```

### Receiving Translated Output

**In OBS Studio:**
1. Add Source → Media Source
2. Uncheck "Local File"
3. Input: `rtmp://localhost:1935/live/output`

**Using VLC:**
```bash
vlc rtmp://localhost:1935/live/output
```

**Using FFmpeg:**
```bash
ffplay rtmp://localhost:1935/live/output
```

## Fine-Tuning with Liturgy Documents

The system supports fine-tuning **Whisper AI** with custom liturgical content for better recognition of religious terminology and specialized vocabulary. This improves transcription accuracy of liturgical terms before translation.

### 1. Prepare Dataset from Liturgy Text

```bash
python -m src.fine_tuning prepare --input liturgy.txt --name my_liturgy
```

This creates a dataset in `training_data/my_liturgy/` with:
- `metadata.jsonl` - List of sentences with audio file mappings
- `INSTRUCTIONS.txt` - Detailed recording instructions
- `sentences.txt` - Easy-to-read list of all sentences

### 2. Record Audio Files

For each sentence in `metadata.jsonl`:
- Record clear audio speaking the English text (16000 Hz, mono, WAV format)
- Save as specified filename in the `audio/` subdirectory
- Aim for 1-10 hours of audio (more is better)

**Recording Tips:**
- Use a good quality microphone
- Record in a quiet environment
- Include various speakers if possible (more robust training)
- Speak naturally at normal pace with clear pronunciation

### 3. Validate Dataset

```bash
python -m src.fine_tuning validate --dataset training_data/my_liturgy
```

Shows completion percentage and total audio hours.

### 4. Install Training Dependencies

```bash
pip install transformers datasets accelerate
```

### 5. Start Fine-Tuning Setup

```bash
python -m src.fine_tuning train \
  --dataset training_data/my_liturgy \
  --base-model large-v3 \
  --language en
```

This generates training configuration and a `train.py` script in `fine_tuned_models/`.

### 6. Run Training

```bash
cd fine_tuned_models/whisper_large-v3_liturgy_en/
python train.py
```

**Note:** Fine-tuning Whisper requires:
- GPU (NVIDIA with CUDA, 8GB+ VRAM)
- PyTorch and transformers library
- Several hours to days of training time depending on dataset size

### 7. Using Fine-Tuned Model

After training, update your `.env` file:
```env
WHISPER_MODEL=/path/to/fine_tuned_models/whisper_large-v3_liturgy_en
```

Or modify `src/transcription.py` to load your custom model directly.

## Configuration

Edit `.env` file to customize:

```env
# RTMP URLs
RTMP_INPUT_URL=rtmp://localhost:1935/live/input
RTMP_OUTPUT_URL=rtmp://localhost:1935/live/output

# Whisper model size (tiny, base, small, medium, large-v2, large-v3)
WHISPER_MODEL=large-v3

# Processing device (cpu, cuda)
WHISPER_DEVICE=cpu

# Audio chunk duration (seconds)
AUDIO_CHUNK_DURATION=3

# Default language
DEFAULT_TARGET_LANGUAGE=fr
```

## API Endpoints

The web interface uses these REST API endpoints:

- `POST /api/initialize` - Initialize pipeline and load models
- `POST /api/start` - Start translation pipeline
- `POST /api/stop` - Stop translation pipeline
- `POST /api/settings` - Update language/voice settings
- `GET /api/status` - Get current pipeline status
- `GET /api/languages` - Get supported languages

## Performance Optimization

### Reducing Latency
For real-time translation with minimal delay:
- Use `WHISPER_MODEL=base` or `tiny` (faster but less accurate)
- Set `AUDIO_CHUNK_DURATION=2` (shorter chunks = faster response)
- Use `WHISPER_COMPUTE_TYPE=int8` for reduced memory usage

**Recommended settings for low latency:**
```env
WHISPER_MODEL=base
AUDIO_CHUNK_DURATION=2
WHISPER_COMPUTE_TYPE=int8
```

### CPU-Only Systems
- Use `WHISPER_MODEL=base` or `small` for faster processing
- Set `WHISPER_COMPUTE_TYPE=int8` for reduced memory usage
- Expected latency: 3-5 seconds per chunk

### GPU Systems
- Set `WHISPER_DEVICE=cuda` (NVIDIA)
- Use `WHISPER_COMPUTE_TYPE=float16` for better accuracy
- Can use `medium` or `large-v3` model for best quality
- Expected latency: 1-3 seconds per chunk

## Troubleshooting

### RTMP Stream Disconnects Every Few Seconds
**Solution:** Ensure MediaMTX is using the configuration file:
1. Create `mediamtx.yml` in the project directory with the paths configured
2. Restart MediaMTX - it should show "configuration loaded from mediamtx.yml"
3. Verify paths `live/input` and `live/output` are configured

### Output Stream Times Out in VLC
**Solution:** The continuous streaming fix keeps the connection alive:
- The system now sends silence when no translation is available
- Restart Flask app to apply the fix
- The output stream should stay connected indefinitely

### No audio in output stream
- Check RTMP server is running with proper configuration
- Verify OBS is streaming to `rtmp://localhost:1935/live/input`
- Check Flask logs for TTS synthesis errors
- Ensure pipeline is initialized and started

### Slow processing/lag (5+ seconds delay)
**Solutions:**
- Reduce Whisper model size: `WHISPER_MODEL=base` or `tiny`
- Decrease audio chunk duration: `AUDIO_CHUNK_DURATION=2`
- Use GPU if available
- Check TTS is working (should see "Synthesized X samples" in logs)

### Translation errors
- Ensure input audio has clear speech
- Check source language is set correctly
- Try adjusting chunk duration
- Use word replacement feature to correct common mistakes

## Project Structure

```
ai-rtmp-translation/
├── src/
│   ├── config.py           # Configuration management
│   ├── rtmp_handler.py     # RTMP input/output handling
│   ├── transcription.py    # Whisper AI transcription
│   ├── translation.py      # Translation service
│   ├── tts_service.py      # Piper TTS integration
│   ├── pipeline.py         # Main orchestrator
│   └── fine_tuning.py      # Model fine-tuning tools
├── templates/
│   └── index.html          # Web interface
├── models/                 # AI models directory
├── liturgy_data/          # Liturgy documents
├── training_data/         # Fine-tuning datasets
├── fine_tuned_models/     # Custom trained models
├── app.py                 # Flask web application
├── requirements.txt       # Python dependencies
├── .env.example          # Environment template
└── README.md             # This file
```

## Technical Details

### Whisper AI
- Model: Large V3 (best quality) or configurable
- Language: English source (configurable)
- VAD (Voice Activity Detection) enabled
- Beam search for better accuracy
- **Can be fine-tuned** for specialized vocabulary (liturgical terms, etc.)

### Translation
- Service: Google Translate (via deep-translator)
- Offline alternative: Can be replaced with local models
- Supports 15+ languages

### Google TTS (gTTS)
- Cloud-based text-to-speech
- High-quality natural voices
- Supports all target languages
- 22050 Hz sample rate output
- No local model downloads required

### RTMP Processing
- Audio extraction using FFmpeg
- Video stream dropped
- PCM 16-bit audio processing
- AAC encoding for output

## Credits

- **Whisper AI** by OpenAI
- **Piper TTS** by Rhasspy
- **faster-whisper** by Guillaume Klein
- **FFmpeg** for media processing

## License

MIT License - See LICENSE file for details

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review logs in the console
3. Open an issue on GitHub

## Future Enhancements

- [ ] Support for multiple simultaneous streams
- [ ] Real-time latency optimization
- [ ] Voice cloning from audio samples
- [ ] Offline translation models
- [ ] Docker containerization
- [ ] REST API for programmatic control
- [ ] WebRTC support for lower latency
