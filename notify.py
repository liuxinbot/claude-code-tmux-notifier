#!/usr/bin/env python3
"""
Claude Code Tmux Notifier — hook entry point.

Reads Claude Code's Notification hook payload from stdin, extracts the
pending tool call from the session transcript, and sends a macOS
notification via terminal-notifier. Clicking the notification triggers
notify-action.sh which shows an Allow/Deny/Mute dialog and sends
keystrokes to the originating tmux pane.

Requires: terminal-notifier (brew install terminal-notifier), tmux, macOS.
No pip dependencies — standard library only.
"""

import json
import os
import subprocess
import sys

ENABLED_DIR = os.path.expanduser("~/.claude/notify-enabled")
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ACTION_SCRIPT = os.path.join(SCRIPT_DIR, "notify-action.sh")


# ---------------------------------------------------------------------------
# Session gating
# ---------------------------------------------------------------------------

def is_enabled(notification):
    """Check if notifications are enabled for this session. Default: disabled."""
    if os.environ.get("CLAUDE_NOTIFY_ENABLED") == "1":
        return True
    if os.environ.get("CLAUDE_NOTIFY_DISABLED") == "1":
        return False
    session_name = get_session_name()
    if session_name and os.path.exists(os.path.join(ENABLED_DIR, session_name)):
        return True
    session_id = notification.get("session_id", "")
    if session_id and os.path.exists(os.path.join(ENABLED_DIR, session_id)):
        return True
    return False


# ---------------------------------------------------------------------------
# Tmux helpers
# ---------------------------------------------------------------------------

def get_tmux_pane():
    """Return the TMUX_PANE env var, or None if not inside tmux."""
    return os.environ.get("TMUX_PANE")


def get_session_name():
    """Return the tmux session name for the current pane."""
    pane = get_tmux_pane()
    if not pane:
        return None
    try:
        result = subprocess.run(
            ["tmux", "display-message", "-t", pane, "-p", "#{session_name}"],
            capture_output=True, text=True, timeout=5
        )
        if result.returncode == 0:
            return result.stdout.strip()
    except Exception:
        pass
    return None


# ---------------------------------------------------------------------------
# Transcript parsing — extract the pending tool call
# ---------------------------------------------------------------------------

def get_pending_tool_call(transcript_path):
    """Read the JSONL transcript and return (tool_name, tool_input) for the
    last assistant tool_use block, which is the one awaiting permission."""
    if not transcript_path or not os.path.exists(transcript_path):
        return None, None
    try:
        with open(transcript_path, "r") as f:
            lines = f.readlines()
        for line in reversed(lines):
            try:
                entry = json.loads(line.strip())
            except (json.JSONDecodeError, ValueError):
                continue
            for content_source in [
                entry.get("content") if entry.get("type") == "assistant" or entry.get("role") == "assistant" else None,
                (entry.get("message", {}) or {}).get("content") if isinstance(entry.get("message"), dict) and entry.get("message", {}).get("role") == "assistant" else None,
            ]:
                if not isinstance(content_source, list):
                    continue
                for block in reversed(content_source):
                    if block.get("type") == "tool_use":
                        return block.get("name", ""), block.get("input", {})
    except Exception:
        pass
    return None, None


def format_tool_detail(tool_name, tool_input):
    """Format a tool call into a human-readable one-liner."""
    if not tool_name:
        return ""
    formatters = {
        "Bash": lambda i: f"Bash({i.get('command', '')})" + (f" // {i['description']}" if i.get("description") else ""),
        "Write": lambda i: f"Write({i.get('file_path', '')})",
        "Edit": lambda i: f"Edit({i.get('file_path', '')})",
        "Read": lambda i: f"Read({i.get('file_path', '')})",
        "Glob": lambda i: f"Glob({i.get('pattern', '')})",
        "Grep": lambda i: f"Grep({i.get('pattern', '')})",
        "Agent": lambda i: f"Agent({i.get('description', '')})",
    }
    if tool_name in formatters:
        return formatters[tool_name](tool_input)
    params = ", ".join(f"{k}={str(v)[:30]}" for k, v in list(tool_input.items())[:2])
    return f"{tool_name}({params})"


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    notification = {}
    try:
        stdin_data = sys.stdin.read()
        if stdin_data.strip():
            notification = json.loads(stdin_data)
    except (json.JSONDecodeError, IOError):
        pass

    notification_type = notification.get("notification_type", "unknown")
    if notification_type not in ("idle_prompt", "permission_prompt"):
        return

    if not is_enabled(notification):
        return

    pane_id = get_tmux_pane() or ""
    session_name = get_session_name()
    label = session_name if session_name else "terminal"
    session_id = notification.get("session_id", "")

    # Subtitle
    subtitle = "⚡ Permission Required" if notification_type == "permission_prompt" else "💬 Waiting for Input"

    # Message: try transcript for tool details, fall back to generic
    transcript_path = notification.get("transcript_path", "")
    tool_name, tool_input = get_pending_tool_call(transcript_path)
    detail = format_tool_detail(tool_name, tool_input)
    message = detail if detail else notification.get("message", "Claude Code needs your attention")

    title = f"Claude Code [{label}]"
    group_id = f"claude-{session_id or label}"

    # Click handler: opens Allow/Deny/Mute dialog → sends keys to tmux pane
    execute_cmd = f'bash "{ACTION_SCRIPT}" "{pane_id}" "{label}" "{session_id}"'

    try:
        subprocess.Popen(
            [
                "terminal-notifier",
                "-title", title,
                "-subtitle", subtitle,
                "-message", message,
                "-sound", "Glass",
                "-group", group_id,
                "-execute", execute_cmd,
            ],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
    except FileNotFoundError:
        print("terminal-notifier not found. Install with: brew install terminal-notifier", file=sys.stderr)
    except Exception as e:
        print(f"Failed to send notification: {e}", file=sys.stderr)


if __name__ == "__main__":
    main()
