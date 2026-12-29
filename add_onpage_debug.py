#!/usr/bin/env python3
from pathlib import Path
import re

p = Path("index.html"); s = p.read_text()

# Remove earlier debug scripts if any
s = re.sub(r'<div id="dfm-ios-debug"[^>]*>.*?</div>\s*', '', s, flags=re.S)
s = re.sub(r'<script id="dfm-ios-debug">.*?</script>\s*', '', s, flags=re.S)

if "dfm-onpage-debug" in s:
    print("already applied")
else:
    panel = '''
<div id="dfm-onpage-debug" style="position:fixed;top:0;left:0;right:0;background:#600;color:#fff;padding:26px 8px 6px;font:11px/1.3 Menlo,monospace;z-index:2147483647;max-height:30vh;overflow:auto;white-space:pre-wrap;box-shadow:0 2px 8px rgba(0,0,0,.6);user-select:text;-webkit-user-select:text"><span id="dfm-debug-text">DEBUG v1 — démarrage…</span><button id="dfm-debug-toggle" type="button" style="position:absolute;top:3px;right:3px;background:#fff;color:#600;border:0;border-radius:4px;padding:3px 7px;font:bold 10px monospace;cursor:pointer">▼</button><button id="dfm-debug-copy" type="button" style="position:absolute;top:3px;right:44px;background:#fff;color:#600;border:0;border-radius:4px;padding:3px 7px;font:bold 10px monospace;cursor:pointer">COPY</button></div>
<script id="dfm-onpage-debug">
(function(){
  var panel=document.getElementById('dfm-onpage-debug');
  var textEl=document.getElementById('dfm-debug-text');
  var toggleBtn=document.getElementById('dfm-debug-toggle');
  var copyBtn=document.getElementById('dfm-debug-copy');
  var lines=[];var collapsed=false;
  function log(msg){
    lines.unshift(new Date().toISOString().slice(11,19)+' '+msg);
    if(lines.length>60)lines.pop();
    textEl.textContent=lines.join('\\n');
  }
  toggleBtn.addEventListener('click',function(e){
    e.stopPropagation();collapsed=!collapsed;
    panel.style.maxHeight=collapsed?'32px':'30vh';
    toggleBtn.textContent=collapsed?'▲':'▼';
  });
  copyBtn.addEventListener('click',function(e){
    e.stopPropagation();
    var txt=textEl.textContent;
    if(navigator.clipboard){navigator.clipboard.writeText(txt).then(function(){copyBtn.textContent='OK';setTimeout(function(){copyBtn.textContent='COPY';},1200);},function(){copyBtn.textContent='✗';});}
    else{copyBtn.textContent='✗';}
  });
  window.addEventListener('error',function(e){
    log('ERR '+(e.filename||'').split('/').pop()+':'+e.lineno+' '+(e.message||''));
  });
  window.addEventListener('unhandledrejection',function(e){
    log('PROMISE '+((e.reason&&e.reason.message)||e.reason));
  });
  document.addEventListener('click',function(e){
    var el=e.target;
    if(!el)return;
    if(el.closest&&el.closest('#dfm-onpage-debug'))return;
    var btn=el.closest?el.closest('button, .btn, a.call, [onclick], [data-public-mode], [data-ride-id], [data-sos]'):null;
    if(!btn)return;
    var id=btn.id||((btn.className||'').split(' ')[0])||btn.tagName;
    var h=btn.onclick?'fn':(btn.getAttribute('onclick')?'attr':'NONE');
    log('TAP '+id+' h['+h+'] d['+(btn.disabled?'Y':'n')+']');
  },true);
  setTimeout(function(){
    log('READY t='+(typeof window.t)+' btns='+document.querySelectorAll('button').length);
  },2500);
})();
</script>
'''
    m = re.search(r'<body[^>]*>', s)
    if m:
        s = s[:m.end()] + panel + s[m.end():]
    else:
        s = s.replace("</body>", panel + "</body>", 1)
    p.write_text(s)
    print("on-page debug added")
