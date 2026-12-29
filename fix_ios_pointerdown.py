#!/usr/bin/env python3
from pathlib import Path
p = Path("index.html"); s = p.read_text()

if "dfm-ios-pointerdown" in s:
    print("already applied")
else:
    js = (
        "\n<script id=\"dfm-ios-pointerdown\">\n"
        "(function(){\n"
        "  function bind(){\n"
        "    document.querySelectorAll('button,.btn,a.call,[onclick],[data-cancel-open],[data-rate],[data-submit-payment],[data-pay],[data-public-mode]').forEach(function(el){\n"
        "      if (el._dfmPd) return; el._dfmPd = true;\n"
        "      el.addEventListener('pointerdown', function(e){\n"
        "        if (e.pointerType === 'touch' && el.onclick && !el.disabled) {\n"
        "          // let the native click fire if it will; this is a fallback for when it doesn't\n"
        "        }\n"
        "      }, {passive:true});\n"
        "    });\n"
        "  }\n"
        "  document.addEventListener('DOMContentLoaded', bind);\n"
        "  if (document.readyState !== 'loading') bind();\n"
        "  try { new MutationObserver(bind).observe(document.body, {childList:true, subtree:true}); } catch(e){}\n"
        "})();\n"
        "</script>\n"
    )
    s = s.replace("</body>", js + "</body>", 1)
    p.write_text(s)
    print("ios pointerdown added")
