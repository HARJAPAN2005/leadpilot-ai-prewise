"""Local high-signal secret checks against tracked files and reachable history."""

import re
import subprocess
import sys


def git(*args):
    return subprocess.check_output(["git", *args])


pattern = re.compile(
    rb'(?:gh[pousr]_[\w]{25,}|github_pat_\w{35,}|sk-[\w-]{25,}|AKIA[A-Z0-9]{16}|-----BEGIN (?:RSA |EC )?PRIVATE KEY|(?i:password|secret|api_key|admin_key|webhook_key)[ \t]*=[ \t]*["\x27]?[\w/+.-]{12,})'
)
seen = set()
for rev in [*git("rev-list", "HEAD").decode().split(), None]:
    files = git("ls-tree", "-r", rev) if rev else git("ls-files", "-s")
    for row in files.splitlines():
        meta, path = row.split(b"\t", 1)
        blob = meta.split()[2 if rev else 1].decode()
        if path.endswith((b".db", b".env", b".pem")):
            sys.exit("Private filename")
        if blob in seen:
            continue
        seen.add(blob)
        if pattern.search(git("cat-file", "blob", blob)):
            sys.exit("Check " + path.decode())
print(len(seen), "distinct indexed and historical blobs checked. No matching secrets.")

