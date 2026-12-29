#!/usr/bin/env python3
from pathlib import Path
p = Path("index.html"); s = p.read_text()

if "dfm-ios-tap" in s:
    print("already applied")
else:
    css = (
        "\n<style id=\"dfm-ios-tap\">\n"
        "button,.btn,a.call,[onclick],[data-cancel-open],[data-rate],"
        "[data-submit-payment],[data-pay],[data-public-mode],"
        "[data-ride-id],[data-ride-status],select,input[type=checkbox]{"
        "touch-action:manipulation;"
        "-webkit-tap-highlight-color:transparent;"
        "cursor:pointer;"
        "}\n"
        "</style>\n"
    )
    s = s.replace("</head>", css + "</head>", 1)
    p.write_text(s)
    print("ios tap css added")
