#!/usr/bin/env python3
from pathlib import Path
import re

p = Path("index.html"); s = p.read_text(); changed = []

# ---------- 1. window.dfmBridge inside boot() ----------
if "window.dfmBridge" not in s:
    m = re.search(r'async\s+function\s+boot\s*\([^)]*\)\s*\{', s)
    if not m:
        print("ERROR: async function boot not found"); raise SystemExit(1)
    i = s.find('{', m.end() - 1); depth = 0; j = i
    while j < len(s):
        if s[j] == '{': depth += 1
        elif s[j] == '}':
            depth -= 1
            if depth == 0: break
        j += 1
    bridge = """
  // DFM bridge — expose closure variables to the feature script blocks
  try {
    window.dfmBridge = {
      t: (typeof t === 'function') ? t : function(k){ return k; },
      esc: (typeof esc === 'function') ? esc : function(x){ return String(x == null ? '' : x); },
      money: (typeof money === 'function') ? money : function(v){ return String(v == null ? 0 : v); },
      finalFare: (typeof finalFare === 'function') ? finalFare : function(r){ return (r && r.estimated_fare) || 0; },
      $: (typeof $ === 'function') ? $ : function(id){ return document.getElementById(id); },
      get me() { try { return me; } catch(e) { return null; } },
      get lang() { try { return lang; } catch(e) { return 'fr'; } },
      get sb() { try { return sb; } catch(e) { return null; } }
    };
  } catch(e) { console.warn('[DFM bridge]', e); }
"""
    s = s[:j] + bridge + s[j:]
    changed.append("dfmBridge in boot")
else:
    print("dfmBridge already present")

# ---------- helper: replace a top-level function ----------
def replace_fn(s, name, body):
    m = re.search(r'(?:async\s+)?function\s+' + re.escape(name) + r'\s*\([^)]*\)\s*\{', s)
    if not m: return s, False
    i = s.find('{', m.end() - 1); depth = 0; j = i
    while j < len(s):
        if s[j] == '{': depth += 1
        elif s[j] == '}':
            depth -= 1
            if depth == 0: break
        j += 1
    return s[:m.start()] + body + s[j+1:], True

# ---------- 2..5. rewrite the four helpers ----------
new_fns = {
"dfmStartCodeLine": """function dfmStartCodeLine(r){
  if (!r || !r.start_code) return '';
  var b = window.dfmBridge || {};
  var e = b.esc || function(x){ return String(x == null ? '' : x); };
  return '<div class="pill" style="margin-top:6px;font-family:monospace;font-size:20px;letter-spacing:4px">' + e(r.start_code) + '</div>';
}""",
"dfmReceiptHtml": """function dfmReceiptHtml(r){
  var b = window.dfmBridge || {};
  var t = b.t || function(k){ return k; };
  var e = b.esc || function(x){ return String(x == null ? '' : x); };
  var m = b.money || function(v){ return String(v == null ? 0 : v); };
  var lang = b.lang || 'fr';
  var base = Number((r && r.estimated_fare) || 0);
  var comm = (r && r.commission_rate) ? Number(r.commission_rate) : 0;
  var net = comm ? base - (base * comm / 100) : base;
  var t0 = (r && r.created_at) ? new Date(r.created_at).toLocaleString(lang==='fr'?'fr-FR':'en-GB') : '';
  return '<div style="font-family:Georgia,serif;line-height:1.6">'
    + '<div style="font-size:18px;color:#c9a961;margin-bottom:8px">' + e(t('receipt')) + '</div>'
    + '<div><b>' + e(t('serviceLabel')) + ':</b> ' + e(r && r.service_type==='vehicle'?t('serviceVehicle'):t('serviceMoto')) + '</div>'
    + '<div><b>' + e(t('dateLabel')) + ':</b> ' + e(t0) + '</div>'
    + '<div><b>' + e(t('fareLabel')) + ':</b> ' + m(base) + '</div>'
    + (comm ? '<div><b>' + e(t('commissionLabel')) + ':</b> ' + comm + '%</div>'
            + '<div><b>' + e(t('netLabel')) + ':</b> ' + m(net) + '</div>' : '')
    + '</div>';
}""",
"dfmLostItem": """async function dfmLostItem(rideId){
  var b = window.dfmBridge || {};
  var t = b.t || function(k){ return k; };
  var sb = b.sb; var me = b.me;
  var msg = prompt(t('lostItemPrompt') || 'Describe the item you left:');
  if (!msg || !msg.trim()) return;
  if (!sb) { alert('Service unavailable'); return; }
  var u = (me && me.user && me.user.id) || null;
  try {
    await sb.from('support_cases').insert({ user_id: u, ride_id: rideId, kind: 'lost_item', message: msg.trim() });
    if (window.dfmToast) window.dfmToast('OK ' + (t('lostItemSent') || 'Report sent'));
    else alert('Report sent');
  } catch(e) { alert('Error: ' + (e.message || e)); }
}""",
"dfmInjectRideButtons": """function dfmInjectRideButtons(){
  var b = window.dfmBridge || {};
  var t = b.t || function(k){ return k; };
  document.querySelectorAll('[data-ride-id]').forEach(function(el){
    if (el._dfm) return; el._dfm = true;
    var id = el.getAttribute('data-ride-id');
    var status = el.getAttribute('data-ride-status') || '';
    if (status === 'completed') {
      var b1 = document.createElement('button');
      b1.className = 'btn alt sm'; b1.style.marginRight = '6px';
      b1.textContent = 'Receipt ' + (t('receipt') || '');
      b1.onclick = async function(){
        var bb = window.dfmBridge || {}; var sb = bb.sb;
        if (!sb) { alert('Service unavailable'); return; }
        try {
          var res = await sb.from('rides').select('*').eq('id', id).maybeSingle();
          if (!res || !res.data) { alert('Ride not found'); return; }
          var html = dfmReceiptHtml(res.data);
          var ov = document.createElement('div');
          ov.style.cssText = 'position:fixed;inset:0;background:rgba(0,0,0,.7);z-index:9999;display:flex;align-items:center;justify-content:center;padding:20px';
          var card = document.createElement('div');
          card.style.cssText = 'background:#fff;color:#0a1220;border-radius:12px;padding:20px;max-width:400px;width:100%;max-height:80vh;overflow:auto';
          card.innerHTML = html + '<div style="margin-top:16px;text-align:right"><button class="btn" type="button">OK</button></div>';
          card.querySelector('button').onclick = function(){ ov.remove(); };
          ov.appendChild(card); document.body.appendChild(ov);
        } catch(e) { alert('Error: ' + (e.message || e)); }
      };
      el.appendChild(b1);
      var b2 = document.createElement('button');
      b2.className = 'btn alt sm';
      b2.textContent = 'Lost item ' + (t('lostItem') || '');
      b2.onclick = function(){ dfmLostItem(id); };
      el.appendChild(b2);
    }
  });
}""",
}

for name, body in new_fns.items():
    s, ok = replace_fn(s, name, body)
    if ok: changed.append(name + " -> bridge")
    else: print("WARN: " + name + " not found")

# ---------- 6. i18n keys (only if truly missing) ----------
def find_lang_block(s, lang):
    i0 = s.find('const I18N')
    if i0 < 0: return None
    outer = s.find('{', i0)
    m = re.search(r'\b' + lang + r'\s*:\s*\{', s[outer:])
    if not m: return None
    start = outer + m.end() - 1; depth = 0; j = start
    while j < len(s):
        if s[j] == '{': depth += 1
        elif s[j] == '}':
            depth -= 1
            if depth == 0: break
        j += 1
    return start, j + 1

def add_key(s, lang, key, value):
    res = find_lang_block(s, lang)
    if not res: return s, False
    start, end = res; blk = s[start:end]
    if re.search(r'(?<![\w$])' + re.escape(key) + r'\s*:', blk):
        return s, False
    content = blk[:-1].rstrip()
    needs_comma = bool(content) and not content.endswith(',') and not content.endswith('{')
    esc_val = value.replace("\\", "\\\\").replace("'", "\\'")
    ins = (',' if needs_comma else '') + ' ' + key + ":'" + esc_val + "'"
    return s[:end-1] + ins + s[end-1:], True

KEYS = {
    'receipt': ('Reçu', 'Receipt'),
    'serviceLabel': ('Service', 'Service'),
    'dateLabel': ('Date', 'Date'),
    'fareLabel': ('Tarif', 'Fare'),
    'commissionLabel': ('Commission', 'Commission'),
    'netLabel': ('Net', 'Net'),
    'lostItem': ('Objet perdu', 'Lost item'),
    'lostItemPrompt': ("Décrivez l'objet oublié :", 'Describe the item you left:'),
    'lostItemSent': ('Signalement envoyé', 'Report sent'),
}
added = []
for k, (fr_v, en_v) in KEYS.items():
    s, o1 = add_key(s, 'fr', k, fr_v)
    s, o2 = add_key(s, 'en', k, en_v)
    if o1 or o2: added.append(k)
if added: changed.append("i18n +%d: %s" % (len(added), ', '.join(added)))
else: print("all i18n keys already present")

# ---------- 7. saved-places IIFE (bridge-aware) ----------
if "dfmSaved" in s and "function getB()" not in s:
    pos = s.find("dfmSaved")
    iife_start = s.rfind("(function", 0, pos)
    if iife_start >= 0:
        end_m = s.find("})();", pos)
        if end_m > 0:
            iife_end = end_m + 5
            new_saved = """(function(){
  var inp = document.getElementById('cDest'); if (!inp) return;
  var box = document.createElement('div'); box.id='dfmSaved';
  box.style.cssText='display:flex;gap:6px;flex-wrap:wrap;margin-top:6px';
  inp.insertAdjacentElement('afterend', box);
  function getB(){ return window.dfmBridge || {}; }
  function render(items){
    box.innerHTML='';
    items.forEach(function(it){
      var b=document.createElement('button'); b.type='button';
      b.className='btn alt sm'; b.style.cssText='min-height:44px';
      b.textContent=(it.label||'')+' \\u00b7 '+(it.address||'');
      b.onclick=function(){ inp.value=it.address; inp.dispatchEvent(new Event('change',{bubbles:true})); };
      box.appendChild(b);
    });
  }
  async function load(){
    try{
      var b = getB(); var sb = b.sb; var me = b.me;
      if (!sb) return;
      var u = (me && me.user && me.user.id) || null; if (!u) return;
      var res = await sb.from('saved_places').select('label,address').eq('user_id',u).limit(6);
      if (res && res.data) render(res.data);
    }catch(e){}
  }
  document.addEventListener('DOMContentLoaded', load);
  if (document.readyState !== 'loading') load();
  var tries=0; var iv=setInterval(function(){
    var b = getB(); var me = b.me;
    if (me && me.user && me.user.id) { clearInterval(iv); load(); }
    if (++tries>30) clearInterval(iv);
  }, 1000);
})();"""
            s = s[:iife_start] + new_saved + s[iife_end:]
            changed.append("dfmSaved IIFE -> bridge")

# ---------- write + diagnostics ----------
p.write_text(s)
print("=== changed ===")
for c in changed: print("  -", c)
print("=== markers ===")
for tag in ('window.dfmBridge','function dfmStartCodeLine','function dfmReceiptHtml','function dfmLostItem','function dfmInjectRideButtons','box.id=\'dfmSaved\''):
    print("  %-32s %d" % (tag, s.count(tag)))
print("size:", len(s))
