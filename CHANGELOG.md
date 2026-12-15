# Changelog

To update, see [Update](README.md#update) in the README.

## 1.2.2 (15 December 2026)

- When an agent asks to push, publish, deploy, merge, delete or similar, the page now tells you to type your yes in its terminal tab and hides the buttons that say yes. Claude Code doesn't count a message from this page as your approval for such steps.
- **Keyboard:** Board cards open with the keyboard, the focus stays where it was when the page refreshes, Escape closes a chat from anywhere in it, and after an answer you can type straight away.
- **Profile:** what you typed in the form is no longer lost when the page refreshes.
- **Screen readers:** messages such as "Profile saved" and "Agent Office isn't running" are read out.
- **Easier to see:** stronger contrast on the red badges and around the input fields.
- **Small windows:** the working / need you / free filters stay, as numbers.
- **Arabic:** messages in Arabic now run from right to left.

## 1.2.1 (15 December 2026)

### Lighter
- **The page:** about 5 to 7% of one CPU core instead of 18% in the demo (an empty Chrome window alone takes 5%). Only the floors where something moves are drawn again.
- **In the background:** the animation stops while you use another window, and the page checks for news less often. It catches up when you come back.
- **Messages:** about 14,000 tokens each instead of about 100,000.
- **The server:** refreshes take a third of the CPU time, and long conversations are no longer loaded into memory as a whole.

### Fixed
- **Windows:** Claude Code is found in its usual folders even when the background task has an older PATH, and no black window opens when you send a message.
- When a message can't be delivered because Claude Code is missing or too old, the page says so and what to do. See "Messages don't arrive on Windows?" in the README.
- `/api/chat` no longer accepts a session id that ends in a line break.

### Tested
The delivery queue, the request checks, nicknames and the start of Claude Code (with a stand-in) now have tests on Windows and Linux.

## 1.2.0 (15 December 2026)

The office now fills the window, and every agent has its own chat next to it.

### New
- **Chats:** one conversation per agent, like a messaging app. Agents that need you are at the top with a red number. They replace the "Needs you" tab.
- **Nicknames and job titles:** each agent gets a nickname and a job title taken from its work. Change both under **Profile**, where you can also rename its terminal tab (macOS and Linux).
- **Questions open in a terminal are shown in full**, with their options. You still answer those in the terminal.
- **Ask to help** and **Give it** buttons, to send an agent to help another one or give it one of your to-dos.
- **Today:** when each agent worked, in half hours.
- **Search** (press `/`), filters, and desktop notifications.
- Agents that stopped on an error are marked, with a **Try again** button.

### Fixed
- Messages to different agents no longer wait for each other: up to three are delivered at a time.
- A message says "Delivered, not read yet" until the agent picks it up.
- If a picture fails to load, the page tries again. If the `sprites` folder is missing, the page says so instead of switching to plain drawings.
- On Windows, `start.ps1` checks the pictures, closes an older copy that is still running and confirms that the page answers.

### Tested
Every change is now tested on Windows (in Edge) and on Linux.

## 1.1.0 (15 December 2026)

### Fixed
- "Needs you" counts and lists only agents that asked you a question.
- An agent waiting for its own background job shows as working, not free.
- After you answer, the question stays away until that agent says something new. If sending fails, it comes back.
- The list no longer redraws while you are pressing a button.

## 1.0.0 (15 December 2026)

- First version, for macOS, Linux and Windows.
