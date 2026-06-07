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

> **重要：** Claude Code 插件必须从已注册的市场源安装。**不能**直接运行 `claude plugin install <路径>` — 必须先把路径注册为市场源，再从市场源安装。这是一个两步流程：

```bash
# 第一步：将路径注册为市场源（每台机器只需一次）
claude plugin marketplace add <路径或URL>

# 第二步：从注册的市场源安装插件
claude plugin install <插件名>
```

### 本地源码安装完整流程

适用于从源码安装进行开发或测试：

```bash
# 1. 克隆仓库
git clone https://github.com/yinchangbo/cc-sound-notifications.git
cd cc-sound-notifications

# 2. 注册本地目录为市场源（在终端运行，不是 /plugin 斜杠命令）
claude plugin marketplace add .

# 3. 安装插件
claude plugin install cc-sound-notifications

# 4. 验证安装
claude plugin details cc-sound-notifications
```

> **注意：** 以下命令都必须在**终端**中运行（在 Claude Code 中加 `!` 前缀），不能用 `/plugin` 斜杠命令：
> - `claude plugin marketplace add` — 注册市场源
> - `claude plugin install` — 安装插件
> - `claude plugin details` — 查看详情
>
> `/plugin install` 只搜索已注册的远程市场源，找不到本地路径。

**常见问题：**

| 错误现象 | 原因 | 解决方法 |
|---------|------|---------|
| `claude plugin install <path>` → "not found" | 必须两步走：先 `marketplace add`，再 `install` | 先注册市场源再安装 |
| `/plugin install <path>` → "not found" | 斜杠命令不能用于本地安装 | 用终端 `! claude plugin install` |
| `Hooks (0)` | `hooks/hooks.json` 缺少 `{ "hooks": {...} }` 外层包裹 | 确保格式为 `{ "hooks": { "EventName": [...] } }` |
| Windows/macOS 兼容性 | 不要用 `.cmd`/`.sh` 包装脚本 | hooks 命令统一用 `python ${CLAUDE_PLUGIN_ROOT}/scripts/hooks.py` |
| `bypassPermissions` 模式下仍需审批 | 使用终端命令而非斜杠命令 | 斜杠命令可能受限，改用 `! claude plugin ...` |

### 方式 A：本地路径安装（推荐）

```bash
# 第一步：注册本地目录为市场源（在终端运行）
claude plugin marketplace add /path/to/cc-sound-notifications

# 第二步：安装插件
claude plugin install cc-sound-notifications
```

### 方式 B：从 GitHub 安装（发布后）

```bash
claude plugin marketplace add yinchangbo/cc-sound-notifications
claude plugin install cc-sound-notifications
```

## 配置步骤

### 1. 添加权限（如未使用 `bypassPermissions` 则必须）

将以下行添加到 `.claude/settings.json` → `permissions.allow` 数组中：

```json
"Bash(python ${CLAUDE_PLUGIN_ROOT}/scripts/hooks.py)"
```

> 如果 `settings.json` 中已有 `"defaultMode": "bypassPermissions"`，可跳过此步。

### 2. 生成完整音效（可选）

```bash
# 获取免费 API key: https://elevenlabs.io/app/settings/api-keys
# 在 Claude Code 中运行：
/plugin configure cc-sound-notifications
# 设置 elevenlabs_api_key，然后运行：
python ${CLAUDE_PLUGIN_ROOT}/scripts/generate-sounds.py --language zh
```

### 3. 重启 Claude Code

搞定！启动、操作时会听到对应提示音。

## 验证安装

运行以下命令确认 hooks 已正确注册：

```bash
claude plugin details cc-sound-notifications
```

正确输出应显示 **Hooks (7)**，而不是 Hooks (0)。如果显示 0，请检查 `hooks/hooks.json` 格式是否正确——必须包含外层 `"hooks"` 包裹键：`{ "hooks": { "EventName": [...] } }`。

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
   - Windows: 删除 `%USERPROFILE%\.claude\plugins\cache\yinchangbo-cc-sound-notifications\`
   - macOS: `rm -rf ~/.claude/plugins/cache/yinchangbo-cc-sound-notifications/`

3. （可选）从 `.claude/settings.json` → `extraKnownMarketplaces` 中删除市场源条目

> **注意：** 如果卸载命令报 scope 错误，直接编辑 `~/.claude/settings.json`，从 `enabledPlugins` 对象中删除 `cc-sound-notifications` 条目即可。

## 许可证

MIT
