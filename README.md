# cc-sound-notifications 🔊

Cross-platform sound notifications for Claude Code — hear when tools run, sessions start, agents complete, and more.

**Built-in:** 7 core sounds ready out of the box.  
**Full set:** Run `generate-sounds.py` to get 30+ event sounds via ElevenLabs TTS.

## Supported Platforms

| Platform | Playback | Sound Generation |
|----------|----------|-----------------|
| Windows 10/11 | ✅ winsound | ✅ Python + ffmpeg |
| macOS | ✅ afplay | ✅ Python + ffmpeg |
| Linux | ❌ not supported | ❌ not supported |

## Quick Install

> **Important:** Claude Code plugins must be installed from a registered marketplace. You **cannot** directly run `claude plugin install <path>` — the path must first be registered as a marketplace, then the plugin installed from that marketplace. This is a two-step process:

```bash
# Step 1: Register the path as a marketplace (once per machine)
claude plugin marketplace add <path-or-url>

# Step 2: Install the plugin from the registered marketplace
claude plugin install <plugin-name>
```

### Complete Local Source Installation

For installing from source (dev/testing):

```bash
# 1. Clone the repo
git clone https://github.com/yinchangbo/cc-sound-notifications.git
cd cc-sound-notifications

# 2. Register local directory as a marketplace (in terminal, NOT /plugin command)
claude plugin marketplace add .

# 3. Install the plugin
claude plugin install cc-sound-notifications

# 4. Verify installation
claude plugin details cc-sound-notifications
```

> **Note:** The following commands must be run in a **terminal** (in Claude Code, prepend `!`), not as `/plugin` slash commands:
> - `claude plugin marketplace add` — register a marketplace
> - `claude plugin install` — install a plugin
> - `claude plugin details` — view plugin details
>
> `/plugin install` only searches already-registered remote marketplaces — it won't find local paths.

**Common pitfalls:**

| Symptom | Cause | Fix |
|---------|-------|-----|
| `claude plugin install <path>` → "not found" | Two-step process required: `marketplace add` first, then `install` | Register marketplace before installing |
| `/plugin install <path>` → "not found" | Slash command can't be used for local installs | Use terminal `! claude plugin install` |
| `Hooks (0)` | `hooks/hooks.json` missing `{ "hooks": {...} }` wrapper | Ensure format is `{ "hooks": { "EventName": [...] } }` |
| Windows/macOS incompatibility | Don't use `.cmd`/`.sh` wrapper scripts | Use `python ${CLAUDE_PLUGIN_ROOT}/scripts/hooks.py` in all hook commands |
| `bypassPermissions` still prompts | Using slash instead of terminal command | Slash commands may be restricted; use `! claude plugin ...` |

### Option A: Install from local path (recommended)

```bash
# Step 1: Register the local directory as a marketplace (run in terminal)
claude plugin marketplace add /path/to/cc-sound-notifications

# Step 2: Install the plugin
claude plugin install cc-sound-notifications
```

### Option B: Install from GitHub (after publishing)

```bash
claude plugin marketplace add yinchangbo/cc-sound-notifications
claude plugin install cc-sound-notifications
```

## Setup

### 1. Add permission (required, if not using `bypassPermissions`)

Add this line to `.claude/settings.json` → `permissions.allow`:

```json
"Bash(python ${CLAUDE_PLUGIN_ROOT}/scripts/hooks.py)"
```

> If your `settings.json` has `"defaultMode": "bypassPermissions"`, you can skip this step.

### 2. Generate full sounds (optional)

```bash
# Get free API key: https://elevenlabs.io/app/settings/api-keys
# In Claude Code, run:
/plugin configure cc-sound-notifications
# Set your elevenlabs_api_key, then:
python ${CLAUDE_PLUGIN_ROOT}/scripts/generate-sounds.py
```

For Chinese sounds: `python ${CLAUDE_PLUGIN_ROOT}/scripts/generate-sounds.py --language zh`

### 3. Restart Claude Code

That's it. You'll hear sounds on session start, tool execution, and more.

## Verify Installation

Run this to confirm hooks are registered:

```bash
claude plugin details cc-sound-notifications
```

Expected output should show **Hooks (7)**, not Hooks (0). If hooks show 0, check that `hooks/hooks.json` uses the correct format: `{ "hooks": { "EventName": [...] } }` (with the outer `"hooks"` wrapper key).

## Configuration

Disable specific sounds by creating `hooks-config.local.json` in the plugin's `config/` directory:

```json
{
  "disableSessionStartHook": false,
  "disablePreToolUseHook": true
}
```

See `config/hooks-config.json` for all available options.

## Core Sounds (built-in)

| Event | When |
|-------|------|
| SessionStart | Session begins |
| Stop | User stops Claude |
| SessionEnd | Session ends |
| PreToolUse | Before tool execution |
| PostToolUse | After tool completion |
| SubagentStart | Sub-agent launched |
| SubagentStop | Sub-agent finished |

## Uninstall

```bash
claude plugin uninstall cc-sound-notifications
# Aliases: claude plugin remove cc-sound-notifications / claude plugin rm cc-sound-notifications
```

### Manual cleanup

1. Remove the permission line you added from `.claude/settings.json` → `permissions.allow`:
   ```json
   "Bash(python ${CLAUDE_PLUGIN_ROOT}/scripts/hooks.py)"
   ```

2. (Optional) Clear plugin cache:
   - Windows: delete `%USERPROFILE%\.claude\plugins\cache\yinchangbo-cc-sound-notifications\`
   - macOS: `rm -rf ~/.claude/plugins/cache/yinchangbo-cc-sound-notifications/`

3. (Optional) Remove marketplace entry from `.claude/settings.json` → `extraKnownMarketplaces`

> **Note:** If the `uninstall` command reports a scope error, manually remove `cc-sound-notifications` from the `enabledPlugins` object in `~/.claude/settings.json`.

## License

MIT
