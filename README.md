# Claude Code Tmux Notifier

[中文文档](README_CN.md)

Interactive macOS notifications for [Claude Code](https://docs.anthropic.com/en/docs/claude-code) running in tmux. Click to Allow, Deny, or Mute — no need to switch tmux windows.

## The Problem

When running multiple Claude Code sessions in tmux, you constantly switch windows to check which terminal needs input. Miss a permission prompt and your agent sits idle.

## The Solution

This tool sends a macOS notification whenever Claude Code needs permission or input. Click the notification to open an action dialog — Allow, Deny, or Mute the session. Keystrokes are sent directly to the correct tmux pane.

```
┌──────────────────────────────────────┐
│ Claude Code [cooper-kit]             │
│ ⚡ Permission Required               │
│ Bash(git push origin main)           │
└──────────────────────────────────────┘
        ↓ click
┌──────────────────────────────────────┐
│  [Deny]     [Mute]     [Allow]       │
└──────────────────────────────────────┘
```

## Features

- **Interactive notifications** — click to Allow/Deny/Mute, not just a sound
- **Transcript-aware** — shows the actual tool call (e.g., `Bash(npm test)`) not just "permission needed"
- **Per-session control** — enable/disable notifications per tmux session
- **Multi-session** — each Claude Code session gets its own notification, no conflicts
- **Zero dependencies** — Python standard library only, plus `terminal-notifier`

## Prerequisites

- macOS
- tmux
- Python 3
- [terminal-notifier](https://github.com/julienXX/terminal-notifier) (`brew install terminal-notifier`)

## Installation

### As a Claude Code Skill

```bash
# Clone to your skills directory
git clone https://github.com/liuxinbot/claude-code-tmux-notifier.git ~/.claude/skills/claude-code-tmux-notifier

# Run setup
python3 ~/.claude/skills/claude-code-tmux-notifier/setup.py
```

### Manual Installation

```bash
git clone https://github.com/liuxinbot/claude-code-tmux-notifier.git
cd claude-code-tmux-notifier
python3 setup.py
```

## Usage

```bash
# Enable notifications for current tmux session
claude-tmux-notify on

# Enable for a specific session
claude-tmux-notify on my-project

# Disable
claude-tmux-notify off my-project

# Disable all
claude-tmux-notify off-all

# Show status
claude-tmux-notify list
```

## macOS Settings

For notifications to stay visible until you click them:

**System Settings → Notifications → terminal-notifier → Notification style → Alerts**

## How It Works

1. Claude Code's `Notification` hook triggers `notify.py`
2. `notify.py` reads the session transcript to extract the pending tool call details
3. A macOS notification is sent via `terminal-notifier` with an `-execute` callback
4. When you click the notification, `notify-action.sh` runs
5. An Allow/Deny/Mute dialog appears via `osascript`
6. Your choice is sent as keystrokes to the correct tmux pane via `tmux send-keys`

## Environment Variables

| Variable | Effect |
|----------|--------|
| `CLAUDE_NOTIFY_ENABLED=1` | Force enable for current process |
| `CLAUDE_NOTIFY_DISABLED=1` | Force disable for current process |

## License

MIT
