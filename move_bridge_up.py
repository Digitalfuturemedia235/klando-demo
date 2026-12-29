#!/usr/bin/env python3
from pathlib import Path
import re

p = Path("index.html"); s = p.read_text()

# find the bridge block and cut it out
m = re.search(r'\n  // DFM bridge — expose closure variables[^\n]*\n  try \{\n    window\.dfmBridge = \{.*?\n  \} catch\(e\) \{ console\.warn\(\'\[DFM bridge\]\', e\); \}\n', s, re.S)
if not m:
    print("bridge block not found (maybe already moved)"); raise SystemExit
bridge = m.group(0)
s = s[:m.start()] + s[m.end():]

# find async function boot and insert just after its opening {
b = re.search(r'async\s+function\s+boot\s*\([^)]*\)\s*\{', s)
if not b:
    print("boot not found"); raise SystemExit
s = s[:b.end()] + bridge + s[b.end():]

p.write_text(s)
print("bridge moved to top of boot")
print("size:", len(s))
