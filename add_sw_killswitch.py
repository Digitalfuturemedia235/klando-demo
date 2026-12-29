#!/usr/bin/env python3
from pathlib import Path
p = Path("index.html"); s = p.read_text()

if "dfm-sw-killswitch" in s:
    print("already applied")
else:
    js = (
        "\n<script id=\"dfm-sw-killswitch\">\n"
        "if ('serviceWorker' in navigator) {\n"
        "  navigator.serviceWorker.getRegistrations().then(function(regs){\n"
        "    regs.forEach(function(r){ r.unregister(); });\n"
        "  });\n"
        "  if (window.caches) caches.keys().then(function(keys){\n"
        "    keys.forEach(function(k){ caches.delete(k); });\n"
        "  });\n"
        "}\n"
        "</script>\n"
    )
    s = s.replace("</body>", js + "</body>", 1)
    p.write_text(s)
    print("sw killswitch added")
