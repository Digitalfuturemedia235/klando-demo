#!/usr/bin/env python3
from pathlib import Path
p = Path("index.html"); s = p.read_text()

if "dfm-ios-debug" in s:
    print("already applied")
else:
    debug_html = '''
<div id="dfm-debug" style="display:none;position:fixed;top:0;left:0;right:0;background:#900;color:#fff;padding:8px;font:12px/1.4 monospace;z-index:999999;max-height:40vh;overflow:auto;white-space:pre-wrap"></div>
<script id="dfm-ios-debug">
(function(){
  var d = document.getElementById('dfm-debug');
  function show(msg){ d.style.display = 'block'; d.textContent = msg + '\\n' + d.textContent.slice(0, 2000); }
  window.addEventListener('error', function(e){
    show('ERR ' + (e.filename ? e.filename.split('/').pop() : '?') + ':' + (e.lineno||'?') + ' — ' + (e.message || e.error));
  });
  window.addEventListener('unhandledrejection', function(e){
    show('PROMISE — ' + ((e.reason && e.reason.message) || e.reason));
  });
  document.addEventListener('click', function(e){
    var b = e.target && e.target.closest ? e.target.closest('button, .btn, a.call, [onclick], [data-public-mode], [data-ride-id]') : null;
    if (!b) return;
    var t = document.getElementById('dfm-click-toast');
    if (!t) { t = document.createElement('div'); t.id='dfm-click-toast';
      t.style.cssText='position:fixed;bottom:20px;right:20px;background:#0a1220;color:#c9a961;padding:8px 14px;border-radius:8px;font:bold 13px/1 monospace;z-index:999999;pointer-events:none';
      document.body.appendChild(t); }
    t.textContent = 'CLICK OK ' + (b.id || (b.className||'').split(' ')[0] || b.tagName);
    clearTimeout(t._h); t._h = setTimeout(function(){ t.textContent=''; }, 1500);
  }, true);
})();
</script>
'''
    s = s.replace("</body>", debug_html + "</body>", 1)
    p.write_text(s)
    print("ios debug added")
