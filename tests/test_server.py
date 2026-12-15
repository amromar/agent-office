"""Server tests: the delivery queue, the HTTP guards and the nicknames.

Every test loads its own copy of server.py with HOME pointing at a temporary folder, so the real
~/.agent-office and ~/.claude are never read or written, and the server under test listens on a
free port (never the running app's). relay() is replaced by a stub, so claude never runs.
Standard library only. All names are invented.
"""

import http.client
import importlib.util
import json
import os
import shutil
import sys
import tempfile
import threading
import time
import unittest
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_server(home):
    """A fresh copy of server.py whose HOME (and so DATA_DIR and CLAUDE) is `home`."""
    keys = ("HOME", "USERPROFILE")  # Windows reads the second one
    old, old_demo = {k: os.environ.get(k) for k in keys}, os.environ.pop("AGENT_OFFICE_DEMO", None)
    os.environ.update({k: home for k in keys})
    try:
        spec = importlib.util.spec_from_file_location(f"server_{uuid.uuid4().hex}", os.path.join(ROOT, "server.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    finally:
        for k, v in old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        if old_demo is not None:
            os.environ["AGENT_OFFICE_DEMO"] = old_demo
    assert mod.DATA_DIR.startswith(home) and mod.CLAUDE.startswith(home), "must never touch the real home"
    assert not mod.DEMO
    return mod


class TempHome(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp(prefix="agent-office-test-")
        self.addCleanup(shutil.rmtree, self.home, ignore_errors=True)
        self.srv = load_server(self.home)


# ---------------------------------------------------------------- 1. delivery queue


class DeliveryQueue(TempHome):
    def setUp(self):
        super().setUp()
        self.lock = threading.Lock()
        self.log = []  # (event, session, text, time)
        self.active = 0
        self.peak = 0
        self.done = threading.Event()
        self.expected = 0

        def fake_relay(item):
            with self.lock:
                self.active += 1
                self.peak = max(self.peak, self.active)
                self.log.append(("start", item["sessionId"], item["text"], time.monotonic()))
            try:
                time.sleep(0.15)
                if item["text"].startswith("boom"):
                    raise RuntimeError("delivery failed")
                self.srv.set_status(item["id"], status="sent")
            finally:
                with self.lock:
                    self.active -= 1
                    self.log.append(("end", item["sessionId"], item["text"], time.monotonic()))
                    if sum(1 for e in self.log if e[0] == "end") == self.expected:
                        self.done.set()

        self.srv.relay = fake_relay
        for _ in range(3):  # as main() starts them
            threading.Thread(target=self.srv.relay_worker, daemon=True).start()

    def send(self, sid, text):
        item = self.srv.enqueue({"sessionId": sid, "name": "Agent " + sid[:4], "text": text})
        self.assertIsNotNone(item)
        return item

    def run_all(self, messages):
        self.expected = len(messages)
        for sid, text in messages:
            self.send(sid, text)
        self.assertTrue(self.done.wait(10), "deliveries did not finish")

    def spans(self, sid):
        starts = [(t, x) for e, s, x, t in self.log if e == "start" and s == sid]
        ends = [(t, x) for e, s, x, t in self.log if e == "end" and s == sid]
        return starts, ends

    def test_same_agent_in_order_and_never_overlapping(self):
        a = "a" * 8 + "-0001"
        self.run_all([(a, f"note {i}") for i in range(4)])
        starts, ends = self.spans(a)
        self.assertEqual([x for _, x in starts], [f"note {i}" for i in range(4)])
        for (_, _), (end_t, _), (next_start, _) in zip(starts, ends, starts[1:]):
            self.assertLessEqual(end_t, next_start)

    def test_different_agents_run_together_three_at_most(self):
        sids = [f"{c * 8}-0002" for c in "bcdef"]
        self.run_all([(s, "hello") for s in sids])
        self.assertEqual(self.peak, 3)

    def test_a_failed_delivery_does_not_block_the_next(self):
        a = "1" * 8 + "-0003"
        self.run_all([(a, "boom first"), (a, "second")])
        starts, _ = self.spans(a)
        self.assertEqual([x for _, x in starts], ["boom first", "second"])
        status = {it["text"]: it["status"] for it in self.srv.load_outbox()}
        self.assertEqual(status["second"], "sent")

    def test_empty_messages_are_not_queued(self):
        self.assertIsNone(self.srv.enqueue({"sessionId": "x" * 8, "text": "   "}))
        self.assertIsNone(self.srv.enqueue({"text": "no session"}))
        self.assertEqual(self.srv.load_outbox(), [])


# ---------------------------------------------------------------- 2. HTTP guards


class HttpGuards(TempHome):
    def setUp(self):
        super().setUp()
        self.httpd = self.srv.Server(("127.0.0.1", 0), self.srv.Handler)
        self.port = self.httpd.server_address[1]
        self.assertNotEqual(self.port, 7317)
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        self.addCleanup(self.httpd.server_close)
        self.addCleanup(self.httpd.shutdown)

    def call(self, method, path, *, host=None, headers=None, body=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        conn.putrequest(method, path, skip_host=True, skip_accept_encoding=True)
        conn.putheader("Host", host or f"127.0.0.1:{self.port}")
        data = json.dumps(body).encode() if body is not None else b""
        for k, v in (headers or {}).items():
            conn.putheader(k, v)
        if method == "POST":
            conn.putheader("Content-Type", "application/json")
            conn.putheader("Content-Length", str(len(data)))
        conn.endheaders(data if method == "POST" else None)
        r = conn.getresponse()
        out = r.status, r.read()
        conn.close()
        return out

    OK = {"X-Agent-Office": "1"}

    def test_a_foreign_host_is_refused(self):
        for host in ("evil.example", "evil.example:7317", "localhost.evil.example", "127.0.0.1.evil.example"):
            self.assertEqual(self.call("GET", "/api/state", host=host)[0], 403, host)
            self.assertEqual(self.call("POST", "/api/tasks", host=host, headers=self.OK, body={})[0], 403, host)
        self.assertEqual(self.call("GET", "/", host=f"localhost:{self.port}")[0], 200)

    def test_a_post_needs_the_header_and_a_local_origin(self):
        add = {"op": "add", "text": "Water the plants"}
        self.assertEqual(self.call("POST", "/api/tasks", body=add)[0], 403)
        self.assertEqual(self.call("POST", "/api/tasks", headers={"X-Agent-Office": "0"}, body=add)[0], 403)
        for origin in ("http://evil.example", "https://localhost:7317", "http://localhost.evil.example:80",
                       "null", "http://127.0.0.1:7317.evil.example"):
            h = {**self.OK, "Origin": origin}
            self.assertEqual(self.call("POST", "/api/tasks", headers=h, body=add)[0], 403, origin)
        self.assertFalse(os.path.exists(os.path.join(self.srv.DATA_DIR, "tasks.json")), "a refused post wrote")
        h = {**self.OK, "Origin": f"http://localhost:{self.port}"}
        status, raw = self.call("POST", "/api/tasks", headers=h, body=add)
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(raw)[0]["text"], "Water the plants")

    def test_chat_refuses_ids_that_are_not_session_ids(self):
        for bad in ("../../etc/passwd", "..%2F..%2Fsecrets", "abc", "zzzzzzzz-zzzz", "a" * 65, "%2E%2E%2F%2E%2E",
                    "abcdef12%2F..", "abcdef12%20x"):
            self.assertEqual(self.call("GET", f"/api/chat?id={bad}")[0], 400, bad)
        status, raw = self.call("GET", "/api/chat?id=" + str(uuid.uuid4()))
        self.assertEqual((status, json.loads(raw)), (200, {"messages": []}))

    def test_chat_refuses_an_id_with_a_trailing_line_break(self):
        self.assertEqual(self.call("GET", "/api/chat?id=abcdef12%0A")[0], 400)

    def test_sprites_cannot_leave_their_folder(self):
        outside = os.path.join(self.srv.HERE, "server.py")
        self.assertTrue(os.path.exists(outside))
        for path in ("/sprites/../server.py", "/sprites/..%2Fserver.py", "/sprites/%2E%2E/server.py",
                     "/sprites/..%2F..%2Fetc%2Fpasswd", "/sprites//etc/passwd.png", "/sprites/../config.json",
                     "/sprites/sub/x.png", "/sprites/X.PNG"):
            status, raw = self.call("GET", path)
            self.assertEqual(status, 404, path)
            self.assertNotIn(b"import", raw)
        names = [n for n in os.listdir(os.path.join(self.srv.HERE, "sprites")) if n.endswith(".png")]
        if names:
            self.assertEqual(self.call("GET", "/sprites/" + names[0])[0], 200)


# ---------------------------------------------------------------- 3. nicknames


def agents(*ids):
    return [{"id": i, "name": f"Invented {n}", "title": "", "prompt": ""} for n, i in enumerate(ids)]


class Nicknames(TempHome):
    IDS = [str(uuid.UUID(int=i * 7919 + 1)) for i in range(40)]

    def test_every_agent_gets_a_unique_nickname(self):
        office = agents(*self.IDS)  # more agents than plain nicknames
        self.srv.introduce(office)
        aliases = [a["alias"] for a in office]
        self.assertTrue(all(aliases))
        self.assertEqual(len(set(aliases)), len(aliases))

    def test_a_new_agent_never_takes_a_name_already_in_use(self):
        first = agents(*self.IDS[:3])
        self.srv.introduce(first)
        self.srv.set_person(self.IDS[0], "Captain", "")
        office = agents(*self.IDS[:6])
        self.srv.introduce(office)
        aliases = [a["alias"] for a in office]
        self.assertEqual(aliases[0], "Captain")
        self.assertEqual(len(set(aliases)), len(aliases))

    def test_the_same_after_a_reload(self):
        office = agents(*self.IDS[:5])
        self.srv.introduce(office)
        self.srv.set_person(self.IDS[1], "Lighthouse", "Night watch")
        again = agents(*self.IDS[:5])
        self.srv.introduce(again)
        before = {a["id"]: (a["alias"], a["role"]) for a in again}
        reloaded = load_server(self.home)
        after_list = agents(*self.IDS[:5])
        reloaded.introduce(after_list)
        after = {a["id"]: (a["alias"], a["role"]) for a in after_list}
        self.assertEqual(after, before)
        self.assertEqual(after[self.IDS[1]], ("Lighthouse", "Night watch"))

    def test_empty_fields_go_back_to_automatic(self):
        office = agents(self.IDS[0])
        self.srv.introduce(office)
        auto_alias, auto_role = office[0]["alias"], office[0]["role"]
        self.srv.set_person(self.IDS[0], "Harbour", "Lighthouse keeper")
        office = agents(self.IDS[0])
        self.srv.introduce(office)
        self.assertEqual((office[0]["alias"], office[0]["role"], office[0]["roleSet"]),
                         ("Harbour", "Lighthouse keeper", True))
        self.srv.set_person(self.IDS[0], "  ", "")
        office = agents(self.IDS[0])
        self.srv.introduce(office)
        self.assertEqual((office[0]["alias"], office[0]["role"], office[0]["roleSet"]),
                         (auto_alias, auto_role, False))

    def test_control_characters_are_removed(self):
        self.srv.set_person(self.IDS[0], "Ro\x1b[31mbin", "Te\x07ster")
        office = agents(self.IDS[0])
        self.srv.introduce(office)
        self.assertNotRegex(office[0]["alias"] + office[0]["role"], r"[\x00-\x1f\x7f-\x9f]")


# ---------------------------------------------------------------- 4. starting Claude Code (a stand-in, also on Windows)


class StartingClaude(TempHome):
    def stand_in(self, reply):
        """A fake `claude` that writes down what it was given. On Windows a .cmd file, as npm installs it."""
        folder = os.path.join(self.home, "my tools")
        os.makedirs(folder)
        script = os.path.join(folder, "fake.py")
        with open(script, "w", encoding="utf-8") as f:
            f.write("import json, os, sys\n"
                    "got = {'args': sys.argv[1:], 'text': sys.stdin.buffer.read().decode('utf-8'), 'key': os.environ.get('MY_KEY')}\n"
                    "json.dump(got, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'got.json'), 'w'))\n"
                    f"print(json.dumps({{'result': {reply!r}}}))\n")
        path = os.path.join(folder, "claude.cmd" if os.name == "nt" else "claude")
        with open(path, "w", encoding="utf-8") as f:
            f.write(f'@"{sys.executable}" "{script}" %*\n' if os.name == "nt" else f'#!/bin/sh\nexec "{sys.executable}" "{script}" "$@"\n')
        os.chmod(path, 0o755)
        self.srv.CFG["claude_bin"] = path
        return os.path.join(folder, "got.json")

    def deliver(self, text):
        self.srv.relay(self.srv.enqueue({"sessionId": "a" * 8, "name": "Invented agent", "text": text}))
        return self.srv.load_outbox()[0]

    def test_a_message_goes_out(self):
        os.makedirs(self.srv.CLAUDE)
        with open(os.path.join(self.srv.CLAUDE, "settings.json"), "w", encoding="utf-8") as f:
            json.dump({"env": {"MY_KEY": "kept"}}, f)
        got_path = self.stand_in("SENT")
        item = self.deliver("Please check the \"orders\" page & tell me. شكرا 100%")
        self.assertEqual(item["status"], "sent", item)
        with open(got_path) as f:
            got = json.load(f)
        self.assertIn("Please check the \"orders\" page & tell me. شكرا 100%", got["text"])
        self.assertEqual(got["key"], "kept")
        self.assertEqual(got["args"][got["args"].index("--tools") + 1], "SendMessage,ListAgents")
        self.assertEqual(got["args"][-2:], ["--setting-sources", ""])

    def test_a_refusal_says_why(self):
        self.stand_in("FAILED: no such session")
        item = self.deliver("Hello")
        self.assertEqual((item["status"], item["note"]), ("failed", "FAILED: no such session"))

    def test_an_agent_on_an_old_version_is_told_to_update(self):
        got = self.stand_in("SENT")
        for version, status in (("2.1.100", "failed"), ("2.1.234", "sent"), ("2.2.0", "sent")):
            self.srv.live_sessions = lambda: [{"sessionId": "a" * 8, "version": version}]
            item = self.deliver("Hello")
            self.assertEqual(item["status"], status, version)
            self.assertEqual(os.path.exists(got), status == "sent")
        self.srv.live_sessions = lambda: [{"sessionId": "a" * 8, "version": "2.1.100"}]
        self.assertIn("claude update", self.deliver("Hello")["note"])

    def test_without_claude_code_the_message_says_so(self):
        self.srv.find_claude = lambda: None
        item = self.deliver("Hello")
        self.assertEqual(item["status"], "failed")
        self.assertIn("claude_bin", item["note"])


class Approvals(TempHome):
    def test_risky_questions_need_a_yes_in_the_terminal(self):
        for text, want in (("Shall I push this to GitHub?", True), ("It is ready. Can I delete the old table?", True),
                           ("I pushed it. Do you want daily or instant alerts?", False), ("I will deploy later.", False)):
            self.assertEqual(self.srv.parse_ask(text, {}, False)["approve"], want, text)


if __name__ == "__main__":
    unittest.main()
