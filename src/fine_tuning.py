"""
Fine-tuning module for Whisper AI with custom liturgy documents
"""
import os
import json
import subprocess
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class WhisperFineTuner:
    """Handles fine-tuning of Whisper AI models with liturgical content"""

    def __init__(self, training_data_dir="./training_data", output_dir="./fine_tuned_models"):
        """
        Initialize fine-tuning handler

        Args:
            training_data_dir: Directory containing training data
            output_dir: Directory to save fine-tuned models
        """
        self.training_data_dir = Path(training_data_dir)
        self.output_dir = Path(output_dir)

        # Create directories
        self.training_data_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def prepare_dataset_from_liturgy(self, liturgy_text_file, output_name="liturgy_dataset"):
        """
        Prepare training dataset from liturgy text document

        Args:
            liturgy_text_file: Path to liturgy text file
            output_name: Name for the output dataset

        Returns:
            Path to prepared dataset directory
        """
        try:
            logger.info(f"Preparing Whisper training dataset from {liturgy_text_file}")

            # Read liturgy text
            with open(liturgy_text_file, 'r', encoding='utf-8') as f:
                liturgy_text = f.read()

            # Split into sentences/phrases
            sentences = self._split_into_sentences(liturgy_text)

            # Create dataset directory
            dataset_dir = self.training_data_dir / output_name
            dataset_dir.mkdir(exist_ok=True)

            # Create audio and transcript directories
            audio_dir = dataset_dir / "audio"
            audio_dir.mkdir(exist_ok=True)

            # Create metadata file for Whisper fine-tuning format
            metadata_path = dataset_dir / "metadata.jsonl"

            with open(metadata_path, 'w', encoding='utf-8') as f:
                for i, sentence in enumerate(sentences):
                    audio_filename = f"audio_{i:05d}.wav"
                    # JSON Lines format for Whisper training
                    entry = {
                        "audio": f"audio/{audio_filename}",
                        "text": sentence
                    }
                    f.write(json.dumps(entry) + '\n')

            logger.info(f"Created dataset with {len(sentences)} sentences")
            logger.info(f"Dataset saved to: {dataset_dir}")

            # Create instructions file
            instructions_path = dataset_dir / "INSTRUCTIONS.txt"
            with open(instructions_path, 'w', encoding='utf-8') as f:
                f.write("WHISPER AI FINE-TUNING DATASET PREPARATION\n")
                f.write("=" * 60 + "\n\n")
                f.write("This dataset is for fine-tuning Whisper AI to better recognize\n")
                f.write("liturgical vocabulary and phrases.\n\n")
                f.write("To complete the training dataset:\n\n")
                f.write("1. Record audio files for each sentence in metadata.jsonl\n")
                f.write("2. Save audio files as WAV format (16000 Hz, mono)\n")
                f.write("3. Place files in the 'audio/' subdirectory\n\n")
                f.write("Audio Requirements:\n")
                f.write("- Format: WAV (PCM 16-bit)\n")
                f.write("- Sample Rate: 16000 Hz (Whisper's native rate)\n")
                f.write("- Channels: Mono (1 channel)\n")
                f.write("- Quality: Clear speech, minimal background noise\n")
                f.write("- Duration: 1-30 seconds per clip\n\n")
                f.write("Dataset Size Recommendations:\n")
                f.write("- Minimum: 1 hour of audio (~500 clips)\n")
                f.write("- Good: 3-5 hours of audio (~1500-2500 clips)\n")
                f.write("- Excellent: 10+ hours of audio (~5000+ clips)\n\n")
                f.write("Recording Tips:\n")
                f.write("- Use a good microphone in a quiet environment\n")
                f.write("- Include various speakers if possible (more robust)\n")
                f.write("- Speak naturally at normal pace\n")
                f.write("- Include liturgical terms pronounced correctly\n\n")
                f.write("After recording all audio files:\n")
                f.write("1. Validate: python -m src.fine_tuning validate --dataset " + str(dataset_dir) + "\n")
                f.write("2. Train: python -m src.fine_tuning train --dataset " + str(dataset_dir) + "\n\n")
                f.write("Note: Fine-tuning Whisper requires:\n")
                f.write("- GPU with CUDA (8GB+ VRAM recommended)\n")
                f.write("- PyTorch and transformers library\n")
                f.write("- Several hours to days of training time\n")

            # Also create a simple text list for reference
            text_list_path = dataset_dir / "sentences.txt"
            with open(text_list_path, 'w', encoding='utf-8') as f:
                for i, sentence in enumerate(sentences):
                    f.write(f"{i+1}. {sentence}\n")

            return dataset_dir

        except Exception as e:
            logger.error(f"Error preparing dataset: {e}")
            raise

    def _split_into_sentences(self, text):
        """Split text into sentences for training"""
        import re

        # Split on sentence boundaries
        sentences = re.split(r'[.!?]+', text)

        # Clean and filter sentences
        cleaned_sentences = []
        for sentence in sentences:
            sentence = sentence.strip()
            # Keep sentences between 5 and 300 characters
            # Whisper works best with natural sentence-length clips
            if 5 < len(sentence) < 300:
                cleaned_sentences.append(sentence)

        return cleaned_sentences

    def validate_dataset(self, dataset_dir):
        """
        Validate that dataset is ready for training

        Args:
            dataset_dir: Path to dataset directory

        Returns:
            dict with validation results
        """
        dataset_path = Path(dataset_dir)
        metadata_path = dataset_path / "metadata.jsonl"

        if not metadata_path.exists():
            return {
                'valid': False,
                'error': 'metadata.jsonl not found'
            }

        # Read metadata
        entries = []
        with open(metadata_path, 'r', encoding='utf-8') as f:
            for line in f:
                entries.append(json.loads(line))

        total_files = len(entries)
        existing_files = 0
        missing_files = []
        total_duration = 0

        for entry in entries:
            audio_path = dataset_path / entry['audio']

            if audio_path.exists():
                existing_files += 1
                # Try to get duration
                try:
                    import wave
                    with wave.open(str(audio_path), 'rb') as wav:
                        frames = wav.getnframes()
                        rate = wav.getframerate()
                        duration = frames / float(rate)
                        total_duration += duration
                except:
                    pass
            else:
                missing_files.append(entry['audio'])

        hours = total_duration / 3600

        return {
            'valid': existing_files == total_files,
            'total_files': total_files,
            'existing_files': existing_files,
            'missing_files': missing_files[:10],  # Show first 10
            'completion_percent': (existing_files / total_files * 100) if total_files > 0 else 0,
            'total_hours': hours,
            'ready_for_training': existing_files == total_files and hours >= 1.0
        }

    def start_fine_tuning(self, dataset_dir, base_model='large-v3', language='en'):
        """
        Start fine-tuning process for Whisper

        Args:
            dataset_dir: Path to prepared dataset
            base_model: Base Whisper model to fine-tune from
            language: Source language for transcription

        Returns:
            Path to training configuration
        """
        try:
            logger.info("Starting Whisper fine-tuning process...")

            # Validate dataset first
            validation = self.validate_dataset(dataset_dir)
            if not validation['valid']:
                raise ValueError(f"Dataset validation failed: {validation}")

            if not validation['ready_for_training']:
                logger.warning(f"Dataset has only {validation['total_hours']:.1f} hours of audio")
                logger.warning("Recommended: at least 1 hour for fine-tuning")

            # Create output directory for this model
            model_name = f"whisper_{base_model}_liturgy_{language}"
            output_path = self.output_dir / model_name
            output_path.mkdir(exist_ok=True)

            logger.info(f"Fine-tuning model: {model_name}")
            logger.info(f"Dataset: {dataset_dir}")
            logger.info(f"Base model: {base_model}")
            logger.info(f"Audio hours: {validation['total_hours']:.1f}")

            # Create training config for Hugging Face transformers
            config = {
                'model_name': f'openai/whisper-{base_model}',
                'dataset_path': str(dataset_dir),
                'output_dir': str(output_path),
                'language': language,
                'training_args': {
                    'num_train_epochs': 3,
                    'per_device_train_batch_size': 8,
                    'learning_rate': 1e-5,
                    'warmup_steps': 500,
                    'save_steps': 500,
                    'eval_steps': 500,
                    'logging_steps': 100,
                    'gradient_accumulation_steps': 2,
                    'fp16': True,
                    'evaluation_strategy': 'steps',
                    'save_total_limit': 2,
                    'load_best_model_at_end': True
                }
            }

            config_path = output_path / "training_config.json"
            with open(config_path, 'w') as f:
                json.dump(config, f, indent=2)

            # Create training script
            training_script = output_path / "train.py"
            with open(training_script, 'w') as f:
                f.write(self._generate_training_script(config))

            logger.info("Training configuration saved")
            logger.info("\n" + "="*60)
            logger.info("NEXT STEPS FOR WHISPER FINE-TUNING:")
            logger.info("="*60)
            logger.info("\n1. Install required packages:")
            logger.info("   pip install transformers datasets accelerate")
            logger.info("\n2. Run the training script:")
            logger.info(f"   python {training_script}")
            logger.info("\n3. Training requirements:")
            logger.info("   - GPU with 8GB+ VRAM (NVIDIA with CUDA)")
            logger.info("   - Training time: 2-24 hours depending on dataset size")
            logger.info("   - Monitor training loss and validation metrics")
            logger.info("\n4. After training completes:")
            logger.info(f"   - Model will be saved in: {output_path}")
            logger.info("   - Update config.py to use the fine-tuned model")
            logger.info("\nNote: Fine-tuning improves recognition of liturgical terms")
            logger.info("      and specialized vocabulary in your audio.")
            logger.info("="*60 + "\n")

            return output_path

        except Exception as e:
            logger.error(f"Error starting fine-tuning: {e}")
            raise

    def _generate_training_script(self, config):
        """Generate Python training script for Whisper fine-tuning"""
        script = f'''#!/usr/bin/env python3
"""
Whisper Fine-tuning Script
Auto-generated by AI RTMP Translation
"""

import json
from datasets import load_dataset, Audio
from transformers import (
    WhisperProcessor,
    WhisperForConditionalGeneration,
    Seq2SeqTrainingArguments,
    Seq2SeqTrainer
)
import torch

print("Loading configuration...")
with open('training_config.json', 'r') as f:
    config = json.load(f)

print("Loading dataset...")
# Load your dataset (adjust as needed)
dataset = load_dataset('json', data_files={{
    'train': str(config['dataset_path'] / 'metadata.jsonl')
}})

# Cast audio column
dataset = dataset.cast_column("audio", Audio(sampling_rate=16000))

print("Loading model and processor...")
processor = WhisperProcessor.from_pretrained(config['model_name'])
model = WhisperForConditionalGeneration.from_pretrained(config['model_name'])

# Prepare dataset
def prepare_dataset(batch):
    audio = batch["audio"]
    batch["input_features"] = processor(
        audio["array"],
        sampling_rate=audio["sampling_rate"]
    ).input_features[0]
    batch["labels"] = processor.tokenizer(batch["text"]).input_ids
    return batch

print("Preparing dataset...")
dataset = dataset.map(prepare_dataset, remove_columns=dataset.column_names)

# Training arguments
training_args = Seq2SeqTrainingArguments(
    output_dir=config['output_dir'],
    **config['training_args']
)

# Trainer
trainer = Seq2SeqTrainer(
    model=model,
    args=training_args,
    train_dataset=dataset['train'],
    tokenizer=processor.feature_extractor
)

print("Starting training...")
trainer.train()

print("Saving model...")
trainer.save_model()
processor.save_pretrained(config['output_dir'])

print("Training complete!")
'''
        return script

    def list_datasets(self):
        """List available training datasets"""
        datasets = []
        for item in self.training_data_dir.iterdir():
            if item.is_dir():
                metadata_path = item / "metadata.jsonl"
                if metadata_path.exists():
                    validation = self.validate_dataset(item)
                    datasets.append({
                        'name': item.name,
                        'path': str(item),
                        'validation': validation
                    })
        return datasets

    def list_fine_tuned_models(self):
        """List available fine-tuned Whisper models"""
        models = []
        for item in self.output_dir.iterdir():
            if item.is_dir() and item.name.startswith('whisper_'):
                config_file = item / "config.json"
                if config_file.exists():
                    models.append({
                        'name': item.name,
                        'path': str(item)
                    })
        return models


def main():
    """CLI interface for fine-tuning"""
    import argparse

    parser = argparse.ArgumentParser(description='Whisper AI Fine-tuning Tool for Liturgical Content')
    subparsers = parser.add_subparsers(dest='command', help='Commands')

    # Prepare dataset command
    prepare_parser = subparsers.add_parser('prepare', help='Prepare dataset from liturgy text')
    prepare_parser.add_argument('--input', required=True, help='Path to liturgy text file')
    prepare_parser.add_argument('--name', default='liturgy_dataset', help='Dataset name')

    # Validate dataset command
    validate_parser = subparsers.add_parser('validate', help='Validate dataset')
    validate_parser.add_argument('--dataset', required=True, help='Path to dataset directory')

    # Train command
    train_parser = subparsers.add_parser('train', help='Start fine-tuning')
    train_parser.add_argument('--dataset', required=True, help='Path to dataset directory')
    train_parser.add_argument('--base-model', default='large-v3', help='Base Whisper model')
    train_parser.add_argument('--language', default='en', help='Source language')

    # List command
    subparsers.add_parser('list', help='List datasets and models')

    args = parser.parse_args()

    tuner = WhisperFineTuner()

    if args.command == 'prepare':
        dataset_dir = tuner.prepare_dataset_from_liturgy(args.input, args.name)
        print(f"\\nDataset prepared: {dataset_dir}")
        print("Check INSTRUCTIONS.txt for next steps")

    elif args.command == 'validate':
        validation = tuner.validate_dataset(args.dataset)
        print("\\nDataset Validation Results:")
        print(f"Valid: {validation['valid']}")
        print(f"Total files: {validation['total_files']}")
        print(f"Existing files: {validation['existing_files']}")
        print(f"Completion: {validation['completion_percent']:.1f}%")
        print(f"Total audio: {validation.get('total_hours', 0):.1f} hours")
        print(f"Ready for training: {validation.get('ready_for_training', False)}")

        if validation['missing_files']:
            print(f"\\nMissing files (showing first 10):")
            for file in validation['missing_files']:
                print(f"  - {file}")

    elif args.command == 'train':
        output_path = tuner.start_fine_tuning(
            args.dataset,
            args.base_model,
            args.language
        )
        print(f"\\nTraining setup complete: {output_path}")

    elif args.command == 'list':
        print("\\nAvailable Datasets:")
        for dataset in tuner.list_datasets():
            print(f"\\n  {dataset['name']}")
            print(f"    Path: {dataset['path']}")
            print(f"    Completion: {dataset['validation']['completion_percent']:.1f}%")
            print(f"    Audio: {dataset['validation'].get('total_hours', 0):.1f} hours")

        print("\\n\\nFine-tuned Models:")
        for model in tuner.list_fine_tuned_models():
            print(f"\\n  {model['name']}")
            print(f"    Path: {model['path']}")


if __name__ == '__main__':
    main()
