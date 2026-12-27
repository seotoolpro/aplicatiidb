"""Pagina „De publicat” pentru mai multe articole AplicatiiDB: file pe articole, previzualizare, butoane de copiere
(titlu, HTML, etichete, descriere, link permanent) și data recomandată pentru programare.

  python3 kit_adb.py DE-PUBLICAT-aplicatiidb-6-10.html 01-a.html:2026-12-28 02-b.html:2026-12-30 ...
"""
import base64, html, json, os, re, sys, unicodedata

out, items = sys.argv[1], sys.argv[2:]
LUNI = ['ianuarie', 'februarie', 'martie', 'aprilie', 'mai', 'iunie', 'iulie', 'august', 'septembrie', 'octombrie', 'noiembrie', 'decembrie']

def slug(s):
    s = ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')

arts = []
for it in items:
    path, _, zi = it.partition(':')
    raw = open(path, encoding='utf-8').read()
    m = re.match(r'\s*<!--(.*?)-->\s*', raw, re.S)
    meta = {}
    for line in m.group(1).strip().splitlines():
        k, _, v = line.partition(':'); meta[k.strip().upper()] = v.strip()
    body = raw[m.end():].strip()
    titlu = meta['TITLU FINAL (DUPĂ PUBLICARE)']
    perma = re.sub(r'^\d+-', '', os.path.basename(path)[:-5])  # scurt și curat, ex. jocuri-pc-slab
    y, mo, d = map(int, zi.split('-'))
    data = f'{d} {LUNI[mo - 1]} {y}, ora 14:00'
    img = re.match(r'(\S+\.jpg)', meta['IMAGINE']).group(1)
    cov = 'data:image/jpeg;base64,' + base64.b64encode(open(os.path.join(os.path.dirname(os.path.abspath(path)), 'coperti', img), 'rb').read()).decode()
    fields = [
        ['titlul', 'în câmpul de titlu al postării', titlu],
        ['HTML-ul articolului', 'treci pe Vizualizare HTML, șterge tot și lipește', body],
        ['etichetele', 'panoul din dreapta → Etichete', meta['ETICHETE']],
        ['descrierea de căutare', 'panoul din dreapta → Descriere de căutare', meta['DESCRIERE DE CĂUTARE']],
        ['linkul permanent', 'panoul din dreapta → Link permanent → Link permanent personalizat', perma],
    ]
    pv = ('<!doctype html><html lang="ro"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
          '<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,700&family=Manrope:wght@500;600;700&display=swap" rel="stylesheet">'
          '<style>body{margin:0;padding:28px;font:500 16px/1.75 Manrope,system-ui,sans-serif;color:#10121a;background:#fff}'
          'h1,h2,h3{font-family:"Bricolage Grotesque",Manrope,sans-serif;line-height:1.25}h1{font-size:30px;margin:0 0 18px}h2{font-size:23px;margin:32px 0 12px}h3{font-size:18px;margin:22px 0 8px}'
          'img{max-width:100%;height:auto;border-radius:14px}a{color:#6344f0;font-weight:600}table{width:100%;border-collapse:collapse;font-size:14.5px}th,td{border-bottom:1px solid #e6e8f0;padding:8px;text-align:left}'
          '.tbl{overflow-x:auto}.adb-apps{border:1px dashed #9ad9cf;border-radius:14px;padding:14px;margin:0 0 18px;color:#6b6f80;font-size:14px}'
          '.adb-apps:before{content:"Aici apar automat cardurile aplicațiilor: " attr(data-ids)}</style></head><body>'
          f'<h1>{html.escape(titlu)}</h1><img src="{cov}" alt="">{body}</body></html>')
    arts.append({'titlu': titlu, 'data': data, 'f': fields, 'pv': pv, 'img': img, 'cov': cov})

J = json.dumps(arts, ensure_ascii=False).replace('</', '<\\/')
page = f"""<!doctype html>
<html lang="ro"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>De publicat · AplicatiiDB · {len(arts)} articole</title>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,700;12..96,800&family=Manrope:wght@500;600;700;800&display=swap" rel="stylesheet">
<style>
:root{{--bg:#f5f6fa;--sf:#fff;--bd:#e6e8f0;--tx:#10121a;--tx3:#6b6f80;--ac:#0d9488;--ac2:#6366f1;--soft:rgba(13,148,136,.1);--n9:#0a0b12;color-scheme:light}}
@media (prefers-color-scheme:dark){{:root{{--bg:#0a0b12;--sf:#13141f;--bd:#262838;--tx:#eef0f7;--tx3:#9a9eb3;--ac:#2dd4bf;--soft:rgba(45,212,191,.14);color-scheme:dark}}}}
*{{box-sizing:border-box}}html,body{{margin:0;background:var(--bg);color:var(--tx);font:500 15px/1.55 Manrope,system-ui,sans-serif;-webkit-font-smoothing:antialiased}}
.top{{background:var(--n9);color:#fff;position:sticky;top:0;z-index:5;border-bottom:1px solid #1d1f2c}}
.w{{max-width:1360px;margin:0 auto;padding:0 18px}}
.top .w{{display:flex;align-items:center;gap:14px;height:62px}}
.logo{{display:flex;align-items:center;gap:10px;font:800 18px "Bricolage Grotesque",Manrope,sans-serif;white-space:nowrap}}
.logo i{{width:32px;height:32px;border-radius:10px;background:linear-gradient(135deg,var(--ac),var(--ac2))}}
.logo b{{background:linear-gradient(135deg,#5eead4,#a5b4fc);-webkit-background-clip:text;color:transparent}}
.tt{{color:#9a9eb3;font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.tabs{{display:flex;gap:8px;overflow-x:auto;padding:16px 18px 4px;scrollbar-width:none}}
.tab{{all:unset;cursor:pointer;flex:0 0 auto;display:flex;align-items:center;gap:10px;padding:10px 14px;border-radius:14px;background:var(--sf);border:1px solid var(--bd);font-weight:700;max-width:320px}}
.tab span{{width:26px;height:26px;border-radius:8px;display:grid;place-items:center;background:var(--soft);color:var(--ac);font-size:13px;flex:0 0 auto}}
.tab em{{font-style:normal;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}
.tab.on{{border-color:var(--ac);box-shadow:0 0 0 3px var(--soft)}}.tab.fin span{{background:var(--ac);color:#fff}}
.grid{{display:grid;grid-template-columns:minmax(0,1fr) 390px;gap:20px;padding:14px 18px 40px}}
.pv{{background:var(--sf);border:1px solid var(--bd);border-radius:18px;overflow:hidden;box-shadow:0 14px 40px -24px rgba(0,0,0,.4)}}
.pv-h{{display:flex;align-items:center;gap:8px;padding:10px 14px;border-bottom:1px solid var(--bd);font-size:12.5px;font-weight:700;color:var(--tx3)}}
.pv-h span{{width:10px;height:10px;border-radius:50%;background:var(--bd)}}
iframe{{display:block;width:100%;height:calc(100vh - 210px);border:0;background:#fff}}
.side{{position:sticky;top:82px;align-self:start;display:flex;flex-direction:column;gap:10px}}
.h{{font-size:12px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--tx3);margin:4px 2px 0}}
.when{{background:linear-gradient(135deg,var(--ac),var(--ac2));color:#fff;border-radius:16px;padding:14px 16px}}
.when b{{display:block;font:800 18px "Bricolage Grotesque",Manrope,sans-serif}}.when small{{opacity:.85;font-size:12.5px;line-height:1.45;display:block;margin-top:4px}}
.cp{{all:unset;box-sizing:border-box;display:grid;grid-template-columns:34px 1fr auto;align-items:center;gap:12px;width:100%;padding:13px 14px;border-radius:14px;background:var(--sf);border:1px solid var(--bd);cursor:pointer;transition:border-color .15s,transform .1s,background .15s}}
.cp:hover{{border-color:var(--ac)}}.cp:active{{transform:scale(.985)}}.cp:focus-visible{{outline:2px solid var(--ac);outline-offset:2px}}
.cp .n{{width:34px;height:34px;border-radius:10px;display:grid;place-items:center;background:var(--soft);color:var(--ac);font-weight:800}}
.cp b{{display:block;font-size:14.5px}}.cp small{{display:block;color:var(--tx3);font-size:12.5px;line-height:1.35;margin-top:2px}}
.cp em{{font-style:normal;font-size:12px;font-weight:800;color:var(--ac);opacity:0;transition:opacity .2s}}
.cp.ok{{border-color:var(--ac);background:var(--soft)}}.cp.ok em{{opacity:1}}.cp.done .n{{background:var(--ac);color:#fff}}
.cov{{display:grid;grid-template-columns:96px 1fr;gap:12px;align-items:center;padding:10px;border-radius:14px;background:var(--sf);border:1px solid var(--bd);color:inherit;text-decoration:none}}.cov:hover{{border-color:var(--ac)}}.cov img{{width:96px;border-radius:9px;display:block}}.cov b{{display:block;font-size:14.5px;color:var(--ac)}}.cov small{{display:block;color:var(--tx3);font-size:12.5px}}
.tip{{font-size:12.5px;color:var(--tx3);line-height:1.5;padding:2px 4px}}
.toast{{position:fixed;left:50%;bottom:24px;transform:translate(-50%,20px);opacity:0;background:var(--n9);color:#fff;padding:10px 16px;border-radius:12px;font-weight:700;transition:.25s;pointer-events:none}}
.toast.on{{opacity:1;transform:translate(-50%,0)}}
@media (max-width:980px){{.grid{{grid-template-columns:1fr}}.side{{position:static;order:-1}}iframe{{height:70vh}}}}
</style></head><body>
<header class="top"><div class="w"><div class="logo"><i></i><span>Aplicatii<b>DB</b></span></div><div class="tt">De publicat: {len(arts)} articole, programate pe zile</div></div></header>
<nav class="tabs w" id="tabs"></nav>
<div class="w grid">
  <section class="pv"><div class="pv-h"><span></span><span></span><span></span>&nbsp;Previzualizare</div><iframe id="pv" title="Previzualizare"></iframe></section>
  <aside class="side">
    <div class="when"><b id="when"></b><small>În Blogger: panoul din dreapta → <b style="display:inline;font:inherit;font-weight:800">Publicat la</b> → alege data și ora, apoi apasă Programează.</small></div>
    <div class="h">Coperta articolului</div>
    <a class="cov" id="cov" download><img id="covi" alt=""><span><b>Descarcă coperta</b><small id="covn"></small></span></a>
    <div class="h">Copiază, în ordine</div>
    <div id="cps"></div>
    <div class="tip">După ce lipești HTML-ul, revino la Vizualizare compunere, pune cursorul la începutul articolului și inserează coperta descărcată (Inserează imagine → Încarcă). Ea devine miniatura postării pe site și pe Facebook. Butoanele se bifează după copiere, iar fiecare articol terminat se marchează în bara de sus.</div>
  </aside>
</div>
<div class="toast" id="toast">Copiat ✓</div>
<script>
const A = {J};
const esc = (s) => s.replace(/[&<>"]/g, (c) => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}})[c]);
const short = (s) => s.replace(/<[^>]+>/g, ' ').replace(/\\s+/g, ' ').trim().slice(0, 80);
const done = A.map(() => new Set());
let cur = 0;
function tabs() {{
  document.getElementById('tabs').innerHTML = A.map((a, i) => `<button class="tab${{i === cur ? ' on' : ''}}${{done[i].size === a.f.length ? ' fin' : ''}}" data-t="${{i}}"><span>${{done[i].size === a.f.length ? '✓' : i + 1}}</span><em>${{esc(a.titlu)}}</em></button>`).join('');
}}
function show(i) {{
  cur = i; const a = A[i]; tabs();
  document.getElementById('pv').srcdoc = a.pv;
  document.getElementById('when').textContent = 'Programează: ' + a.data;
  const c = document.getElementById('cov'); c.href = a.cov; c.download = a.img; document.getElementById('covi').src = a.cov; document.getElementById('covn').textContent = a.img + ' · 1200×630';
  document.getElementById('cps').innerHTML = a.f.map(([k, how, v], j) =>
    `<button class="cp${{done[i].has(j) ? ' done' : ''}}" data-j="${{j}}" style="margin-bottom:10px"><span class="n">${{j + 1}}</span><div><b>Copiază ${{esc(k)}}</b><small>${{esc(how)}}</small><small style="opacity:.75">${{esc(short(v))}}${{v.length > 80 ? '…' : ''}}</small></div><em>Copiat</em></button>`).join('');
}}
async function copy(t) {{
  try {{ await navigator.clipboard.writeText(t); return true; }}
  catch (e) {{ const x = document.createElement('textarea'); x.value = t; x.style.position = 'fixed'; x.style.opacity = '0'; document.body.appendChild(x); x.select(); const ok = document.execCommand('copy'); x.remove(); return ok; }}
}}
document.getElementById('tabs').addEventListener('click', (e) => {{ const b = e.target.closest('.tab'); if (b) show(+b.dataset.t); }});
document.getElementById('cps').addEventListener('click', async (e) => {{
  const b = e.target.closest('.cp'); if (!b) return;
  const j = +b.dataset.j, ok = await copy(A[cur].f[j][2]);
  const t = document.getElementById('toast'); t.textContent = ok ? 'Copiat ✓' : 'Nu s-a putut copia'; t.classList.add('on'); setTimeout(() => t.classList.remove('on'), 1400);
  if (ok) {{ done[cur].add(j); b.classList.add('ok', 'done'); setTimeout(() => b.classList.remove('ok'), 1500); tabs(); }}
}});
show(0);
</script>
</body></html>"""
open(out, 'w', encoding='utf-8').write(page)
print(out, len(page))
