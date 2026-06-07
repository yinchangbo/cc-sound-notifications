# cc-sound-notifications 🔊

Claude Code 跨平台音效通知插件 — 会话启动、工具执行、子代理等事件均有语音提示。

**开箱即用：** 内置 7 个核心事件音效。  
**完整版：** 运行 `generate-sounds.py` 通过 ElevenLabs TTS 生成 30+ 事件音效。

## 支持平台

| 平台 | 播放 | 音效生成 |
|------|------|---------|
| Windows 10/11 | ✅ winsound | ✅ Python + ffmpeg |
| macOS | ✅ afplay | ✅ Python + ffmpeg |
| Linux | ❌ 不支持 | ❌ 不支持 |

## 快速安装

```bash
# 1. 注册市场源（每台机器一次）
/plugin marketplace add yinchangbo/cc-sound-notifications

# 2. 安装插件
/plugin install cc-sound-notifications@yinchangbo-cc-sound-notifications
```

或本地路径安装（开发/测试）：
```bash
claude plugin install /path/to/cc-sound-notifications
```

## 配置步骤

### 1. 添加权限（必须）

将以下行添加到项目的 `.claude/settings.json` → `permissions.allow` 数组中：

```json
"Bash(python ${CLAUDE_PLUGIN_ROOT}/scripts/hooks.py)"
```

### 2. 生成完整音效（可选）

```bash
# 获取免费 API key: https://elevenlabs.io/app/settings/api-keys
claude plugin config cc-sound-notifications
# 设置 elevenlabs_api_key，然后运行：
python ${CLAUDE_PLUGIN_ROOT}/scripts/generate-sounds.py --language zh
```

### 3. 重启 Claude Code

搞定！启动、操作时会听到对应提示音。

## 自定义配置

在插件 `config/` 目录下创建 `hooks-config.local.json`：

```json
{
  "disableSessionStartHook": false,
  "disablePreToolUseHook": true
}
```

全部可用选项见 `config/hooks-config.json`。

## 核心音效（内置）

| 事件 | 触发时机 |
|------|---------|
| SessionStart | 会话开始 |
| Stop | 停止操作 |
| SessionEnd | 会话结束 |
| PreToolUse | 工具执行前 |
| PostToolUse | 工具执行后 |
| SubagentStart | 子代理启动 |
| SubagentStop | 子代理结束 |

## 卸载

```bash
claude plugin uninstall cc-sound-notifications
# 别名: claude plugin remove cc-sound-notifications / claude plugin rm cc-sound-notifications
```

### 手动清理

1. 从项目的 `.claude/settings.json` → `permissions.allow` 中删除之前添加的：
   ```json
   "Bash(python ${CLAUDE_PLUGIN_ROOT}/scripts/hooks.py)"
   ```

2. （可选）清除插件缓存：
   - Windows: 删除 `%USERPROFILE%\.claude\plugins\cache\github\yincb\cc-sound-notifications\`
   - macOS: `rm -rf ~/.claude/plugins/cache/github/yincb/cc-sound-notifications/`

> **注意：** 如果卸载命令报 scope 错误，直接编辑 `~/.claude/settings.json`，从 `enabledPlugins` 对象中删除 `cc-sound-notifications` 条目即可。

## 许可证

MIT
