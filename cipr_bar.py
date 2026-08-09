#!/usr/bin/env python3
# <xbar.title>CIPRBar</xbar.title>
# <xbar.version>1.0</xbar.version>
# <xbar.author>Sudarshan</xbar.author>
# <xbar.desc>Menu-bar GitHub Actions status + open PRs across watched repos.</xbar.desc>
# <xbar.dependencies>python3,gh</xbar.dependencies>
"""CIPRBar — SwiftBar/xbar plugin. [UNVERIFIED — needs gh auth + network]

Reads watched repos from ~/Library/Application Support/CIPRBar/repos.txt (one "owner/repo"
per line) and shows, per repo: latest CI run conclusion + open PR count. Click a repo to
open it on GitHub.
"""
import os
import sys
import json
import subprocess
from pathlib import Path

CONF = Path.home() / "Library" / "Application Support" / "CIPRBar" / "repos.txt"


def gh_json(args):
    try:
        r = subprocess.run(["gh"] + args, capture_output=True, text=True, timeout=20)
        return json.loads(r.stdout) if r.returncode == 0 and r.stdout.strip() else None
    except (OSError, subprocess.TimeoutExpired, json.JSONDecodeError):
        return None


def repos():
    if not CONF.exists():
        return []
    return [l.strip() for l in CONF.read_text().splitlines() if l.strip() and "/" in l]


ICON = {"success": "🟢", "failure": "🔴", "in_progress": "🟡", "queued": "⚪️", None: "⚪️"}

watched = repos()
print("⚙️")
print("---")
if not watched:
    print("No repos watched")
    print(f"-- Add owner/repo lines to: {CONF}")
for slug in watched:
    runs = gh_json(["run", "list", "-R", slug, "-L", "1", "--json", "conclusion,status,displayTitle"])
    prs = gh_json(["pr", "list", "-R", slug, "--json", "number"])
    concl = runs[0]["conclusion"] if runs else None
    stat = runs[0]["status"] if runs else None
    icon = ICON.get(concl if concl else stat, "⚪️")
    npr = len(prs) if prs else 0
    print(f"{icon} {slug}  · {npr} PR | href=https://github.com/{slug}")
    if runs:
        print(f"-- last: {runs[0].get('displayTitle','')[:60]}")
print("---")
print("About CIPRBar")
print("-- Version: 1.0")
print("-- Author: Sudarshan Chaudhari")
print("-- Company: SudarshanTechLabs")
print("-- © 2026 SudarshanTechLabs. All rights reserved.")
print("-- sunny.sudarshan@gmail.com | href=mailto:sunny.sudarshan@gmail.com")
print("Refresh | refresh=true")
