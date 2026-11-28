#!/usr/bin/env python3
"""jsonq: validate, pretty-print and query JSON with dotted paths (stdlib only)."""
import argparse
import json
import re
import sys


def parse_path(path):
    """'a.b[2].c' -> ['a', 'b', 2, 'c']"""
    if path in ("", "."):
        return []
    parts = []
    for tok in path.split("."):
        m = re.fullmatch(r"([^\[\]]*)((?:\[-?\d+\])*)", tok)
        if not m:
            raise ValueError("bad path segment: %r" % tok)
        if m.group(1):
            parts.append(m.group(1))
        parts += [int(i) for i in re.findall(r"\[(-?\d+)\]", m.group(2))]
    return parts


def query(data, path):
    for key in parse_path(path):
        try:
            data = data[key]
        except (KeyError, IndexError, TypeError):
            raise KeyError("path not found at %r" % (key,))
    return data


def read_text(path):
    if path == "-":
        return sys.stdin.read()
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file", nargs="?", default="-")
    p.add_argument("-q", "--query", default=".")
    p.add_argument("--compact", action="store_true")
    p.add_argument("--check", action="store_true", help="only validate")
    a = p.parse_args(argv)
    raw = read_text(a.file)
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        print("invalid JSON: line %d column %d: %s" % (e.lineno, e.colno, e.msg), file=sys.stderr)
        return 1
    if a.check:
        print("valid")
        return 0
    try:
        data = query(data, a.query)
    except (KeyError, ValueError) as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
    if isinstance(data, str):
        print(data)
    elif a.compact:
        print(json.dumps(data, separators=(",", ":"), ensure_ascii=False))
    else:
        print(json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
