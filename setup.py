#!/usr/bin/env python3
"""Interactive setup for claude-code-tmux-notifier.

Checks prerequisites, installs the Claude Code Notification hook,
sets up the claude-tmux-notify CLI, and sends a test notification.

Requires only the Python standard library.
"""

import json
import os
import shutil
import subprocess
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
NOTIFY_SCRIPT = os.path.join(SCRIPT_DIR, "notify.py")


def _confirm(prompt, default=True):
    hint = "Y/n" if default else "y/N"
    result = input(f"{prompt} ({hint}): ").strip().lower()
    if not result:
        return default
    return result in ("y", "yes")


def _command_exists(cmd):
    return shutil.which(cmd) is not None


def check_prerequisites():
    """Check that required tools are available."""
    print("\n--- Prerequisites ---\n")
    ok = True

    # macOS
    if sys.platform != "darwin":
        print("  ✗ macOS required (this skill uses macOS notifications)")
        ok = False
    else:
        print("  ✓ macOS detected")

    # tmux
    if _command_exists("tmux"):
        print("  ✓ tmux found")
    else:
        print("  ✗ tmux not found — install with: brew install tmux")
        ok = False

    # terminal-notifier
    if _command_exists("terminal-notifier"):
        print("  ✓ terminal-notifier found")
    else:
        print("  ✗ terminal-notifier not found")
        if _command_exists("brew"):
            if _confirm("  Install terminal-notifier via Homebrew?"):
                subprocess.run(["brew", "install", "terminal-notifier"])
                if _command_exists("terminal-notifier"):
                    print("  ✓ terminal-notifier installed")
                else:
                    print("  ✗ Installation failed")
                    ok = False
            else:
                ok = False
        else:
            print("  Install with: brew install terminal-notifier")
            ok = False

    # Python 3
    print(f"  ✓ Python {sys.version.split()[0]}")

    return ok


def install_hook():
    """Add Notification hook to ~/.claude/settings.json."""
    settings_path = os.path.expanduser("~/.claude/settings.json")
    settings = {}
    if os.path.isfile(settings_path):
        with open(settings_path, "r", encoding="utf-8") as f:
            settings = json.load(f)

    hooks = settings.setdefault("hooks", {})
    notify_cmd = f"python3 {NOTIFY_SCRIPT}"

    # Check if already installed
    existing = hooks.get("Notification", [])
    for entry in existing:
        for h in entry.get("hooks", []):
            if NOTIFY_SCRIPT in h.get("command", ""):
                print(f"  Hook already installed in {settings_path}")
                return

    hooks["Notification"] = [
        {
            "matcher": "",
            "hooks": [
                {"type": "command", "command": notify_cmd}
            ],
        }
    ]

    with open(settings_path, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2, ensure_ascii=False)
        f.write("\n")

    print(f"  ✓ Hook installed in {settings_path}")


def install_cli():
    """Make claude-tmux-notify available in PATH."""
    cli_script = os.path.join(SCRIPT_DIR, "claude-tmux-notify")
    os.chmod(cli_script, 0o755)

    # Try symlink to /usr/local/bin
    target = "/usr/local/bin/claude-tmux-notify"
    try:
        os.makedirs(os.path.dirname(target), exist_ok=True)
        if os.path.exists(target) or os.path.islink(target):
            os.remove(target)
        os.symlink(cli_script, target)
        print(f"  ✓ claude-tmux-notify linked to {target}")
        return
    except (PermissionError, OSError):
        pass

    # Fallback: suggest alias
    shell_rc = os.path.expanduser("~/.zshrc")
    alias_line = f'alias claude-tmux-notify="{cli_script}"'

    if os.path.isfile(shell_rc):
        with open(shell_rc, "r") as f:
            if "claude-tmux-notify" in f.read():
                print(f"  ✓ claude-tmux-notify alias already in {shell_rc}")
                return

    if _confirm(f"  Add alias to {shell_rc}?"):
        with open(shell_rc, "a") as f:
            f.write(f"\n{alias_line}\n")
        print(f"  ✓ Alias added to {shell_rc}")
        print(f"  Run: source {shell_rc}")
    else:
        print(f"  Manual setup: {alias_line}")


def make_scripts_executable():
    """Ensure all scripts have execute permission."""
    for name in ("notify.py", "notify-action.sh", "claude-tmux-notify"):
        path = os.path.join(SCRIPT_DIR, name)
        if os.path.isfile(path):
            os.chmod(path, 0o755)


def send_test_notification():
    """Send a test notification."""
    test_payload = json.dumps({
        "notification_type": "permission_prompt",
        "message": "Test: click this notification to see the action dialog",
        "session_id": "setup-test",
    })
    # Set CLAUDE_NOTIFY_ENABLED to bypass session check for test
    env = os.environ.copy()
    env["CLAUDE_NOTIFY_ENABLED"] = "1"
    try:
        proc = subprocess.run(
            [sys.executable, NOTIFY_SCRIPT],
            input=test_payload,
            capture_output=True,
            text=True,
            timeout=15,
            env=env,
        )
        if proc.returncode == 0:
            print("  ✓ Test notification sent! Click it to test the action dialog.")
        else:
            print(f"  ✗ Failed: {proc.stderr.strip()}")
    except Exception as exc:
        print(f"  ✗ Error: {exc}")


def main():
    print("=" * 50)
    print("  Claude Code Tmux Notifier — Setup")
    print("=" * 50)

    # 1. Check prerequisites
    if not check_prerequisites():
        print("\nPlease install missing prerequisites and re-run setup.")
        return 1

    # 2. Make scripts executable
    make_scripts_executable()

    # 3. Install hook
    print("\n--- Hook Installation ---\n")
    if _confirm("Install Claude Code Notification hook?"):
        install_hook()

    # 4. Install CLI
    print("\n--- CLI Setup ---\n")
    if _confirm("Set up claude-tmux-notify command?"):
        install_cli()

    # 5. macOS notification settings reminder
    print("\n--- macOS Settings ---\n")
    print("  For notifications to stay visible until clicked:")
    print("  System Settings → Notifications → terminal-notifier")
    print("  → Set notification style to 'Alerts' (not 'Banners')")

    # 6. Test
    print("\n--- Test ---\n")
    if _confirm("Send a test notification?"):
        send_test_notification()

    # 7. Usage
    print("\n--- Next Steps ---\n")
    print("  1. Start Claude Code in a tmux session")
    print("  2. Enable notifications: claude-tmux-notify on")
    print("  3. When Claude needs permission, a notification appears")
    print("  4. Click the notification → Allow / Deny / Mute")

    print("\nSetup complete!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
