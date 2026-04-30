# Claude Code Tmux Notifier

在 tmux 中运行多个 [Claude Code](https://docs.anthropic.com/en/docs/claude-code) 终端时，通过 macOS 通知实现交互式确认 — 点击通知即可 Allow / Deny / Mute，无需切换 tmux 窗口。

## 痛点

用 tmux 跑多个 Claude Code 终端时，你需要不停切换窗口检查哪个终端需要权限确认或等待输入。一旦终端多了就管不过来，漏掉一个权限提示 Agent 就会一直等着。

## 方案

当 Claude Code 需要权限确认或等待输入时，自动发送 macOS 通知到右上角。点击通知弹出操作对话框，直接 Allow / Deny / Mute，按键自动发送到对应的 tmux pane。

```
┌──────────────────────────────────────┐
│ Claude Code [cooper-kit]             │
│ ⚡ Permission Required               │
│ Bash(git push origin main)           │
└──────────────────────────────────────┘
        ↓ 点击通知
┌──────────────────────────────────────┐
│  [Deny]     [Mute]     [Allow]       │
└──────────────────────────────────────┘
```

## 特性

- **交互式通知** — 点击直接操作，不只是发个声音
- **显示具体操作** — 通知内容展示实际工具调用（如 `Bash(npm test)`），不是笼统的"需要权限"
- **按 Session 控制** — 每个 tmux session 独立开关
- **多终端支持** — 多个 Claude Code 终端同时通知，互不冲突
- **零依赖** — 仅使用 Python 标准库 + `terminal-notifier`

## 前置条件

- macOS
- tmux
- Python 3
- [terminal-notifier](https://github.com/julienXX/terminal-notifier)（`brew install terminal-notifier`）

## 安装

### 作为 Claude Code Skill 安装

```bash
# 克隆到 skills 目录
git clone https://github.com/liuxinbot/claude-code-tmux-notifier.git ~/.claude/skills/claude-code-tmux-notifier

# 运行安装向导
python3 ~/.claude/skills/claude-code-tmux-notifier/setup.py
```

### 手动安装

```bash
git clone https://github.com/liuxinbot/claude-code-tmux-notifier.git
cd claude-code-tmux-notifier
python3 setup.py
```

## 使用

```bash
# 在 tmux session 里开启通知（自动识别当前 session 名）
claude-tmux-notify on

# 指定 session 名
claude-tmux-notify on my-project

# 关闭
claude-tmux-notify off my-project

# 关闭全部
claude-tmux-notify off-all

# 查看状态
claude-tmux-notify list
```

## macOS 设置

为了让通知保持显示直到你点击操作（而不是几秒后自动消失）：

**系统设置 → 通知 → terminal-notifier → 通知样式 → 选"提醒"（Alerts）**

## 工作原理

1. Claude Code 的 `Notification` hook 触发 `notify.py`
2. `notify.py` 读取会话 transcript 提取当前等待确认的工具调用详情
3. 通过 `terminal-notifier` 发送 macOS 通知（右上角），附带 `-execute` 回调
4. 用户点击通知 → 执行 `notify-action.sh`
5. 弹出 Allow / Deny / Mute 对话框（`osascript`）
6. 用户选择后通过 `tmux send-keys` 将按键发送到对应 pane

## 按钮说明

| 按钮 | 效果 |
|------|------|
| **Allow** | 发送 `y` + 回车 → 允许操作 |
| **Deny** | 发送 Escape → 拒绝操作 |
| **Mute** | 关闭该 session 的通知 |
| **关闭通知 / 不点击** | 无操作，Claude Code 继续等待 |

## 环境变量

| 变量 | 效果 |
|------|------|
| `CLAUDE_NOTIFY_ENABLED=1` | 强制开启当前进程的通知 |
| `CLAUDE_NOTIFY_DISABLED=1` | 强制关闭当前进程的通知 |

## License

MIT
