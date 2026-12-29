#!/usr/bin/env python3
from pathlib import Path
import re

p = Path("index.html"); s = p.read_text(); changed = []

# --- A. custRides cards: find the template line building each ride card ---
# Look in the block around line 1370 for the opening tag of the card element.
block_start = s.find("$('custRides').innerHTML")
if block_start == -1:
    block_start = s.find("custRides').innerHTML")
block_end = s.find("}).join('')", block_start) if block_start != -1 else -1
if block_start != -1 and block_end != -1:
    block = s[block_start:block_end+12]
    # if the card opening tag is a <div class="card ..."> inside the map, add data attrs
    m = re.search(r'(<div\s+class="card[^"]*")\s*(>)', block)
    if m and 'data-ride-id' not in block:
        patched = block[:m.start()] + m.group(1) + ' data-ride-id="${esc(r.id)}" data-ride-status="${esc(r.status)}"' + m.group(2) + block[m.end():]
        s = s[:block_start] + patched + s[block_end+12:]
        changed.append("custRides card attrs")

# --- B. live card: inject pickup code pill into liveInfo ---
anchor = "$('liveInfo').innerHTML = `<div class=\"live-line\">${esc(line)}</div>${who}"
if anchor in s and 'dfmStartCodeLine' in s:
    if 'dfmStartCodeLine(live' not in s and 'dfmStartCodeLine(cur' not in s:
        # locate the closing backtick of this template on the same statement
        line_end = s.find('`;', s.find(anchor))
        if line_end != -1:
            tail = '${dfmStartCodeLine(cur)}'
            s = s[:line_end] + tail + s[line_end:]
            changed.append("live card pickup code")

p.write_text(s)
print("changed:", ", ".join(changed) if changed else "(nothing — already wired)")
