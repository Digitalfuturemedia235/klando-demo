#!/usr/bin/env python3
from pathlib import Path
from collections import Counter
import re

base = Path.cwd()
src = (base / "index.html").read_text()
out = []
def p(*a): out.append(" ".join(str(x) for x in a))

ids = re.findall(r'\bid="([^"]+)"', src)
dup = {k: v for k, v in Counter(ids).items() if v > 1}
p("== duplicate ids:", len(dup), sorted(dup)[:15])

funcs = re.findall(r'\bfunction\s+([A-Za-z_$][\w$]*)\s*\(', src)
fd = {k: v for k, v in Counter(funcs).items() if v > 1}
p("== duplicate function names:", fd or "none")
unused = sorted(f for f in set(funcs) if len(re.findall(r'\b' + re.escape(f) + r'\b', src)) <= 1)
p("== never-referenced functions:", len(unused), unused[:40])

allow = ("esc(", "t(", "money(", "ic(", "pill(", "ratingLine(", "itemLabel(", "reasonLabel(",
         "payLabel(", "payNumber(", "finalFare(", "eta(", "Math.", "Number(", "String(", "km.toFixed", "dist(")
inter = re.findall(r'\$\{([^{}]{1,140})\}', src)
susp = sorted({e.strip() for e in inter if not e.strip().startswith(allow)})
p("== template interpolations:", len(inter), "| review:", len(susp))
for e in susp[:40]:
    p("   ${...}", e)

hero = [m.start() for m in re.finditer(r'heroLabel\s*:', src)]
p("== heroLabel occurrences:", len(hero))
dicts = []
for pos in hero:
    head = src[:pos]
    m = None
    for mm in re.finditer(r'(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*\{', head):
        m = mm
    if m:
        dicts.append((m.group(1), m.start()))
seen = set(); names = []
for name, sp in dicts:
    if name in seen: continue
    seen.add(name); names.append((name, sp))
p("== dict candidates:", [n for n, _ in names])

def block_at(sp):
    i = src.find("{", sp); depth = 0; j = i
    while j < len(src):
        c = src[j]
        if c == "{": depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0: break
        j += 1
    return src[i:j + 1]

keyre = re.compile(r"([A-Za-z_$][\w$]*)\s*:\s*['\"`]")
blocks = {}
for name, sp in names:
    blocks[name] = set(keyre.findall(block_at(sp)))
if len(blocks) >= 2:
    ks = list(blocks)
    a, b = blocks[ks[0]], blocks[ks[1]]
    used = set(re.findall(r'data-i18n(?:-ph)?="([^"]+)"', src)) | set(re.findall(r"\bt\(\s*['\"]([A-Za-z_$][\w$]*)['\"]", src))
    p("== i18n:", ks[0], len(a), "|", ks[1], len(b), "| used", len(used))
    p("   missing in", ks[0], ":", sorted(used - a)[:20])
    p("   missing in", ks[1], ":", sorted(used - b)[:20])
    p("   only in", ks[0], ":", sorted(a - b)[:20])
    p("   only in", ks[1], ":", sorted(b - a)[:20])
    p("   defined but unused:", len((a | b) - used))

lab = set(re.findall(r'<label[^>]*\bfor="([^"]+)"', src))
bad = []
for tag in re.findall(r'<(?:input|select|textarea)\b[^>]*>', src):
    if 'type="hidden"' in tag: continue
    if 'aria-label' in tag or 'aria-labelledby' in tag: continue
    mid = re.search(r'\bid="([^"]+)"', tag)
    if mid and mid.group(1) in lab: continue
    bad.append(mid.group(1) if mid else tag[:70])
p("== inputs without label:", len(bad), bad[:12])

imgs = re.findall(r'<img\b[^>]*>', src)
p("== img without alt:", sum(1 for i in imgs if 'alt=' not in i), "/", len(imgs))
p("== inline on* attrs:", len(re.findall(r'\son(?:click|change|input|submit|load|error|blur|focus)=', src)))
for pat in ("E&Bz", "E&amp;Bz", "ebz-", "klando", "Klando"):
    p("== '%s':" % pat, src.count(pat))
p("== CSP meta:", "Content-Security-Policy" in src, "| viewport-fit:", "viewport-fit=cover" in src)
ml = re.search(r'<html[^>]*lang="([^"]*)"', src)
p("== html lang:", ml.group(1) if ml else "none")
p("== size bytes:", len(src))

rep = "\n".join(out)
print(rep)
(base / "static_audit.txt").write_text(rep)
