#!/usr/bin/env python3
from pathlib import Path

p = Path("index.html")
s = p.read_text()
changed = []

# ---- 1. Pickup code on customer live card ----
# Hook into the place that renders live ride info; append the code line.
# Anchor: look for 'liveInfo' render block. We add a helper and a post-render injection.
snippet = r'''
// === DFM 1234: pickup code helper ===
function dfmStartCodeLine(r){
  if (!r || !r.start_code) return '';
  return '<div class="pill" style="margin-top:6px;font-family:monospace;font-size:20px;letter-spacing:4px">'
       + esc(r.start_code) + '</div>';
}
'''
if 'dfmStartCodeLine' not in s:
    # insert before the closing </script> of the main block (before quality JS if present)
    idx = s.rfind('</script>')
    if idx > 0:
        # place it just before the last </script> tag
        s = s[:idx] + snippet + s[idx:]
        changed.append("pickup-code helper")

# ---- 2. Receipt helper ----
receipt = r'''
function dfmReceiptHtml(r){
  const base = Number(r.estimated_fare || 0);
  const comm = r.commission_rate ? Number(r.commission_rate) : 0;
  const net  = comm ? base - (base * comm / 100) : base;
  const t0 = r.created_at ? new Date(r.created_at).toLocaleString(lang==='fr'?'fr-FR':'en-GB') : '';
  return '<div style="font-family:Georgia,serif;line-height:1.6">'
    + '<div style="font-size:18px;color:var(--gold,#c9a961);margin-bottom:8px">' + t('receipt') + '</div>'
    + '<div><b>' + t('serviceLabel') + ':</b> ' + esc(r.service_type==='vehicle'?t('serviceVehicle'):t('serviceMoto')) + '</div>'
    + '<div><b>' + t('dateLabel') + ':</b> ' + esc(t0) + '</div>'
    + '<div><b>' + t('fareLabel') + ':</b> ' + money(base) + '</div>'
    + (comm ? '<div><b>' + t('commissionLabel') + ':</b> ' + comm + '%</div>'
            + '<div><b>' + t('netLabel') + ':</b> ' + money(net) + '</div>' : '')
    + '</div>';
}
'''
if 'dfmReceiptHtml' not in s:
    idx = s.rfind('</script>')
    if idx > 0:
        s = s[:idx] + receipt + s[idx:]
        changed.append("receipt helper")

# ---- 3. Saved places chips ----
saved = r'''
(function(){
  var inp = document.getElementById('cDest'); if (!inp || !window.sb) return;
  var box = document.createElement('div'); box.id='dfmSaved';
  box.style.cssText='display:flex;gap:6px;flex-wrap:wrap;margin-top:6px';
  inp.insertAdjacentElement('afterend', box);
  function render(items){
    box.innerHTML='';
    items.forEach(function(it){
      var b=document.createElement('button'); b.type='button';
      b.className='btn alt sm'; b.style.cssText='min-height:44px';
      b.textContent=(it.label||'')+' · '+(it.address||'');
      b.onclick=function(){ inp.value=it.address; inp.dispatchEvent(new Event('change',{bubbles:true})); };
      box.appendChild(b);
    });
  }
  async function load(){
    try{
      var u = (me && me.user && me.user.id) || null; if (!u) return;
      var r = await sb.from('saved_places').select('label,address').eq('user_id',u).limit(6);
      if (r.data) render(r.data);
    }catch(e){}
  }
  document.addEventListener('DOMContentLoaded', load);
  if (document.readyState !== 'loading') load();
})();
'''
if 'dfmSaved' not in s:
    idx = s.rfind('</script>')
    if idx > 0:
        s = s[:idx] + saved + s[idx:]
        changed.append("saved places chips")

# ---- 4. Lost-item button on completed rides ----
lost = r'''
async function dfmLostItem(rideId){
  var msg = prompt(t('lostItemPrompt') || 'Describe the item you left:');
  if (!msg || !msg.trim()) return;
  try{
    var u = (me && me.user && me.user.id) || null;
    await sb.from('support_cases').insert({ user_id: u, ride_id: rideId, kind: 'lost_item', message: msg.trim() });
    if (window.dfmToast) dfmToast('✔ ' + (t('lostItemSent') || 'Report sent'));
    else alert('Report sent');
  }catch(e){ alert('Error: ' + (e.message || e)); }
}
'''
if 'dfmLostItem' not in s:
    idx = s.rfind('</script>')
    if idx > 0:
        s = s[:idx] + lost + s[idx:]
        changed.append("lost-item function")

# ---- 5. Inject buttons into ride cards (receipt + lost item on completed) ----
# Simple approach: on every render of the customer rides list, append buttons to completed cards.
# Anchor: look for the string 'completed' inside a ride card rendering function.
if 'dfmInjectRideButtons' not in s:
    inject = r'''
function dfmInjectRideButtons(){
  document.querySelectorAll('[data-ride-id]').forEach(function(el){
    if (el._dfm) return; el._dfm = true;
    var id = el.getAttribute('data-ride-id');
    var status = el.getAttribute('data-ride-status') || '';
    if (status === 'completed') {
      var b1 = document.createElement('button');
      b1.className = 'btn alt sm'; b1.style.marginRight = '6px';
      b1.textContent = '🧾 ' + (t('receipt') || 'Receipt');
      b1.onclick = function(){ alert(dfmReceiptHtml({})); };
      el.appendChild(b1);
      var b2 = document.createElement('button');
      b2.className = 'btn alt sm';
      b2.textContent = '🎒 ' + (t('lostItem') || 'Lost item');
      b2.onclick = function(){ dfmLostItem(id); };
      el.appendChild(b2);
    }
  });
}
'''
    idx = s.rfind('</script>')
    if idx > 0:
        s = s[:idx] + inject + s[idx:]
        changed.append("ride button injector")
    # observe DOM for new cards and inject buttons
    s = s.replace('</body>',
        "<script>new MutationObserver(dfmInjectRideButtons).observe(document.body,{childList:true,subtree:true});</script>\n</body>", 1)
    changed.append("ride button observer")

p.write_text(s)
print("changed:", ", ".join(changed) if changed else "(nothing — already applied)")
