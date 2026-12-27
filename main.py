#!/usr/bin/env python3
"""The alarm clock files its excuse note: one line into entry.txt."""

import os
import sys
import tempfile
from pathlib import Path

TEXT = 'Please excuse my owner: I rang with the confidence of a fire drill, they negotiated like a hostage, and the snooze button, as always, folded first.'
MAX_CHARS = 180


def validate(text):
    # A single tidy line: present, unpadded, within the cap.
    if not isinstance(text, str) or not text:
        raise ValueError("empty entry")
    if text != text.strip():
        raise ValueError("entry has leading or trailing whitespace")
    if any(ch in text for ch in ("\n", "\r", "\t")):
        raise ValueError("entry must be one line")
    if len(text) > MAX_CHARS:
        raise ValueError("entry exceeds %d characters (%d)" % (MAX_CHARS, len(text)))
    return text


def destination():
    # Harness directory wins; /output is the standing fallback.
    chosen = os.getenv("MAKEFUN_OUTPUT_DIR") or "/output"
    return Path(chosen).expanduser() / "entry.txt"


def atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, scratch = tempfile.mkstemp(prefix="entry-", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(scratch, path)
        os.chmod(path, 0o644)
    except BaseException:
        if os.path.exists(scratch):
            os.unlink(scratch)
        raise


def main():
    line = validate(TEXT)
    body = line + "\n"
    path = destination()
    atomic_write(path, body)
    if path.read_text(encoding="utf-8") != body:
        raise SystemExit("verification failed: entry.txt differs from intended line")
    print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
