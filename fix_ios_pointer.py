#!/usr/bin/env python3
from pathlib import Path
p = Path("index.html"); s = p.read_text()

if "dfm-ios-pointer" in s:
    print("already applied")
else:
    css = (
        "\n<style id=\"dfm-ios-pointer\">\n"
        "button, .btn, a.call, [onclick], [data-cancel-open], [data-rate], "
        "[data-submit-payment], [data-pay], [data-public-mode] {\n"
        "  cursor: pointer;\n"
        "}\n"
        "button *, .btn *, a.call *, [onclick] *, [data-cancel-open] *, "
        "[data-rate] *, [data-submit-payment] *, [data-pay] *, [data-public-mode] * {\n"
        "  cursor: pointer;\n"
        "  pointer-events: auto;\n"
        "}\n"
        "</style>\n"
    )
    s = s.replace("</head>", css + "</head>", 1)
    p.write_text(s)
    print("ios pointer css added")
