# Changelog

To update, see [Update](README.md#update) in the README.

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
