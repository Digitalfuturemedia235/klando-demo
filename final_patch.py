#!/usr/bin/env python3
import re
from pathlib import Path

p = Path("index.html")
s = p.read_text()
changed = []

# 1. Delete dead boot() (only definition exists, 0 callers)
m = re.search(r'function boot\s*\([^)]*\)\s*\{', s)
if m:
    # brace-match from the opening brace
    i = m.end() - 1
    depth = 0; j = i
    while j < len(s):
        if s[j] == '{': depth += 1
        elif s[j] == '}':
            depth -= 1
            if depth == 0: break
        j += 1
    end = j + 1
    # also eat a trailing semicolon/newline
    while end < len(s) and s[end] in '; \t':
        end += 1
    if end < len(s) and s[end] == '\n':
        end += 1
    s = s[:m.start()] + s[end:]
    changed.append("deleted dead boot()")

# 2. Add aria-label to rateComplaint checkbox
if 'id="rateComplaint"' in s and 'aria-label' not in s[s.find('id="rateComplaint"')-10:s.find('id="rateComplaint"')+120]:
    s = s.replace('<input id="rateComplaint"',
                  '<input id="rateComplaint" aria-label="Signaler un problème / Report an issue"', 1)
    changed.append("aria-label rateComplaint")

# 3. Add aria-label to pinInput
if 'id="pinInput"' in s and 'aria-label' not in s[s.find('id="pinInput"')-10:s.find('id="pinInput"')+150]:
    s = s.replace('<input id="pinInput"',
                  '<input id="pinInput" aria-label="Code PIN du client / Customer PIN"', 1)
    changed.append("aria-label pinInput")

# 4. Add SRI to Leaflet JS (any tag form)
JS_HASH = "sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo="
def add_attrs(tag):
    if "integrity=" not in tag:
        tag = tag[:-1] + f' integrity="{JS_HASH}" crossorigin="anonymous">'
    return tag
def pat(m):
    t = m.group(0)
    if "leaflet@1.9" in t and "leaflet.js" in t and "integrity=" not in t:
        return add_attrs(t)
    return t
s2 = re.sub(r'<script[^>]*leaflet[^>]*>', pat, s)
if s2 != s:
    s = s2
    changed.append("SRI leaflet.js")

p.write_text(s)
print("changed:", ", ".join(changed) if changed else "(nothing — already applied)")
