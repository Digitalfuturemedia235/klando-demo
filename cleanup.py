#!/usr/bin/env python3
from pathlib import Path
import re

p = Path("index.html"); s = p.read_text(); changed = []

# 1. remove on-page debug panel (div + script)
n = len(s)
s = re.sub(r'<div id="dfm-onpage-debug".*?</div>\s*', '', s, flags=re.S)
s = re.sub(r'<script id="dfm-onpage-debug">.*?</script>\s*', '', s, flags=re.S)
if len(s) != n: changed.append("debug panel removed")

# 2. remove SW killswitch (offline comes back; sw.js cache bumped below)
n = len(s)
s = re.sub(r'<script id="dfm-sw-killswitch">.*?</script>\s*', '', s, flags=re.S)
if len(s) != n: changed.append("sw killswitch removed")

# 3. rewire ride cards: data-ride-id/status inside rideHtml()
m = re.search(r'function rideHtml\s*\(\s*r\s*,\s*actions\s*\)\s*\{', s)
if m and 'data-ride-id' not in s[m.end():m.end()+1200]:
    seg = s[m.end():m.end()+1500]
    mm = re.search(r'<div\s+class="card[^"]*"', seg)
    if mm:
        pos = m.end() + mm.end()
        s = s[:pos] + ' data-ride-id="${esc(r.id)}" data-ride-status="${esc(r.status)}"' + s[pos:]
        changed.append("ride card data-ride-id/status")

# 4. pickup code pill on customer live card
anchor = 'data-sos="${esc(r.id)}">🆘 SOS</button></div>'
if anchor in s and 'dfmStartCodeLine(r)' not in s:
    s = s.replace(anchor, anchor + '${dfmStartCodeLine(r)}', 1)
    changed.append("start_code pill on live card")

# 5. businessCta fallback: show login view (works without access to closure)
if 'dfm-bizcta-fallback' not in s:
    js = '''
<script id="dfm-bizcta-fallback">
document.addEventListener('click', function(e){
  var b = e.target && e.target.closest ? e.target.closest('#businessCta') : null;
  if (!b || b.onclick) return;
  var v = document.getElementById('vAuth');
  if (v) { v.classList.remove('hide'); v.scrollIntoView({behavior:'smooth', block:'start'}); }
}, true);
</script>
'''
    s = s.replace('</body>', js + '</body>', 1)
    changed.append("businessCta fallback")

p.write_text(s)
print("changed:", ", ".join(changed) if changed else "(nothing)")

# diagnostics
for tag in ('dfmStartCodeLine','dfmReceiptHtml','dfmLostItem','dfmInjectRideButtons','dfmSaved',
            'data-ride-id','data-ride-status','dfm-quality-js'):
    print(f"  {tag:24s}:", s.count(tag))

# 6. bump SW cache version
sw = Path("sw.js")
if sw.exists():
    t = sw.read_text()
    t2 = re.sub(r'dfm-mobility-v(\d+)', lambda m: "dfm-mobility-v" + str(int(m.group(1)) + 1), t)
    if t2 != t:
        sw.write_text(t2); print("  sw.js cache bumped")
