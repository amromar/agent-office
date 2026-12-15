"""python3 -m unittest discover tests"""
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import server  # noqa: E402


def line(kind, text, **extra):
    return json.dumps({"type": kind, "timestamp": "2026-01-01T10:00:00Z", "message": {"content": text}, **extra}) + "\n"


def relayed(name, text):
    return line("user", 'Another Claude session sent a message:\n<cross-session-message from="x" from-name="%s" from-mode="prompting">\n%s\n</cross-session-message>' % (name, text), isMeta=True)


class Chat(unittest.TestCase):
    def test_who_said_what(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "t.jsonl")
            with open(p, "w", encoding="utf-8") as f:
                f.write(line("user", "Add codes") + line("user", "hidden", isMeta=True) + line("user", "<command-name>x</command-name>")
                        + line("assistant", [{"type": "text", "text": "On it"}, {"type": "tool_use", "name": "Bash", "input": {"command": "secret"}}])
                        + relayed("relay-1a", server.FROM_OFFICE + "\n\nYes") + relayed("api", server.FROM_OFFICE + "\n\nNot you")
                        + relayed("api", "Ready"))
            got = [(m["who"], m["text"]) for m in server.read_chat(p)]
            self.assertEqual(got[:3], [("you", "Add codes"), ("agent", "On it"), ("you", "Yes")])
            self.assertEqual([w for w, _ in got[3:]], ["peer", "peer"])
            with open(p, "a", encoding="utf-8") as f:
                f.write(line("user", "And tests") + '{"half a line')
            self.assertEqual([m["text"] for m in server.read_chat(p)][5:], ["And tests"])

    def test_job_titles(self):
        self.assertEqual(server.guess_role("api", "Redesign the settings UI", None), "UI designer")
        self.assertEqual(server.guess_role("x", "Fix flaky login test", None), "Tester")
        self.assertEqual(server.guess_role("x", None, None), "Developer")

    def test_open_question_is_shown(self):
        tail = {"tool": "AskUserQuestion", "dialog": [{"question": "Which one?", "options": [{"label": "A"}, {"label": "B"}]}]}
        ask = server.parse_ask(None, tail, True)
        self.assertEqual((ask["questions"], ask["options"], ask["dialog"]), (["Which one?"], [["A", "B"]], True))


if __name__ == "__main__":
    unittest.main()
