---
name: claude-code-tmux-notifier
description: >
  Interactive notification skill for Claude Code running in tmux.
  Shows macOS notifications when Claude needs permission or input,
  click to Allow/Deny/Mute directly — no need to switch tmux windows.
  Supports per-session enable/disable and transcript-aware tool detail display.
license: MIT
metadata:
  author: didi
  version: "1.0"
---

# Claude Code Tmux Notifier

Interactive, click-to-act notifications for Claude Code running in tmux. Never miss a permission prompt again.

## Why

When running multiple Claude Code sessions in tmux, you constantly need to switch windows to check which terminal needs input. This skill sends macOS notifications with full tool call details — click the notification to Allow, Deny, or Mute the session.

Unlike simple sound/banner notifications, this skill is **interactive**: clicking the notification opens an action dialog that sends keystrokes directly to the correct tmux pane.

## Prerequisites

- **macOS** (uses `terminal-notifier` + `osascript`)
- **tmux** (for multi-session management)
- **terminal-notifier** (`brew install terminal-notifier`)
- **Python 3** (standard library only)

## Quick Start

```bash
# 1. Install terminal-notifier
brew install terminal-notifier

# 2. Run interactive setup
python3 setup.py

# 3. Enable notifications for a tmux session
claude-tmux-notify on <session-name>
```

## How It Works

```
Claude Code needs permission/input
        ↓
Hook triggers → reads transcript for tool details
        ↓
macOS notification appears (top-right)
┌──────────────────────────────────────┐
│ Claude Code [cooper-kit]             │
│ ⚡ Permission Required               │
│ Bash(git push origin main)           │
└──────────────────────────────────────┘
        ↓ (click notification)
Action dialog appears
┌──────────────────────────────────────┐
│ Choose action for [cooper-kit]       │
│                                      │
│   [Deny]     [Mute]     [Allow]      │
└──────────────────────────────────────┘
        ↓
Allow → sends 'y' + Enter to tmux pane
Deny  → sends Escape to tmux pane
Mute  → disables notifications for this session
```

## Session Management

Notifications are **off by default**. Enable per tmux session:

```bash
# Inside a tmux session (auto-detects session name)
claude-tmux-notify on

# Or specify explicitly
claude-tmux-notify on cooper-kit
claude-tmux-notify on my-project

# Disable
claude-tmux-notify off cooper-kit

# Disable all
claude-tmux-notify off-all

# Show status
claude-tmux-notify list
```

You can also click **Mute** on the notification dialog to disable a session.

## Notification Content

The notification shows the actual tool call from Claude Code's transcript:

| Tool | Display |
|------|---------|
| Bash | `Bash(git push origin main) // Deploy changes` |
| Edit | `Edit(/src/app.py)` |
| Write | `Write(/src/new-file.ts)` |
| Read | `Read(/package.json)` |
| Grep | `Grep(TODO)` |
| Agent | `Agent(Research API docs)` |

## Environment Variables

| Variable | Effect |
|----------|--------|
| `CLAUDE_NOTIFY_ENABLED=1` | Force enable for current process |
| `CLAUDE_NOTIFY_DISABLED=1` | Force disable for current process |

## Files

| File | Purpose |
|------|---------|
| `notify.py` | Main hook script — reads transcript, sends notification |
| `notify-action.sh` | Click handler — shows dialog, sends keys to tmux |
| `claude-tmux-notify` | CLI tool for session management |
| `setup.py` | Interactive setup — installs hook + terminal-notifier |
