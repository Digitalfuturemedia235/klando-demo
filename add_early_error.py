#!/usr/bin/env python3
from pathlib import Path
import re

p = Path("index.html"); s = p.read_text()

if "window.__dfmErrors" in s:
    print("already applied")
    raise SystemExit

early = '''<script id="dfm-early-error">
window.__dfmErrors = [];
window.addEventListener('error', function(e){
  try {
    window.__dfmErrors.push((e.message||'err') + ' @ ' + (e.filename||'inline').split('/').pop() + ':' + (e.lineno||'?') + ':' + (e.colno||'?'));
  } catch(_){}
}, true);
</script>'''

head = re.search(r'<head[^>]*>', s)
if not head:
    print("head not found"); raise SystemExit
s = s[:head.end()] + early + s[head.end():]

# Update the READY log to show more globals + any early errors
old = "log('READY t='+(typeof window.t)+' btns='+document.querySelectorAll('button').length);"
new = ("var g=function(n){try{return typeof window[n];}catch(e){return 'err';}};"
       "var errs=window.__dfmErrors||[];"
       "log('READY t='+g('t')+' $='+g('$')+' esc='+g('esc')+' refresh='+g('refresh')+' btns='+document.querySelectorAll('button').length+' errs='+errs.length);"
       "errs.forEach(function(e){log('EARLY '+e);});")
if old in s:
    s = s.replace(old, new, 1)
    print("READY log updated")
else:
    print("WARN: READY line not matched — will only show early errors via console")

p.write_text(s)
print("early error handler added at head")
