#!/usr/bin/env python3
from pathlib import Path
p = Path("index.html"); s = p.read_text()

if "dfm-ios-clicks" in s:
    print("already applied")
else:
    css = r'''
<style id="dfm-ios-clicks">
/* iOS Safari: the exact hit target (including children) must have cursor:pointer */
button, .btn, a.call, [onclick], [data-cancel-open], [data-rate],
[data-submit-payment], [data-pay], [data-public-mode],
[data-ride-id], [data-ride-status], [data-sos],
button *, .btn *, a.call *, [onclick] *, [data-cancel-open] *,
[data-rate] *, [data-submit-payment] *, [data-pay] *,
[data-public-mode] *, [data-ride-id] *, [data-ride-status] *, [data-sos] * {
  cursor: pointer !important;
  touch-action: manipulation !important;
  -webkit-tap-highlight-color: transparent !important;
  pointer-events: auto !important;
}
/* Hidden fixed overlays can still swallow taps on iOS even with visibility:hidden */
[aria-hidden="true"], .hide, [hidden] {
  pointer-events: none !important;
}
body { cursor: default; }
</style>
'''
    s = s.replace("</head>", css + "</head>", 1)
    # ontouchstart="" on body is a known iOS click-unlock hack
    if '<body' in s and 'ontouchstart' not in s.split('<body')[1][:80]:
        s = s.replace('<body', '<body ontouchstart=""', 1)
    p.write_text(s)
    print("ios clicks css + ontouchstart applied")
