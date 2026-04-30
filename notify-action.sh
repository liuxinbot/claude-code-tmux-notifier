#!/bin/bash
# Called by terminal-notifier when user clicks the notification.
# Shows an Allow/Deny/Mute dialog and sends keystrokes to the tmux pane.
#
# Args: $1=tmux_pane_id  $2=session_label  $3=claude_session_id
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"

PANE_ID="$1"
LABEL="$2"
SESSION_ID="$3"
ENABLED_DIR="$HOME/.claude/notify-enabled"

ACTION=$(osascript -e "
set dialogResult to display dialog \"Choose action for [$LABEL]\" ¬
    with title \"Claude Code [$LABEL]\" ¬
    buttons {\"Deny\", \"Mute\", \"Allow\"} ¬
    default button \"Allow\" ¬
    giving up after 300
return button returned of dialogResult
" 2>/dev/null)

case "$ACTION" in
    Allow)
        [ -n "$PANE_ID" ] && tmux send-keys -t "$PANE_ID" "y" Enter
        ;;
    Deny)
        [ -n "$PANE_ID" ] && tmux send-keys -t "$PANE_ID" Escape
        ;;
    Mute)
        NAME="${LABEL}"
        [ "$NAME" = "tmux" ] || [ "$NAME" = "terminal" ] && NAME="$SESSION_ID"
        [ -n "$NAME" ] && rm -f "$ENABLED_DIR/$NAME"
        ;;
esac
