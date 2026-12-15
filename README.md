# Agent Office

A pixel-art office where you can watch every Claude Code session running on your computer: who is working, who is waiting for your answer and who is free. It also works as a small project board.

![Agent Office](docs/cover.png)

Each session sits at a desk. Its pose tells you what it is doing:

| Pose | Meaning |
| --- | --- |
| Typing at the desk | Working: running a tool (the bubble says what) |
| At the desk with a coffee | Thinking: busy, no tool running yet |
| Standing with a coffee, "!" above | Waiting for you: it asked you a question |
| Walking around the empty desk | Free: finished, ready for a new task |
| "Z" above | Asleep: quiet for more than 90 minutes |

Small figures walking next to a desk are helpers (subagents) the session started.

Sessions are grouped by project. Each project gets its own floor.

## What you get

- **The office:** live, updated every 3 seconds. Click anyone to see their task, their last message, your last request, the tokens they used and the `claude --resume` command for that session.
- **Needs you:** every session that asked you something, with its questions and its recommendation when it gave one. Free sessions are listed too, so you can give them a new task or ask them to help a busy one.
- **Board:** working now, waiting for you, free and done today, plus your own to-do list.
- **Project log (optional):** reads one section of a Markdown hand-off file and shows each entry as done, live, blocked, next or waiting on you.
- **Token counts:** today and over the whole task, for each session and its helpers. Cached re-reads are counted separately.

## Requirements

- macOS or Linux. Windows is not supported yet.
- Python 3.9 or newer. Nothing to install with pip: it uses the standard library only.
- [Claude Code](https://claude.com/claude-code) sessions to watch.

## Install

```sh
git clone https://github.com/amromar/agent-office.git
cd agent-office
```

**Try it first with invented agents** (doesn't read any of your data):

```sh
python3 server.py --demo
```

Then open http://localhost:7317.

**Run it for real, in a terminal:**

```sh
python3 server.py
```

**Keep it running all the time (macOS):**

```sh
./start.sh
```

This installs a background service that starts when you log in and restarts if it stops. It then opens http://localhost:7317 in your browser.

macOS doesn't let background services read the Documents folder, so `start.sh` runs a copy from `~/.agent-office/app`. Run `./start.sh` again after you change any file.

On Linux, run `python3 server.py` from your own systemd user service or a terminal multiplexer.

## Settings

Copy `config.example.json` to `config.json` (`start.sh` does this for you) and edit it:

| Key | What it does | Default |
| --- | --- | --- |
| `port` | The port the page is served on. `AGENT_OFFICE_PORT` overrides it. | `7317` |
| `handoff_files` | Markdown files to read for the Project log, for example `["~/work/HANDOFF.md"]` | `[]` |
| `log_heading` | Regex for the `##` heading of the section to read. Each `- ` bullet in it becomes one entry, and a leading `**12 Dec — Title**` gives the date and title. | `5\.` |
| `session_pattern` | Regex for session names mentioned in the log, shown next to each entry | `""` (off) |
| `tail_bytes` | How much of the end of each transcript to read | `400000` |
| `claude_bin` | Path to the `claude` command, used only for sending answers | found on your PATH |
| `relay_model` | Model used to deliver answers | `haiku` |

## Answering an agent from the page (optional)

On the Needs you tab you can answer with one click, for example "Go with recommendation", "Yes, go ahead" or your own text. You can also give a free agent a task or a to-do.

Agents run in their own terminals, and a web page can't type into them. So each answer is delivered by a short `claude -p` run. It uses Claude Code's messaging between sessions (the `SendMessage` tool) to pass your text to that session.

Things to know before you use it:

- **It uses your own Claude account:** about 15 seconds and roughly $0.02 per message with Haiku.
- **It needs `SendMessage`:** your Claude Code must support messaging between sessions. If it doesn't, the message shows as "Not delivered". Everything else on the page works without it.
- **Some approvals stay in the terminal:** agents receive the text as a message from another session. For risky steps, such as changing settings, pushing or deploying, a careful agent may still ask you to confirm in its own window.

## Privacy and security

- **Read-only:** it only reads files under `~/.claude`:
  - the session list
  - the end of each transcript
  - helper (subagent) metadata
  - token usage
- **Never shown on the page:** the raw shell commands and file contents from the transcripts. Tool calls are reduced to a short description, such as the file name or the command's own description. Text that looks like a password, token or API key is masked.
- **Local only:** the server listens on 127.0.0.1 only and refuses other host names. Requests that change something need a custom header and a localhost origin, so other websites can't trigger them.
- **Where it keeps data:** your to-dos, sent messages and token counts are stored in `~/.agent-office/`.

## Uninstall

```sh
./stop.sh               # removes the background service (macOS)
rm -rf ~/.agent-office  # removes the installed copy, to-dos and token counts
```

## Limits

- This is an unofficial tool. It is not made or supported by Anthropic.
- It reads Claude Code's local files, whose format isn't documented and may change with an update. If the office looks empty after an update, please open an issue.
- Questions are detected from the agent's last message: sentences ending in "?", plus a line containing words like "recommend" or "I suggest". Ending your agents' questions with a `Recommendation: ...` line makes this reliable.

## Art

The office backgrounds and characters were made for this project with Google Gemini. They are in `sprites/`, and you can replace any file with your own art of the same name:

- `p1` to `p6` are the six characters, each with four poses: `-work`, `-sip`, `-stand` and `-walk`.
- `office.jpeg` and `roof.jpeg` are the floors.
- `desk.png` is the empty desk.

## License

The code is under the MIT License (see `LICENSE`).
