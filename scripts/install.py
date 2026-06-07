#!/usr/bin/env python3
"""
cc-sound-notifications — Install Wizard
========================================
Post-install setup: platform check, permission snippet reminder, optional sound generation.

Run automatically after plugin installation, or manually:
    python ${CLAUDE_PLUGIN_ROOT}/scripts/install.py
"""

import sys
import os
import platform
from pathlib import Path

PLUGIN_ROOT = Path(os.environ.get("CLAUDE_PLUGIN_ROOT", Path(__file__).resolve().parent.parent))


def check_platform():
    """Verify platform support."""
    system = platform.system()
    if system == "Windows":
        print("✅ Windows — will use winsound for playback")
        return True
    elif system == "Darwin":
        print("✅ macOS — will use afplay for playback")
        return True
    else:
        print(f"⚠️  {system} is not fully supported. Sound playback may not work.")
        print("   Only Windows and macOS are tested.")
        return False


def show_permission_notice():
    """Show the settings merge instructions."""
    print()
    print("─" * 60)
    print("📋 IMPORTANT: Add this line to your project's .claude/settings.json")
    print("   under permissions.allow array:")
    print()
    print(f'   "Bash(python ${{CLAUDE_PLUGIN_ROOT}}/scripts/hooks.py)"')
    print()
    print("   Without this, Claude Code will ask permission for every sound.")
    print("─" * 60)


def offer_sound_generation():
    """Ask if user wants to generate full sound set now."""
    api_key = os.environ.get("ELEVENLABS_API_KEY")
    print()
    print(f"🎤 Core sounds (7 events): READY")
    print(f"   Full sound set (30+ events): {'🔑 API key configured' if api_key else '⚙️  needs ElevenLabs API key'}")
    print()
    if api_key:
        answer = input("   Generate full sound set now? (y/n): ").strip().lower()
        if answer == 'y':
            import subprocess as sp
            gen_script = PLUGIN_ROOT / "scripts" / "generate-sounds.py"
            sp.run([sys.executable, str(gen_script)])
    else:
        print("   To generate full sounds:")
        print("   1. Get API key: https://elevenlabs.io/app/settings/api-keys")
        print("   2. Configure: claude plugin config cc-sound-notifications")
        print("   3. Run: python ${CLAUDE_PLUGIN_ROOT}/scripts/generate-sounds.py")


def main():
    print()
    print("═" * 60)
    print("  cc-sound-notifications v1.0.0 — Install Wizard")
    print("═" * 60)
    check_platform()
    show_permission_notice()
    offer_sound_generation()
    print()
    print("✅ Setup complete! Restart Claude Code to hear the sounds.")
    print()


if __name__ == "__main__":
    main()
