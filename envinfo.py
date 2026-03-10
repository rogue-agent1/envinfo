#!/usr/bin/env python3
"""envinfo - Environment and shell information reporter.

One file. Zero deps. Debug your env.

Usage:
  envinfo.py                    → full environment report
  envinfo.py path               → show PATH entries
  envinfo.py shell              → shell info
  envinfo.py python             → Python info
  envinfo.py search TERM        → search env vars
  envinfo.py diff env1 env2     → compare two env dumps
  envinfo.py --json             → JSON output
"""

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys


def cmd_full(args):
    data = {
        "shell": os.environ.get("SHELL", "?"),
        "user": os.environ.get("USER", "?"),
        "home": os.environ.get("HOME", "?"),
        "cwd": os.getcwd(),
        "hostname": platform.node(),
        "os": f"{platform.system()} {platform.release()}",
        "arch": platform.machine(),
        "python": sys.version.split()[0],
        "python_path": sys.executable,
        "path_entries": len(os.environ.get("PATH", "").split(":")),
        "env_vars": len(os.environ),
        "term": os.environ.get("TERM", "?"),
        "lang": os.environ.get("LANG", "?"),
        "editor": os.environ.get("EDITOR", os.environ.get("VISUAL", "?")),
    }
    if args.json:
        print(json.dumps(data, indent=2))
    else:
        for k, v in data.items():
            print(f"  {k:15s} {v}")


def cmd_path(args):
    paths = os.environ.get("PATH", "").split(":")
    for i, p in enumerate(paths, 1):
        exists = "✅" if os.path.isdir(p) else "❌"
        items = len(os.listdir(p)) if os.path.isdir(p) else 0
        print(f"  {i:3d} {exists} {p} ({items} items)")


def cmd_shell(args):
    shell = os.environ.get("SHELL", "unknown")
    print(f"  Shell:    {shell}")
    print(f"  TERM:     {os.environ.get('TERM', '?')}")
    print(f"  EDITOR:   {os.environ.get('EDITOR', os.environ.get('VISUAL', '?'))}")
    print(f"  PAGER:    {os.environ.get('PAGER', '?')}")
    print(f"  LANG:     {os.environ.get('LANG', '?')}")
    print(f"  COLUMNS:  {os.environ.get('COLUMNS', shutil.get_terminal_size().columns)}")
    print(f"  LINES:    {os.environ.get('LINES', shutil.get_terminal_size().lines)}")


def cmd_python(args):
    print(f"  Version:    {sys.version}")
    print(f"  Executable: {sys.executable}")
    print(f"  Prefix:     {sys.prefix}")
    print(f"  Platform:   {sys.platform}")
    print(f"  Path:")
    for p in sys.path:
        print(f"    {p}")
    venv = os.environ.get("VIRTUAL_ENV")
    if venv:
        print(f"  Virtualenv: {venv}")


def cmd_search(args):
    term = args.term.lower()
    found = 0
    for k, v in sorted(os.environ.items()):
        if term in k.lower() or term in v.lower():
            val = v[:80]
            print(f"  {k}={val}")
            found += 1
    if not found:
        print(f"No env vars matching '{args.term}'")


def cmd_diff(args):
    def parse_env(path):
        env = {}
        with open(path) as f:
            for line in f:
                if "=" in line:
                    k, v = line.strip().split("=", 1)
                    env[k] = v
        return env

    env1 = parse_env(args.file1)
    env2 = parse_env(args.file2)
    all_keys = sorted(set(env1) | set(env2))
    for k in all_keys:
        if k in env1 and k not in env2:
            print(f"  - {k}={env1[k][:60]}")
        elif k in env2 and k not in env1:
            print(f"  + {k}={env2[k][:60]}")
        elif env1[k] != env2[k]:
            print(f"  ~ {k}")
            print(f"    - {env1[k][:60]}")
            print(f"    + {env2[k][:60]}")


def main():
    p = argparse.ArgumentParser(description="Environment information reporter")
    p.add_argument("--json", action="store_true")
    sub = p.add_subparsers(dest="cmd")

    sub.add_parser("path")
    sub.add_parser("shell")
    sub.add_parser("python")

    s = sub.add_parser("search")
    s.add_argument("term")

    s = sub.add_parser("diff")
    s.add_argument("file1")
    s.add_argument("file2")

    args = p.parse_args()
    cmds = {"path": cmd_path, "shell": cmd_shell, "python": cmd_python,
            "search": cmd_search, "diff": cmd_diff}
    if args.cmd:
        return cmds[args.cmd](args) or 0
    return cmd_full(args) or 0


if __name__ == "__main__":
    sys.exit(main())
