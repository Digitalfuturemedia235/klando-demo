#!/usr/bin/env python3
from pathlib import Path
import subprocess, re

pre = subprocess.check_output(["git", "show", "74bbe2b:index.html"]).decode()
cur = Path("index.html").read_text()

pre_ms = list(re.finditer(r'(<script[^>]*>)(.*?)</script>', pre, re.S))
pre_m = max(pre_ms, key=lambda m: len(m.group(2)))
cur_ms = list(re.finditer(r'(<script[^>]*>)(.*?)</script>', cur, re.S))
cur_m = max(cur_ms, key=lambda m: len(m.group(2)))

print("pre main len:", len(pre_m.group(2)), "| has function boot:", "function boot" in pre_m.group(2))
print("cur main len:", len(cur_m.group(2)), "| has function boot:", "function boot" in cur_m.group(2))
print("cur main starts:", cur_m.group(2)[:90].replace("\n"," "))

assert "function boot" in pre_m.group(2), "abort: pre missing boot"
assert "function boot" in cur_m.group(2), "abort: cur missing boot"

new = cur[:cur_m.start()] + pre_m.group(0) + cur[cur_m.end():]
Path("index.html").write_text(new)
print("main block replaced with 74bbe2b version; new size:", len(new))
