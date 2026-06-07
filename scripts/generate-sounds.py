#!/usr/bin/env python3
"""
cc-sound-notifications — Sound Generator
=========================================
Generates TTS audio files for all hook events using ElevenLabs API.
Supports Chinese (zh) and English (en) voices.

Usage:
    python generate-sounds.py                    # uses language from userConfig
    python generate-sounds.py --language zh      # Chinese
    python generate-sounds.py --language en      # English

Environment:
    ELEVENLABS_API_KEY — set via plugin userConfig or manually
    CLAUDE_PLUGIN_ROOT  — set automatically by Claude Code
"""

import sys
import os
import json
import argparse
from pathlib import Path

# ===== PATH INITIALIZATION =====
PLUGIN_ROOT = Path(os.environ.get("CLAUDE_PLUGIN_ROOT", Path(__file__).resolve().parent.parent))
SOUNDS_DIR = PLUGIN_ROOT / "sounds"
PROMPTS_DIR = PLUGIN_ROOT / "prompts"

# ElevenLabs voice settings
VOICE_ID = "21m00Tcm4TlvDq8ikWAM"  # Rachel — warm, natural, supports multilingual
MODEL_ID = "eleven_multilingual_v2"
VOICE_SETTINGS = {
    "stability": 0.5,
    "similarity_boost": 0.75,
}


def print_step(current, total, event_name, status):
    """Print progress: [X/N] event_name ✅/⏭️"""
    emoji = "✅" if status == "ok" else "⏭️"
    print(f"[{current}/{total}] {event_name} {emoji}")


def main():
    parser = argparse.ArgumentParser(description="Generate TTS sounds for cc-sound-notifications")
    parser.add_argument("--language", type=str, default=None,
                       choices=["zh", "en"],
                       help="Prompt language (zh/en). Defaults to 'zh'.")
    args = parser.parse_args()

    # Determine language
    lang = args.language or os.environ.get("CC_SOUND_LANG", "zh")
    prompts_file = PROMPTS_DIR / f"{lang}.json"
    if not prompts_file.exists():
        print(f"❌ Prompt file not found: {prompts_file}", file=sys.stderr)
        sys.exit(1)

    # Check API key
    api_key = os.environ.get("ELEVENLABS_API_KEY")
    if not api_key:
        print("❌ ELEVENLABS_API_KEY not set.")
        print("   Get your free API key at: https://elevenlabs.io/app/settings/api-keys")
        print("   Then run: set ELEVENLABS_API_KEY=your-key   (Windows)")
        print("        or: export ELEVENLABS_API_KEY=your-key  (macOS)")
        print()
        print("   Or configure via plugin: claude plugin config cc-sound-notifications")
        sys.exit(1)

    # Load prompts
    with open(prompts_file, "r", encoding="utf-8") as f:
        prompts = json.load(f)

    total = len(prompts)
    print(f"🎤 Generating {total} sounds (language: {lang})...")
    print(f"   Voice: Rachel | Model: eleven_multilingual_v2")
    print()

    # Install elevenlabs if needed
    try:
        from elevenlabs import ElevenLabs
    except ImportError:
        print("📦 Installing elevenlabs package...")
        import subprocess as sp
        sp.check_call([sys.executable, "-m", "pip", "install", "elevenlabs", "-q"])
        from elevenlabs import ElevenLabs

    client = ElevenLabs(api_key=api_key)

    generated = 0
    skipped = 0

    for i, (event_name, prompt_text) in enumerate(prompts.items(), 1):
        # Agent sounds go to agent_* folders, others to their own folders
        folder_name = event_name.split('_')[0] if event_name.startswith('agent_') else event_name
        event_dir = SOUNDS_DIR / folder_name
        event_dir.mkdir(parents=True, exist_ok=True)
        mp3_path = event_dir / f"{event_name}.mp3"

        if mp3_path.exists():
            print_step(i, total, event_name, "skip")
            skipped += 1
            continue

        try:
            # Generate MP3 via ElevenLabs
            audio_generator = client.text_to_speech.convert(
                voice_id=VOICE_ID,
                model_id=MODEL_ID,
                text=prompt_text,
                voice_settings=VOICE_SETTINGS,
            )
            audio_bytes = b"".join(audio_generator)
            with open(mp3_path, "wb") as f:
                f.write(audio_bytes)

            # Convert to WAV for Windows compatibility
            wav_path = event_dir / f"{event_name}.wav"
            try:
                from pydub import AudioSegment
                audio = AudioSegment.from_mp3(str(mp3_path))
                audio.export(str(wav_path), format="wav")
            except ImportError:
                print("   ⚠️  pydub not installed, skipping WAV conversion. Run: pip install pydub")
            except Exception as e:
                print(f"   ⚠️  WAV conversion failed: {e}")

            print_step(i, total, event_name, "ok")
            generated += 1

        except Exception as e:
            print(f"[{i}/{total}] {event_name} ❌ Error: {e}")

    print()
    print(f"✅ Done! Generated {generated} new sounds, {skipped} already existed.")
    if generated > 0:
        print(f"   Sounds saved to: {SOUNDS_DIR}")


if __name__ == "__main__":
    main()
