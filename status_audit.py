from pathlib import Path
import re
s = Path("index.html").read_text()

print("--- markers ---")
for tag in ("dfm-onpage-debug","dfm-sw-killswitch","dfm-bizcta-fallback",
            "data-ride-id","data-ride-status","dfmStartCodeLine(r)",
            "window.dfmBridge","dfm-quality-js"):
    print("  %-24s %d" % (tag, s.count(tag)))

print("\n--- I18N audit ---")
i = s.find("const I18N")
def blk(t, i0, o, c):
    i = t.index(o, i0); d = 0
    for j in range(i, len(t)):
        if t[j] == o: d += 1
        elif t[j] == c:
            d -= 1
            if d == 0: return t[i:j+1]
    return ""
B = blk(s, i, "{", "}")
fr = blk(B, B.index("fr"), "{", "}")
en = blk(B, B.index("en"), "{", "}")
kx = re.compile(r"([A-Za-z_$][\w$]*)\s*:\s*['\"`]")
frk = set(kx.findall(fr)); enk = set(kx.findall(en))
used = set(re.findall(r'data-i18n(?:-ph)?="([^"]+)"', s)) | set(re.findall(r"\bt\(\s*['\"]([A-Za-z_$][\w$]*)['\"]", s))
print("  fr keys %d | en keys %d | used %d" % (len(frk), len(enk), len(used)))
print("  missing in fr:", sorted(used - frk))
print("  missing in en:", sorted(used - enk))
print("  only fr:", sorted(frk - enk)[:15])
print("  only en:", sorted(enk - frk)[:15])
