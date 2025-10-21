# Liturgy Training Guide

Complete guide for fine-tuning Whisper AI with liturgical content.

## Why Fine-Tune Whisper?

Fine-tuning Whisper AI improves:
- **Recognition** of religious terms and liturgical vocabulary
- **Accuracy** of specialized theological language transcription
- **Understanding** of proper names (saints, biblical figures)
- **Context** awareness for ecclesiastical phrases
- **Pronunciation** variants in liturgical Latin, Greek, or other languages

**Note:** You're fine-tuning the speech recognition (Whisper AI), not the voice synthesis (Piper TTS). This helps Whisper better understand and transcribe liturgical content before it gets translated.

## Requirements

- 1-10 hours of recorded audio (more is better)
- Audio files with corresponding transcripts
- GPU for training (NVIDIA with CUDA, 8GB+ VRAM)
- Python packages: transformers, datasets, accelerate
- Patience (training takes several hours to days)

## Step-by-Step Process

### 1. Prepare Your Liturgy Text

Create a text file with your liturgical content:

**liturgy.txt:**
```
In the name of the Father, and of the Son, and of the Holy Spirit.
The Lord be with you.
And with your spirit.
Let us pray...
```

**Tips:**
- Clean, well-formatted text
- One sentence per line or paragraph
- Include common phrases and responses
- Total 2000+ sentences recommended

### 2. Generate Training Dataset

```bash
source venv/bin/activate
python -m src.fine_tuning prepare --input liturgy.txt --name church_liturgy
```

This creates:
- `training_data/church_liturgy/metadata.csv` - List of sentences
- `training_data/church_liturgy/INSTRUCTIONS.txt` - Recording guide

### 3. Record Audio Files

Record audio of people speaking the liturgical text in English (or your source language).

**Recording Settings:**
- Format: WAV
- Sample Rate: **16000 Hz** (Whisper's native rate)
- Channels: Mono (1)
- Bit Depth: 16-bit PCM

**Recording Tips:**
- Use a good USB microphone
- Record in a quiet room
- Maintain consistent distance from mic
- Speak naturally, not too fast or slow
- Keep consistent volume level
- Take breaks to avoid voice fatigue

**Recommended Tools:**
- Audacity (free, cross-platform)
- Adobe Audition
- GarageBand (macOS)
- OBS Studio (if recording from sermons/services)

### 4. Validate Dataset

Check your progress:

```bash
python -m src.fine_tuning validate --dataset training_data/church_liturgy
```

Output shows:
```
Dataset Validation Results:
Valid: True
Total files: 1500
Existing files: 1500
Completion: 100.0%
```

### 5. Install Training Dependencies

```bash
source venv/bin/activate
pip install transformers datasets accelerate
```

### 6. Start Training Setup

```bash
python -m src.fine_tuning train \
  --dataset training_data/church_liturgy \
  --base-model large-v3 \
  --language en
```

This creates:
- Training configuration in `fine_tuned_models/whisper_large-v3_liturgy_en/`
- Auto-generated training script `train.py`

### 7. Run Training

```bash
cd fine_tuned_models/whisper_large-v3_liturgy_en/
python train.py
```

**Training Time:**
- 1 hour audio + GPU: ~2-4 hours
- 5 hours audio + GPU: ~12-24 hours
- 10+ hours audio + GPU: ~2-3 days
- More data = better results but longer training

**Monitor Training:**
- Check loss values decreasing
- Evaluate Word Error Rate (WER)
- Test on validation set
- Stop when performance plateaus

### 8. Use Fine-Tuned Model

After training completes:

1. Update `src/transcription.py` to load your fine-tuned model:
```python
# In TranscriptionService.__init__
self.model = WhisperModel(
    "/path/to/fine_tuned_models/whisper_large-v3_liturgy_en",
    device=self.device,
    compute_type=self.compute_type
)
```

2. Or set in `.env`:
```env
WHISPER_MODEL=/path/to/fine_tuned_models/whisper_large-v3_liturgy_en
```

3. Restart the application and test with liturgical content

## Recording Best Practices

### Environment Setup
- Use a carpeted room (reduces echo)
- Close windows and doors
- Turn off fans, AC, electronics
- Record late night/early morning (quieter)
- Use foam panels or blankets for sound absorption

### Microphone Setup
- USB condenser microphone recommended
- Position 6-8 inches from mouth
- Slightly off-axis to reduce plosives
- Use pop filter to reduce "p" and "b" sounds
- Consistent position for all recordings

### Recording Session
- Warm up your voice first
- Record in batches of 50-100 sentences
- Take 5-minute breaks every hour
- Stay hydrated (room temperature water)
- Maintain consistent energy and tone
- Review recordings before moving on

### Post-Processing
- Normalize volume levels
- Remove silence at start/end
- Light noise reduction if needed
- Don't over-process (keep natural)

## Quality Checklist

Before training, verify:
- [ ] All audio files present (100% completion)
- [ ] Consistent sample rate (22050 Hz)
- [ ] Mono channel
- [ ] No clipping or distortion
- [ ] Clear speech, no background noise
- [ ] Proper alignment with text
- [ ] Consistent volume across files

## Training Tips

### Dataset Size Guidelines
- **Minimum:** 1 hour (~500 clips)
- **Good:** 3-5 hours (~1500-2500 clips)
- **Excellent:** 10+ hours (~5000+ clips)

### Base Model Selection
- **large-v3:** Best accuracy, slowest (recommended for fine-tuning)
- **large-v2:** Good accuracy, slower
- **medium:** Balanced accuracy/speed
- **small:** Faster but less accurate
- Choose based on your target deployment hardware

### Training Parameters
- **Epochs:** 3-5 for fine-tuning
- **Batch Size:** 8 (adjust for GPU memory)
- **Learning Rate:** 1e-5 (conservative)
- **Checkpoints:** Save every 500 steps

### Troubleshooting Training

**Loss not decreasing:**
- Check dataset quality and audio/text alignment
- Try lower learning rate
- Verify audio is 16kHz mono WAV

**Poor transcription accuracy:**
- Need more training data
- Check for audio quality issues
- May need longer training

**Overfitting:**
- Reduce training epochs
- Add more diverse data
- Use earlier checkpoint

## Example Recording Script

Use this workflow for efficient recording:

```bash
#!/bin/bash
# record_liturgy.sh

# Read metadata.jsonl and record each line
while IFS= read -r line; do
    audio_file=$(echo "$line" | jq -r '.audio')
    text=$(echo "$line" | jq -r '.text')

    echo "Record: $text"
    echo "Press Enter when ready..."
    read

    # Start recording at 16kHz mono (using arecord on Linux)
    arecord -f S16_LE -r 16000 -c 1 -d 10 "training_data/church_liturgy/$audio_file"

    echo "Recorded: $audio_file"
    echo ""
done < training_data/church_liturgy/metadata.jsonl
```

## After Fine-Tuning

Test your model:
1. Use it in the translation system
2. Listen carefully to output
3. Note any mispronunciations
4. Consider additional training data for problem areas

## Resources

- [Whisper Fine-tuning Guide](https://huggingface.co/blog/fine-tune-whisper)
- [Hugging Face Transformers](https://huggingface.co/docs/transformers)
- [Whisper Model Documentation](https://github.com/openai/whisper)
- [Audio Recording Tips](https://wiki.audacityteam.org/wiki/Recording_Tips)

## Community Examples

Share your trained models:
- Create liturgy_voices/ directory
- Share with church/community
- Contribute to open-source repository

## Need Help?

Common issues:
- Recording quality problems → See Recording Best Practices
- Training errors → Check Piper documentation
- Model quality issues → Try more data or different base model

---

**Remember:**
- Quality over quantity! Clean, well-transcribed audio is essential
- Fine-tuning Whisper helps it recognize liturgical terms correctly
- This improves transcription BEFORE translation happens
- Better transcription = better translation = better final output
