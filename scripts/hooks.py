#!/usr/bin/env python3
"""
cc-sound-notifications — Hook Handler
======================================
Claude Code plugin hook handler for event-driven sound notifications.
Supports Windows (winsound) and macOS (afplay).

Usage: configured via plugin's hooks.json, invoked automatically by Claude Code.
Agent mode: use --agent=<name> for agent-specific sounds.
"""

import sys
import json
import os
import platform
import re
import argparse
from pathlib import Path

# Windows-only module for playing WAV files
try:
    import winsound
except ImportError:
    winsound = None

# ===== PATH INITIALIZATION =====
# All paths use CLAUDE_PLUGIN_ROOT for plugin portability
PLUGIN_ROOT = Path(os.environ.get("CLAUDE_PLUGIN_ROOT", Path(__file__).resolve().parent.parent))
SOUNDS_DIR = PLUGIN_ROOT / "sounds"
CONFIG_DIR = PLUGIN_ROOT / "config"

# ===== HOOK EVENT TO SOUND FOLDER MAPPING =====
HOOK_SOUND_MAP = {
    "PreToolUse": "pretooluse",
    "PermissionRequest": "permissionrequest",
    "PostToolUse": "posttooluse",
    "PostToolUseFailure": "posttoolusefailure",
    "PostToolBatch": "posttoolbatch",
    "UserPromptSubmit": "userpromptsubmit",
    "Notification": "notification",
    "MessageDisplay": "messagedisplay",
    "Stop": "stop",
    "SubagentStart": "subagentstart",
    "SubagentStop": "subagentstop",
    "PreCompact": "precompact",
    "PostCompact": "postcompact",
    "SessionStart": "sessionstart",
    "SessionEnd": "sessionend",
    "Setup": "setup",
    "TeammateIdle": "teammateidle",
    "TaskCreated": "taskcreated",
    "TaskCompleted": "taskcompleted",
    "ConfigChange": "configchange",
    "WorktreeCreate": "worktreecreate",
    "WorktreeRemove": "worktreeremove",
    "InstructionsLoaded": "instructionsloaded",
    "Elicitation": "elicitation",
    "ElicitationResult": "elicitationresult",
    "StopFailure": "stopfailure",
    "CwdChanged": "cwdchanged",
    "FileChanged": "filechanged",
    "PermissionDenied": "permissiondenied",
}

# ===== AGENT HOOK EVENT TO SOUND FOLDER MAPPING =====
AGENT_HOOK_SOUND_MAP = {
    "PreToolUse": "agent_pretooluse",
    "PostToolUse": "agent_posttooluse",
    "PermissionRequest": "agent_permissionrequest",
    "PostToolUseFailure": "agent_posttoolusefailure",
    "Stop": "agent_stop",
    "SubagentStop": "agent_subagentstop",
}

# ===== BASH COMMAND PATTERNS =====
BASH_PATTERNS = [
    (r'git commit', "pretooluse-git-committing"),
]


def load_config():
    """
    Unified config loader with fallback: hooks-config.local.json → hooks-config.json → defaults.

    Returns:
        dict with config keys (e.g. 'disableSessionStartHook', 'disableLogging')
    """
    config = {}
    # Load default config first (lower priority)
    default_path = CONFIG_DIR / "hooks-config.json"
    if default_path.exists():
        try:
            with open(default_path, "r", encoding="utf-8") as f:
                config.update(json.load(f))
        except Exception:
            pass
    # Override with local config (higher priority)
    local_path = CONFIG_DIR / "hooks-config.local.json"
    if local_path.exists():
        try:
            with open(local_path, "r", encoding="utf-8") as f:
                config.update(json.load(f))
        except Exception:
            pass
    return config


def get_audio_player():
    """Detect the appropriate audio player for the current platform."""
    system = platform.system()
    if system == "Darwin":
        return ["afplay"]
    elif system == "Windows":
        return ["WINDOWS"]
    else:
        return None


def play_sound(sound_name):
    """
    Play a sound file. Looks in SOUNDS_DIR/<folder>/ for matching .wav or .mp3.

    Args:
        sound_name: Name like "sessionstart" or "pretooluse-git-committing"

    Returns:
        True if sound played, False otherwise
    """
    # Security: prevent directory traversal
    if "/" in sound_name or "\\" in sound_name or ".." in sound_name:
        print(f"Invalid sound name: {sound_name}", file=sys.stderr)
        return False

    audio_player = get_audio_player()
    if not audio_player:
        return False

    is_windows = audio_player[0] == "WINDOWS"
    folder_name = sound_name.split('-')[0]
    sounds_dir = SOUNDS_DIR / folder_name

    # WAV first (both platforms), MP3 only on macOS
    extensions = ['.wav'] if is_windows else ['.wav', '.mp3']

    for ext in extensions:
        file_path = sounds_dir / f"{sound_name}{ext}"
        if not file_path.exists():
            continue
        try:
            if is_windows:
                if winsound:
                    winsound.PlaySound(str(file_path),
                                     winsound.SND_FILENAME | winsound.SND_NODEFAULT)
                    return True
                return False
            else:
                # macOS: afplay via subprocess
                import subprocess as sp
                sp.Popen(
                    audio_player + [str(file_path)],
                    stdout=sp.DEVNULL,
                    stderr=sp.DEVNULL,
                    start_new_session=True,
                )
                return True
        except Exception as e:
            print(f"Error playing {file_path.name}: {e}", file=sys.stderr)
            return False

    return False


def is_hook_disabled(event_name, config=None):
    """Check if a hook is disabled. Uses preloaded config if provided."""
    if config is None:
        config = load_config()
    config_key = f"disable{event_name}Hook"
    return config.get(config_key, False)


def is_logging_disabled(config=None):
    """Check if logging is disabled. Uses preloaded config if provided."""
    if config is None:
        config = load_config()
    return config.get("disableLogging", False)


def log_hook_data(hook_data, agent_name=None):
    """Log hook data to hooks-log.jsonl for debugging."""
    config = load_config()
    if is_logging_disabled(config):
        return
    try:
        logs_dir = PLUGIN_ROOT / "logs"
        logs_dir.mkdir(parents=True, exist_ok=True)
        log_entry = hook_data.copy()
        log_entry.pop("transcript_path", None)
        log_entry.pop("cwd", None)
        if agent_name:
            log_entry["invoked_by_agent"] = agent_name
        log_path = logs_dir / "hooks-log.jsonl"
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")
    except Exception:
        pass


def detect_bash_command_sound(command):
    """Detect special bash commands and return corresponding sound name."""
    if not command:
        return None
    for pattern, sound_name in BASH_PATTERNS:
        if re.search(pattern, command.strip()):
            return sound_name
    return None


def get_sound_name(hook_data, agent_name=None):
    """Determine which sound to play based on hook event and context."""
    event_name = hook_data.get("hook_event_name", "")
    tool_name = hook_data.get("tool_name", "")

    if agent_name:
        return AGENT_HOOK_SOUND_MAP.get(event_name)

    if event_name == "PreToolUse" and tool_name == "Bash":
        command = hook_data.get("tool_input", {}).get("command", "")
        special = detect_bash_command_sound(command)
        if special:
            return special

    return HOOK_SOUND_MAP.get(event_name)


def parse_arguments():
    parser = argparse.ArgumentParser(description="cc-sound-notifications hook handler")
    parser.add_argument("--agent", type=str, default=None,
                       help="Agent name for agent-specific sounds")
    return parser.parse_args()


def main():
    try:
        args = parse_arguments()
        stdin_content = sys.stdin.read().strip()
        if not stdin_content:
            sys.exit(0)

        input_data = json.loads(stdin_content)
        config = load_config()
        log_hook_data(input_data, agent_name=args.agent)

        event_name = input_data.get("hook_event_name", "")
        if not args.agent and is_hook_disabled(event_name, config):
            sys.exit(0)

        sound_name = get_sound_name(input_data, agent_name=args.agent)
        if sound_name:
            play_sound(sound_name)

        sys.exit(0)
    except json.JSONDecodeError:
        sys.exit(0)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(0)


if __name__ == "__main__":
    main()
