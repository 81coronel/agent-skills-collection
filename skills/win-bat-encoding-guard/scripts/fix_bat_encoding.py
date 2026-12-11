#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Normalise Windows .bat/.cmd files so cmd.exe stops mangling Chinese text.

What it fixes, in order:

1. **Encoding** — a UTF-8 file (with or without BOM) that cmd.exe reads as GBK
   shows mojibake and can split a line into fragments that look like commands.
   We decode whatever is there, then write back as **GBK (cp936) + CRLF**.
2. **`chcp 65001`** — switching the console to UTF-8 does NOT make cmd parse the
   file as UTF-8; it only changes the console output page. Removing it is part of
   the fix, not an optional extra.
3. **Line endings** — LF-only files behave inconsistently; force CRLF.
4. **`chcp 936` hardening** (opt-in, `--harden`) — insert `chcp 936 >nul` right
   after `@echo off` so the console page matches the file encoding.

Every modified file gets a `.bak-<timestamp>` sibling. Nothing is deleted.

Usage:
    python fix_bat_encoding.py script.cmd
    python fix_bat_encoding.py "D:\\Scripts" --harden
    python fix_bat_encoding.py a.bat b.cmd --dry-run
"""
import argparse
import datetime
import os
import sys

TS = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")


def decode_any(raw: bytes):
    """Decode a batch file, returning (text, source_encoding)."""
    body = raw[3:] if raw[:3] == b"\xef\xbb\xbf" else raw
    for enc in ("utf-8", "gbk"):
        try:
            return body.decode(enc), enc
        except UnicodeDecodeError:
            continue
    return body.decode("gbk", "replace"), "gbk(replace)"


def collect(targets):
    out = []
    for t in targets:
        if os.path.isdir(t):
            for root, dirs, files in os.walk(t):
                dirs[:] = [d for d in dirs if d not in ("__pycache__", ".git", "node_modules")]
                out += [os.path.join(root, f) for f in files
                        if f.lower().endswith((".bat", ".cmd"))]
        elif os.path.isfile(t):
            out.append(t)
        else:
            print(f"  ! not found: {t}")
    return out


def fix_one(path, harden=False, dry_run=False):
    raw = open(path, "rb").read()
    if not raw:
        return "empty"

    text, src_enc = decode_any(raw)
    lines = text.replace("\r\n", "\n").split("\n")

    removed_chcp = 0
    kept = []
    for ln in lines:
        if ln.strip().lower().startswith("chcp 65001"):
            removed_chcp += 1
            continue
        kept.append(ln)

    if harden and not any(l.strip().lower().startswith("chcp 936") for l in kept):
        inserted = False
        out = []
        for ln in kept:
            out.append(ln)
            if not inserted and ln.strip().lower().startswith("@echo off"):
                out.append("chcp 936 >nul")
                inserted = True
        if not inserted:
            out = ["chcp 936 >nul"] + out
        kept = out

    new_text = "\r\n".join(kept)
    new_bytes = new_text.encode("gbk", "replace")

    needs = (new_bytes != raw) or removed_chcp
    if not needs:
        return "ok"

    if dry_run:
        return f"would fix ({src_enc} -> gbk, -{removed_chcp} chcp65001)"

    with open(path + f".bak-{TS}", "wb") as fh:
        fh.write(raw)
    with open(path, "wb") as fh:   # binary mode: our CRLF bytes are written as-is
        fh.write(new_bytes)
    return f"fixed ({src_enc} -> gbk, -{removed_chcp} chcp65001)"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("targets", nargs="+", help="files or directories")
    ap.add_argument("--harden", action="store_true", help="also insert 'chcp 936 >nul' after @echo off")
    ap.add_argument("--dry-run", action="store_true", help="report only, change nothing")
    args = ap.parse_args()

    files = collect(args.targets)
    if not files:
        print("no .bat/.cmd files found")
        return 1

    print(f"scanning {len(files)} file(s)\n")
    changed = 0
    for p in sorted(files):
        try:
            res = fix_one(p, harden=args.harden, dry_run=args.dry_run)
        except Exception as exc:
            print(f"  ERR  {p}  ({type(exc).__name__}: {exc})")
            continue
        if res != "ok":
            changed += 1
            print(f"  {res:<52} {p}")

    print(f"\n{changed} file(s) {'need attention' if args.dry_run else 'modified'}")
    if args.dry_run and changed:
        print("re-run without --dry-run to apply (backups are created automatically)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
