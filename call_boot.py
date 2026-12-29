#!/usr/bin/env python3
from pathlib import Path
import re

p = Path("index.html"); s = p.read_text()
changed = []

# 1) clean any residual "(async )();" left by the incomplete earlier deletion
if "(async )" in s or "(async)" in s:
    before = s
    s = s.replace("(async )();", "").replace("(async)();", "")
    if s != before:
        changed.append("removed residual '(async )();'")

# 2) locate boot definition and its closing brace
m = re.search(r'(?:async\s+)?function\s+boot\s*\(', s)
if not m:
    print("boot not found"); raise SystemExit(1)
i = s.find("{", m.end())
depth = 0; j = i
while j < len(s):
    c = s[j]
    if c == "{": depth += 1
    elif c == "}":
        depth -= 1
        if depth == 0: break
    j += 1
boot_end = j + 1
print(f"boot def at {m.start()}, ends at {boot_end}")

# 3) add boot() call right after boot's closing brace
marker = "// DFM: restore IIFE call for boot"
if marker in s:
    print("boot call already present")
else:
    ins = "\n\n" + marker + "\nboot().catch(function(e){ console.error('[DFM boot]', e); });\n"
    s = s[:boot_end] + ins + s[boot_end:]
    changed.append("boot(); call inserted")

# 4) improve the READY probe: check lexical globals, not just window.*
old_probe = "var g=function(n){try{return typeof window[n];}catch(e){return 'err';}};"
new_probe = "var g=function(n){try{return eval('typeof '+n);}catch(e){return 'err';}};"
if old_probe in s:
    s = s.replace(old_probe, new_probe, 1)
    changed.append("READY probe: eval-based typeof")

p.write_text(s)
print("changed:", ", ".join(changed) if changed else "(nothing new)")
