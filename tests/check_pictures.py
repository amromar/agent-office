"""Ask a running Agent Office for all its pictures at the same moment and check each one against the files."""
import json
import os
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

URL = "http://127.0.0.1:%s" % sys.argv[1]
SPRITES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sprites")


def get(path):
    with urllib.request.urlopen(URL + path, timeout=20) as r:
        return r.read()


def same(name):
    with open(os.path.join(SPRITES, name), "rb") as f:
        return get("/sprites/" + name) == f.read()


art = json.loads(get("/api/state"))["art"]
assert sorted(art) == sorted(os.listdir(SPRITES)), "the server lists other pictures than the folder has"
with ThreadPoolExecutor(64) as pool:
    results = list(pool.map(same, art * 8))
assert all(results), "%d pictures arrived damaged" % results.count(False)
print(len(art), "pictures, asked for 8 times each at once: all fine")
