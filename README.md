# Agent Office

A pixel-art office where you can watch every Claude Code session running on your computer: who is working, who is waiting for your answer and who is free. It also works as a small project board.

![Agent Office](docs/cover.png)

Each session sits at a desk. Its pose tells you what it is doing:

| Pose | Meaning |
| --- | --- |
| Typing at the desk | Working: running a tool (the bubble says what) |
| At the desk with a coffee | Thinking: busy, no tool running yet |
| Standing, red number above | Waiting for you: the number is how many questions it has |
| Walking around the empty desk | Free: finished, ready for a new task |
| "Z" above | Asleep: quiet for more than 90 minutes |

Small figures walking next to a desk are helpers (subagents) the session started.

Sessions are grouped by project. Each project gets its own floor.

## What you get

- **The office:** live, updated every 3 seconds, filling the window. Click anyone to open their chat.
- **Chats:** one conversation per agent next to the office, like a messaging app. Agents that need you are at the top with a red number. Open one to read what you both wrote, answer with one click or type your own message.
- **Nicknames and job titles:** every agent gets a nickname (Mocha, Pixel, Juno…) and a job title taken from its work, such as UI designer, Tester or DevOps engineer. Change both under **Profile**. There you can also rename its terminal tab (macOS and Linux), and see its tokens, helpers and `claude --resume` command.
- **Find and filter:** press `/` to search, or click "working", "need you" or "free" to show only those.
- **Notify me:** a desktop notification when an agent asks you something or stops, and the number waiting in the browser tab's title.
- **Today:** the office building at night. Each agent is a row of windows, one for every half hour, lit when it worked and brighter when it used more tokens.
- **Board:** working now, waiting for you, free and done today, plus your own to-do list.
- **Project log (optional):** reads one section of a Markdown hand-off file and shows each entry as done, live, blocked, next or waiting on you.
- **Token counts:** today and over the whole task, for each session and its helpers. Cached re-reads are counted separately.

## Requirements

- macOS, Linux or Windows 10/11.
- Python 3.9 or newer. Nothing to install with pip: it uses the standard library only. On Windows, install it from python.org and tick "Add python.exe to PATH".
- [Claude Code](https://claude.com/claude-code) sessions to watch.

## Install

```sh
git clone https://github.com/amromar/agent-office.git
cd agent-office
```

**Try it first with invented agents** (doesn't read any of your data):

```sh
python3 server.py --demo      # Windows: python server.py --demo
```

Then open http://localhost:7317.

**Run it for real, in a terminal:**

```sh
python3 server.py             # Windows: python server.py
```

**Keep it running all the time:**

| System | Command | What it sets up |
| --- | --- | --- |
| macOS | `./start.sh` | A LaunchAgent that starts at login and restarts if it stops |
| Linux | `./start.sh` | A systemd user service (`agent-office.service`) |
| Windows | `powershell -ExecutionPolicy Bypass -File start.ps1` | A Task Scheduler task that starts when you sign in |

Each one copies the app to `~/.agent-office/app` (on Windows `%USERPROFILE%\.agent-office\app`), runs it from there and opens http://localhost:7317 in your browser. Run the same command again after you change any file. On macOS and Linux the log is in `~/.agent-office/server.log`.

On Linux without systemd, run `python3 server.py` in tmux or screen instead.

**Terminal tab names in VS Code:** VS Code shows the name of the running program by default. To see your names instead, add `"terminal.integrated.tabs.title": "${sequence}"` to your VS Code settings.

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

You can answer with one click, for example "Go with it" or "Yes", or type your own text (Enter sends it, Shift+Enter starts a new line). You can also pick one of your to-dos and press **Give it**, or pick a busy agent and press **Ask to help**.

Agents run in their own terminals, and a web page can't type into them. So each answer is delivered by a short `claude -p` run. It uses Claude Code's messaging between sessions (the `SendMessage` tool) to pass your text to that session.

Things to know before you use it:

- **It uses your own Claude account:** usually 5 to 15 seconds and about 14,000 tokens (well under $0.01) per message with Haiku.
- **It needs a recent Claude Code:** 2.1.224 or newer on macOS and Linux, 2.1.234 or newer on Windows. Run `claude update`, then restart your agents. Without it the message shows as "Not delivered" with the reason. Everything else on the page works.
- **Delivered isn't the same as read:** under your message you see "Delivered, not read yet" until the agent picks it up. An agent that is busy reads it at its next step.
- **Question boxes are answered in the terminal:** when an agent has a question box or a permission prompt open, the page shows the question, but your messages wait behind it until you answer in that terminal.
- **Some approvals stay in the terminal:** agents receive the text as a message from another session. For risky steps, such as changing settings, pushing or deploying, a careful agent may still ask you to confirm in its own window.

**Messages don't arrive on Windows?** Look at the small text under your message, then check these:

1. Run `claude --version` in PowerShell. It must be 2.1.234 or newer. If not, run `claude update` and restart the agents that were already open.
2. "Claude Code was not found": run `(Get-Command claude).Source`, put that path in `config.json` as `claude_bin` with double backslashes (`"C:\\Users\\you\\.local\\bin\\claude.exe"`), and run `start.ps1` again. If it ends in `.ps1`, use the `claude.cmd` in the same folder.
3. Look in the agent's terminal. Claude Code can ask there before it lets a message in, and the question expires after 5 minutes.
4. Run the agents and Agent Office on the same side: an agent inside WSL and one in PowerShell can't reach each other.

## Privacy and security

- **Read-only:** it only reads files under `~/.claude`:
  - the session list
  - the end of each transcript
  - helper (subagent) metadata
  - token usage
  - `settings.json`, only when you send a message: the `env` values are handed to that Claude run and never shown
- **Shown on the page:** the messages you and your agents wrote to each other, so think about who can see your screen.
- **Never shown on the page:** the raw shell commands and file contents from the transcripts. Tool calls are reduced to a short description, such as the file name or the command's own description. Text that looks like a password, token or API key is masked.
- **Local only:** the server listens on 127.0.0.1 only and refuses other host names. Requests that change something need a custom header and a localhost origin, so other websites can't trigger them.
- **Where it keeps data:** your to-dos, sent messages, nicknames and token counts are stored in `~/.agent-office/`.

## Update

In the folder you cloned:

```sh
git pull
```

Then run your install command again (`./start.sh`, or `start.ps1` on Windows), or restart `python3 server.py`, and refresh the page. Your settings, to-dos and sent messages are kept.

**Downloaded the ZIP instead?** Download it again, choose Extract All, and run the install command from the new folder. The `sprites` folder has to be next to `server.py`: the pictures are in it.

What changed in each version is in [CHANGELOG.md](CHANGELOG.md). To hear about new versions, choose **Watch → Custom → Releases** on GitHub.

## Uninstall

```sh
./stop.sh               # macOS and Linux: removes the background service
rm -rf ~/.agent-office  # removes the installed copy, to-dos and token counts
```

On Windows:

```powershell
powershell -ExecutionPolicy Bypass -File stop.ps1
Remove-Item -Recurse -Force "$HOME\.agent-office"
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
