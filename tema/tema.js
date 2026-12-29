(function () {
  'use strict';
  var D = window.ADB; if (!D) return;
  var root = document.documentElement, PATH = window.ADB_PATH || location.pathname;
  var HOME = (root.getAttribute('data-home') || '/').replace(/^https?:\/\/[^/]+/, '') || '/';
  if (HOME.slice(-1) !== '/') HOME += '/';
  var APP = document.getElementById('app'), APP2 = document.getElementById('app2');
  var Q = new URLSearchParams(window.ADB_QS || location.search), SSR = !!window.ADB_SSR;

  /* ---------- utilitare ---------- */
  function $(s, c) { return (c || document).querySelector(s); }
  function $$(s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function el(h) { var d = document.createElement('div'); d.innerHTML = h.trim(); return d.firstChild; }
  function norm(s) { return String(s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/ş/g, 's').replace(/ţ/g, 't'); }
  function plural(n, a, b) { return n + ' ' + (n === 1 ? a : (n % 100 >= 20 || n % 100 === 0 && n > 0 ? 'de ' : '') + b); }
  function toast(t) { var d = el('<div class="toast">' + esc(t) + '</div>'); document.body.appendChild(d); requestAnimationFrame(function () { d.classList.add('on'); }); setTimeout(function () { d.remove(); }, 1900); }
  function copy(t) { if (navigator.clipboard) navigator.clipboard.writeText(t).then(function () { toast('Copiat'); }); }
  var SHI = {
    fb: 'M13.5 21v-7.5h2.6l.4-3h-3V8.6c0-.9.3-1.5 1.5-1.5h1.6V4.4c-.3 0-1.2-.1-2.3-.1-2.3 0-3.8 1.4-3.8 3.9v2.3H7.9v3h2.6V21z',
    wa: 'M12 2.5a9.4 9.4 0 0 0-8.1 14.2L2.6 21.5l4.9-1.3A9.4 9.4 0 1 0 12 2.5m0 17.2c-1.4 0-2.8-.4-4-1.1l-.3-.2-2.9.8.8-2.8-.2-.3A7.8 7.8 0 1 1 12 19.7m4.3-5.8c-.2-.1-1.4-.7-1.6-.8s-.4-.1-.5.1l-.7.9c-.1.2-.3.2-.5.1a6.4 6.4 0 0 1-3.2-2.8c-.2-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.7-1.7c-.2-.4-.4-.4-.5-.4h-.5a.9.9 0 0 0-.7.3 2.8 2.8 0 0 0-.9 2.1c0 1.2.9 2.4 1 2.6s1.8 2.7 4.3 3.8c1.6.7 2.2.7 3 .6.5-.1 1.4-.6 1.6-1.1s.2-1 .1-1.1z',
    ms: 'M12 2.6C6.7 2.6 2.6 6.5 2.6 11.6c0 2.7 1.1 5 2.9 6.6v3.2l3-1.7c1.1.3 2.2.5 3.5.5 5.3 0 9.4-3.9 9.4-9S17.3 2.6 12 2.6m1 12.1-2.4-2.6-4.7 2.6 5.2-5.5 2.5 2.6 4.6-2.6z',
    tg: 'M20.7 4.1 2.9 11c-1.2.5-1.2 1.2-.2 1.5l4.6 1.4 1.7 5.4c.2.6.4.8.8.8s.6-.2.9-.5l2.2-2.1 4.6 3.4c.8.5 1.4.2 1.6-.8l3-14.1c.3-1.2-.5-1.8-1.4-1.4M9.8 14.4l-.4 3.6-1.3-4.3 9.6-6.1z',
    x: 'M17.8 3h3.1l-6.8 7.8L22 21h-6.2l-4.9-6.4L5.3 21H2.2l7.3-8.3L2 3h6.4l4.4 5.8zm-1.1 16.2h1.7L7.4 4.7H5.6z',
    in: 'M4.5 3a2 2 0 1 1 0 4 2 2 0 0 1 0-4M3 8.5h3V21H3zm5 0h2.9v1.7c.4-.8 1.4-1.9 3.3-1.9 3.1 0 3.8 2 3.8 4.7V21h-3v-6.2c0-1.5 0-3.3-2-3.3s-2.1 1.6-2.1 3.2V21H8z',
    pi: 'M12 2a10 10 0 0 0-3.6 19.3c-.1-.8-.2-2 0-2.9l1.2-5s-.3-.6-.3-1.5c0-1.4.8-2.5 1.8-2.5.9 0 1.3.7 1.3 1.4 0 .9-.6 2.2-.9 3.4-.2 1 .5 1.9 1.6 1.9 1.9 0 3.3-2 3.3-4.9 0-2.6-1.8-4.4-4.5-4.4a4.6 4.6 0 0 0-4.8 4.7c0 .9.4 1.9.8 2.5l.1.4-.3 1.2c0 .2-.2.3-.4.2-1.4-.6-2.2-2.6-2.2-4.2 0-3.4 2.5-6.6 7.2-6.6 3.8 0 6.7 2.7 6.7 6.3 0 3.8-2.4 6.8-5.7 6.8-1.1 0-2.2-.6-2.5-1.3l-.7 2.6c-.2 1-.9 2.2-1.4 2.9A10 10 0 1 0 12 2'
  };
  var SHO = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">';
  function share(btn) {
    var old = document.querySelector('.shm'); if (old) { old.remove(); if (old.__b === btn) return; }
    var u = location.origin + location.pathname, t = document.title.replace(/\s*[·|]\s*AplicatiiDB\s*$/, ''), e = encodeURIComponent, mob = /Android|iPhone|iPad|iPod/i.test(navigator.userAgent);
    var img = (document.querySelector('meta[property="og:image"]') || {}).content || '';
    var L = [
      ['fb', 'Facebook', '#1877f2', 'https://www.facebook.com/sharer/sharer.php?u=' + e(u)],
      ['wa', 'WhatsApp', '#25d366', 'https://wa.me/?text=' + e(t + ' ' + u)],
      mob ? ['ms', 'Messenger', '#0084ff', 'fb-messenger://share/?link=' + e(u)] : null,
      ['tg', 'Telegram', '#26a5e4', 'https://t.me/share/url?url=' + e(u) + '&text=' + e(t)],
      ['x', 'X', 'var(--tx)', 'https://twitter.com/intent/tweet?url=' + e(u) + '&text=' + e(t)],
      ['in', 'LinkedIn', '#0a66c2', 'https://www.linkedin.com/sharing/share-offsite/?url=' + e(u)],
      ['pi', 'Pinterest', '#e60023', 'https://pinterest.com/pin/create/button/?url=' + e(u) + '&media=' + e(img) + '&description=' + e(t)]
    ].filter(Boolean);
    var h = '<div class="shm" role="dialog" aria-label="Distribuie"><div class="shm-h">Distribuie</div><div class="shm-g">' + L.map(function (x) {
      return '<a class="shm-i" href="' + esc(x[3]) + '"' + (x[3].indexOf('http') === 0 ? ' target="_blank" rel="noopener"' : '') + '><span class="shm-c" style="color:' + x[2] + '"><svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor" aria-hidden="true"><path d="' + SHI[x[0]] + '"/></svg></span>' + x[1] + '</a>';
    }).join('') +
      '<a class="shm-i" href="mailto:?subject=' + e(t) + '&body=' + e(t + '\n' + u) + '"><span class="shm-c">' + SHO + '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg></span>E-mail</a>' +
      '<button type="button" class="shm-i" data-sh="copy"><span class="shm-c">' + SHO + '<rect x="9" y="9" width="12" height="12" rx="2"/><path d="M5 15V5a2 2 0 0 1 2-2h10"/></svg></span>Copiază linkul</button>' +
      (navigator.share && mob ? '<button type="button" class="shm-i" data-sh="more"><span class="shm-c">' + SHO + '<circle cx="5" cy="12" r="1.5"/><circle cx="12" cy="12" r="1.5"/><circle cx="19" cy="12" r="1.5"/></svg></span>Mai multe</button>' : '') +
      '</div></div>';
    var m = el(h); m.__b = btn; document.body.appendChild(m);
    function place() {
      var r = btn.getBoundingClientRect(), w = m.offsetWidth, hh = m.offsetHeight, vw = document.documentElement.clientWidth;
      var x = Math.max(10, Math.min(r.left + r.width / 2 - w / 2, vw - w - 10)), y = r.bottom + 8;
      if (y + hh > innerHeight - 10 && r.top - hh - 8 > 10) y = r.top - hh - 8;
      m.style.left = (x + scrollX) + 'px'; m.style.top = (y + scrollY) + 'px';
    }
    place(); requestAnimationFrame(function () { m.classList.add('on'); });
    function close() { m.remove(); document.removeEventListener('click', out, true); document.removeEventListener('keydown', key); removeEventListener('resize', close); }
    function out(ev) { if (!m.contains(ev.target) && !btn.contains(ev.target)) close(); }
    function key(ev) { if (ev.key === 'Escape') { close(); btn.focus(); } }
    setTimeout(function () { document.addEventListener('click', out, true); }, 0);
    document.addEventListener('keydown', key); addEventListener('resize', close);
    m.addEventListener('click', function (ev) {
      var b = ev.target.closest('[data-sh]'), a = ev.target.closest('a.shm-i');
      if (b && b.getAttribute('data-sh') === 'copy') { copy(u); close(); }
      else if (b) { navigator.share({ title: t, url: u }).catch(function () { }); close(); }
      else if (a && a.target === '_blank' && !mob) { ev.preventDefault(); open(a.href, 'sh', 'width=620,height=560,noopener'); close(); }
      else if (a) setTimeout(close, 50);
    });
    var f = m.querySelector('.shm-i'); if (f) f.focus({ preventScroll: true });
  }
  function setMeta(title, desc) {
    document.title = title + ' · AplicatiiDB';
    var m = $('meta[name="description"]'); if (!m) { m = document.createElement('meta'); m.name = 'description'; document.head.appendChild(m); }
    m.content = desc;
  }
  function ld(o) { var s = document.createElement('script'); s.type = 'application/ld+json'; s.textContent = JSON.stringify(o); document.head.appendChild(s); }

  /* ---------- date ---------- */
  var CAT = {}, AICAT = {}, BYID = {}, AIBY = {}, GRP = {};
  D.cats.forEach(function (c) { CAT[c[0]] = { id: c[0], n: c[1], e: c[2], c: c[3] }; });
  D.aicats.forEach(function (c) { AICAT[c[0]] = { id: c[0], n: c[1], e: c[2], c: c[3] }; });
  D.apps.forEach(function (a) { BYID[a.i] = a; (GRP[a.g] = GRP[a.g] || []).push(a); });
  D.ai.forEach(function (a, k) { a.rk = k; AIBY[a.i] = a; });
  var CICO = {"comunicare": "<path d=\"M7.9 20A9 9 0 1 0 4 16.1L2 22Z\"/>", "birou": "<path d=\"M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z\"/><path d=\"M14 2v6h6M16 13H8M16 17H8M10 9H8\"/>", "foto": "<rect x=\"3\" y=\"3\" width=\"18\" height=\"18\" rx=\"2\"/><circle cx=\"9\" cy=\"9\" r=\"2\"/><path d=\"m21 15-3.1-3.1a2 2 0 0 0-2.8 0L6 21\"/>", "video": "<path d=\"m16 13 5.2 3.5a.5.5 0 0 0 .8-.4V7.9a.5.5 0 0 0-.8-.4L16 11\"/><rect x=\"2\" y=\"6\" width=\"14\" height=\"12\" rx=\"2\"/>", "multimedia": "<path d=\"M9 18V5l12-2v13\"/><circle cx=\"6\" cy=\"18\" r=\"3\"/><circle cx=\"18\" cy=\"16\" r=\"3\"/>", "internet": "<circle cx=\"12\" cy=\"12\" r=\"10\"/><path d=\"M2 12h20M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z\"/>", "cloud": "<path d=\"M17.5 19H9a7 7 0 1 1 6.7-9h1.8a4.5 4.5 0 1 1 0 9Z\"/>", "securitate": "<path d=\"M20 13c0 5-3.5 7.5-7.7 9a1 1 0 0 1-.6 0C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.2-2.7a1.2 1.2 0 0 1 1.6 0C14.5 3.8 17 5 19 5a1 1 0 0 1 1 1z\"/><path d=\"m9 12 2 2 4-4\"/>", "utilitare": "<path d=\"M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z\"/>", "dezvoltare": "<path d=\"m16 18 6-6-6-6M8 6l-6 6 6 6\"/>", "jocuri": "<path d=\"M6 12h4M8 10v4M15 13h.01M18 11h.01\"/><rect x=\"2\" y=\"6\" width=\"20\" height=\"12\" rx=\"2\"/>", "educatie": "<path d=\"M21.42 10.92a1 1 0 0 0-.02-1.84L12.83 5.18a2 2 0 0 0-1.66 0L2.6 9.08a1 1 0 0 0 0 1.83l8.57 3.91a2 2 0 0 0 1.66 0z\"/><path d=\"M22 10v6M6 12.5V16a6 3 0 0 0 12 0v-3.5\"/>"};
  function cIco(id) { return CICO[id] ? '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + CICO[id] + '</svg>' : CAT[id].e; }
  var APPS = D.apps.slice().sort(function (a, b) { return b.pop - a.pop; });
  var PRET = { g: 'Gratuit', f: 'Are variantă gratuită', p: 'Plătit' };
  var OSN = { W: 'Windows', m: 'Mac', l: 'Linux', a: 'Android', i: 'iPhone', w: 'Web' };
  var OSK = { windows: 'W', mac: 'm', linux: 'l', android: 'a', iphone: 'i' };
  var PENTRU = { s: 'Studenți și elevi', c: 'Creatori de conținut', a: 'Afaceri mici' };
  /* aplicațiile proprii, legate de categorii */
  var OWNCAT = { imgconvert: ['foto'], screenpro: ['video'], uninstallpro: ['utilitare'], cleanmacos: ['utilitare'], seotoolaudit: ['internet', 'dezvoltare'], codenote: ['dezvoltare', 'birou'], renamerpro: ['utilitare'], folderpro: ['utilitare', 'birou'], macpulse: ['utilitare'], newfile: ['utilitare', 'birou'] };

  /* grupuri înrudite, pentru alternative */
  var GREL = { 'player-video': ['media-center'], 'media-center': ['player-video'], 'player-audio': ['muzica'], muzica: ['player-audio'], 'editor-foto': ['raw', 'desen'], raw: ['editor-foto'], desen: ['editor-foto', 'vectorial'], vectorial: ['desen', 'ui-design'], 'editor-text': ['editor-cod'], 'editor-cod': ['editor-text', 'ide'], captura: ['inregistrare'], inregistrare: ['captura'], 'chat-echipe': ['video-call'], 'video-call': ['chat-echipe'], descarcari: ['torrent', 'descarcare-video'], torrent: ['descarcari'] };
  /* sinonime pentru căutare */
  var SYN = { poze: ['foto', 'imagin', 'poza'], poza: ['foto', 'imagin'], imagini: ['foto', 'poz'], film: ['video', 'player'], filme: ['video', 'player'], muzica: ['audio', 'melodi'], cantece: ['audio', 'melodi'], parola: ['parole'], arhiva: ['arhiv', 'zip', 'rar'], dezarhivare: ['arhiv', 'zip', 'rar'], desen: ['pictur', 'ilustr'], programare: ['cod'], cod: ['programare'], screenshot: ['captur'], antivirus: ['malware'], virus: ['antivirus', 'malware'], descarc: ['descarc', 'torrent'], word: ['office', 'documente'], excel: ['office', 'tabele'], mail: ['e mail'], email: ['e mail'], chat: ['mesagerie', 'chat'], youtube: ['youtube', 'video'], jocuri: ['joc', 'gaming'], tabele: ['excel', 'office'] };
  /* adrese curate (servite de worker-ul de pe www.aplicatiidb.ro) */
  function appUrl(i) { return HOME + 'aplicatie/' + encodeURIComponent(i); }
  function aiUrl(i) { return HOME + 'ai/' + encodeURIComponent(i); }
  function altUrl(i) { return HOME + 'alternative/' + encodeURIComponent(i); }
  function listUrl(pag, cur, o) { var p = new URLSearchParams(), c = ''; for (var k in o || {}) if (o[k]) { if (k === 'cat') c = o[k]; else p.set(k, o[k]); } var s = p.toString(); return HOME + (c ? cur + '/' + encodeURIComponent(c) : pag) + (s ? '?' + s : ''); }
  function exUrl(o) { o = o || {}; if (!o.cat && (o.os === 'android' || o.os === 'iphone')) { var r = {}; for (var k in o) if (k !== 'os') r[k] = o[k]; return listUrl('aplicatii/' + o.os, '', r); } return listUrl('p/exploreaza.html', 'categorie', o); }
  function aiListUrl(o) { return listUrl('p/ai.html', 'categorie-ai', o); }
  function free(a) { return a.p !== 'p'; }

  /* ---------- pictograme ---------- */
  var SVG = {
    W: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M3 5.5 10.5 4.4v7.1H3zM11.5 4.3 21 3v8.5h-9.5zM3 12.5h7.5v7.1L3 18.5zM11.5 12.5H21V21l-9.5-1.3z"/></svg>',
    m: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M16.4 12.6c0-2.4 2-3.6 2.1-3.7a4.6 4.6 0 0 0-3.6-1.9c-1.5-.2-3 .9-3.7.9-.8 0-2-.9-3.2-.9A4.8 4.8 0 0 0 4 9.5c-1.7 3-.4 7.4 1.2 9.8.8 1.2 1.8 2.5 3 2.4 1.2 0 1.7-.8 3.1-.8s1.9.8 3.2.8 2.1-1.2 2.9-2.4a10 10 0 0 0 1.3-2.7 4.2 4.2 0 0 1-2.3-4zM14 5.4A4.3 4.3 0 0 0 15 2.3a4.4 4.4 0 0 0-2.9 1.5 4.1 4.1 0 0 0-1 3c1.1.1 2.2-.6 2.9-1.4z"/></svg>',
    l: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2c-2.2 0-3.6 1.9-3.6 4.4 0 1.3.3 2.2-.4 3.6-.9 1.6-2.7 3.4-2.7 6 0 .8.2 1.4.4 1.8-.8.4-1.7.9-1.7 1.6 0 1.1 2.4 1.6 4.3 2.1 1 .3 1.7-.2 2.1-.6.4.1.9.1 1.6.1s1.2 0 1.6-.1c.4.4 1.1.9 2.1.6 1.9-.5 4.3-1 4.3-2.1 0-.7-.9-1.2-1.7-1.6.2-.4.4-1 .4-1.8 0-2.6-1.8-4.4-2.7-6-.7-1.4-.4-2.3-.4-3.6C15.6 3.9 14.2 2 12 2zm-1.3 3.6c.4 0 .7.5.7 1.1s-.3 1-.7 1-.6-.4-.6-1 .2-1.1.6-1.1zm2.6 0c.4 0 .6.5.6 1.1s-.2 1-.6 1-.7-.4-.7-1 .3-1.1.7-1.1zM12 8.4c.8 0 1.9.6 1.9 1s-1.1 1-1.9 1-1.9-.6-1.9-1 1.1-1 1.9-1z"/></svg>',
    a: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6 9h12v8a1 1 0 0 1-1 1h-1v3a1.3 1.3 0 0 1-2.5 0v-3h-3v3A1.3 1.3 0 0 1 8 21v-3H7a1 1 0 0 1-1-1zm-2.8 0A1.3 1.3 0 0 1 5.7 9v6a1.3 1.3 0 0 1-2.5 0zm17.6 0a1.3 1.3 0 0 1 1.3 1.3v4.7a1.3 1.3 0 0 1-2.6 0v-4.7A1.3 1.3 0 0 1 20.8 9zM15.5 3.1l1.2-1.6a.3.3 0 0 0-.5-.3L15 2.8a7 7 0 0 0-6 0L7.8 1.2a.3.3 0 0 0-.5.3l1.2 1.6A5.8 5.8 0 0 0 6 8h12a5.8 5.8 0 0 0-2.5-4.9zM9.5 6.2a.7.7 0 1 1 0-1.4.7.7 0 0 1 0 1.4zm5 0a.7.7 0 1 1 0-1.4.7.7 0 0 1 0 1.4z"/></svg>',
    i: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="6" y="2" width="12" height="20" rx="3"/><path d="M11 18h2"/></svg>',
    w: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/></svg>',
    chev: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="m9 6 6 6-6 6"/></svg>',
    ext: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/></svg>',
    shr: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="m8.6 13.5 6.8 4M15.4 6.5l-6.8 4"/></svg>',
    alt: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 4 3 8l4 4M3 8h13M17 20l4-4-4-4M21 16H8"/></svg>'
  };
  var PAL = ['#0d9488', '#6366f1', '#e11d48', '#f59e0b', '#0ea5e9', '#8b5cf6', '#16a34a', '#db2777', '#ea580c', '#2563eb'];
  function tint(s) { var h = 0; for (var k = 0; k < s.length; k++) h = h * 31 + s.charCodeAt(k) | 0; return PAL[Math.abs(h) % PAL.length]; }
  function logo(a, cls) {
    var src = a.ic || (a.dm ? 'https://www.google.com/s2/favicons?domain=' + encodeURIComponent(a.dm) + '&sz=128' : '');
    return '<span class="lg ' + (cls || '') + (a.ic ? ' fh' : '') + '" style="--l:' + tint(a.n) + '" data-l="' + esc(a.n.charAt(0)) + '">' +
      (src ? '<img class="lgi" src="' + esc(src) + '" alt="" loading="lazy" decoding="async" width="64" height="64">' : esc(a.n.charAt(0))) + '</span>';
  }
  document.addEventListener('error', function (e) {
    var t = e.target; if (t.tagName !== 'IMG' || !t.classList.contains('lgi')) return;
    var p = t.parentNode; p.classList.remove('fh'); p.textContent = p.getAttribute('data-l');
  }, true);
  /* Google întoarce o pictogramă generică de 16px când site-ul nu are una: o înlocuim cu inițiala */
  document.addEventListener('load', function (e) {
    var t = e.target; if (t.tagName !== 'IMG' || !t.classList.contains('lgi')) return;
    if (t.naturalWidth && t.naturalWidth < 32 && /s2\/favicons/.test(t.src)) { var p = t.parentNode; p.textContent = p.getAttribute('data-l'); }
  }, true);
  function osIcons(o, max) { return '<span class="ico-os" title="' + o.split('').map(function (x) { return OSN[x]; }).join(', ') + '">' + o.split('').slice(0, max || 6).map(function (x) { return SVG[x]; }).join('') + '</span>'; }
  function pretTag(p) { return '<span class="tag ' + p + '">' + PRET[p] + '</span>'; }

  /* ---------- carduri ---------- */
  function appCard(a, rank) {
    return '<a class="tc" href="' + appUrl(a.i) + '">' + (rank ? '<span class="rank">#' + rank + '</span>' : '') +
      '<div class="tc-h">' + logo(a) + '<div><b>' + esc(a.n) + '</b><small>' + esc(CAT[a.c].n) + '</small></div></div>' +
      '<p>' + esc(a.d) + '</p><div class="tags">' + pretTag(a.p) + (a.oss ? '<span class="tag oss">Open-source</span>' : '') + '</div>' +
      '<div class="tc-f">' + osIcons(a.o) + '<span>Detalii →</span></div></a>';
  }
  function aiCard(a, rank) {
    return '<a class="tc" href="' + aiUrl(a.i) + '">' + (rank ? '<span class="rank">#' + rank + '</span>' : '') +
      '<div class="tc-h">' + logo(a) + '<div><b>' + esc(a.n) + '</b><small>' + esc(a.f) + '</small></div></div>' +
      '<p>' + esc(a.d) + '</p><div class="tags">' + pretTag(a.p) + (a.ro ? '<span class="tag ro">Știe română</span>' : '') + '</div>' +
      '<div class="tc-f"><span>' + AICAT[a.c].e + ' ' + esc(AICAT[a.c].n) + '</span><span>Detalii →</span></div></a>';
  }
  function grid(list, fn, rank) { return '<div class="grid">' + list.map(function (a, k) { return fn(a, rank ? k + 1 : 0); }).join('') + '</div>'; }
  function sec(title, sub, more, body, id) {
    return '<section class="wrap sec"' + (id ? ' id="' + id + '"' : '') + '><div class="sh"><div><h2>' + title + '</h2>' + (sub ? '<p>' + sub + '</p>' : '') + '</div>' + (more ? '<a href="' + more[1] + '">' + more[0] + ' →</a>' : '') + '</div>' + body + '</section>';
  }
  /* ---------- clip tutorial YouTube (fațadă: iframe-ul se încarcă doar la clic) ---------- */
  var YTC = window.ADB_YT || {};   /* din data/video.json; verificat zilnic de .github/workflows/video.yml */
  var YT = { id: YTC.id, t: 'Cum găsești aplicații gratuite pe AplicatiiDB', d: '2:30', img: 'https://cdn.jsdelivr.net/gh/seotoolpro/aplicatiidb@main/cdn/video-tutorial.webp' };
  function videoBlock() {
    if (!YTC.public || !YTC.id) return '';
    var ld = { '@context': 'https://schema.org', '@type': 'VideoObject', name: 'Aplicații gratuite pentru calculator: cum găsești programul potrivit pe AplicatiiDB',
      description: 'Tutorial în română: căutare, categorii, filtre Windows/Mac/Linux, pagina aplicației, alternative gratuite la Photoshop și Office și unelte AI.',
      thumbnailUrl: [YT.img], uploadDate: '2026-12-29', duration: 'PT2M30S', embedUrl: 'https://www.youtube.com/embed/' + YT.id, contentUrl: 'https://www.youtube.com/watch?v=' + YT.id };
    return '<section class="wrap sec"><div class="vid"><div class="vid-t"><span class="vid-k">▶ Tutorial video · ' + YT.d + '</span><h2>' + esc(YT.t) + '</h2>' +
      '<ul><li>Cauți după ce vrei să faci, nu după nume</li><li>Filtre pentru Windows, Mac, Linux și doar gratuite</li><li>Alternative gratuite la programele scumpe</li></ul>' +
      '<a class="btn s" href="https://www.youtube.com/watch?v=' + YT.id + '" target="_blank" rel="noopener">Deschide pe YouTube</a></div>' +
      '<button class="vid-p" type="button" data-yt="' + YT.id + '" aria-label="Pornește clipul: ' + esc(YT.t) + '"><img src="' + YT.img + '" alt="" width="960" height="540" loading="lazy" decoding="async"><i aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M8 5.5v13l11-6.5z" fill="currentColor"/></svg></i></button>' +
      '</div><script type="application/ld+json">' + JSON.stringify(ld).replace(/</g, '\\u003c') + '</script></section>';
  }
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('.vid-p'); if (!b) return;
    var f = document.createElement('iframe');
    f.src = 'https://www.youtube-nocookie.com/embed/' + b.getAttribute('data-yt') + '?autoplay=1&rel=0&modestbranding=1';
    f.title = YT.t; f.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture'; f.allowFullscreen = true;
    b.replaceWith(f);
  });
  function ownBlock(list, title) {
    return '<section class="wrap sec"><div class="own"><div class="sh"><div><h2>' + (title || ' Aplicațiile noastre pentru Mac') + '</h2><p>Gratuite, native, făcute în România de echipa SEO Tool Pro.</p></div><a href="https://www.seotoolpro.ro/#aplicatii" rel="noopener">Toate →</a></div><div class="own-g">' +
      list.map(function (o) { return '<a class="oc" href="' + o.u + '" rel="noopener"><b><i style="--t:' + tint(o.n) + '">' + esc(o.n.charAt(0)) + '</i>' + esc(o.n) + '</b><p>' + esc(o.d) + '</p></a>'; }).join('') + '</div></div></section>';
  }
  function crumbs(items) {
    return '<nav class="crumbs" aria-label="Navigare">' + items.map(function (x, k) { return (k ? SVG.chev : '') + (x[1] ? '<a href="' + x[1] + '">' + esc(x[0]) + '</a>' : '<span>' + esc(x[0]) + '</span>'); }).join('') + '</nav>';
  }

  /* ---------- reclame (gadgeturi HTML din Aspect → Reclame) ---------- */
  var AD = { home: 'HTML1', app: 'HTML2', lateral: 'HTML3', lista: 'HTML4', 'art-in': 'HTML5', 'art-end': 'HTML6' };
  function adHtml(where) { return '<div class="ad" data-ad="' + where + '"></div>'; }
  /* carduri de aplicații în articole: <div class="adb-apps" data-ids="gimp,krita"></div> */
  function embeds() {
    $$('.post-body .adb-apps[data-ids]').forEach(function (d) {
      var ids = d.getAttribute('data-ids').split(',').map(function (x) { return x.trim(); });
      var apps = [], ais = [];
      ids.forEach(function (i) { if (i.indexOf('ai:') === 0) { if (AIBY[i.slice(3)]) ais.push(AIBY[i.slice(3)]); } else if (BYID[i]) apps.push(BYID[i]); else if (AIBY[i]) ais.push(AIBY[i]); });
      d.innerHTML = (apps.length ? grid(apps, appCard) : '') + (ais.length ? grid(ais, aiCard) : '');
      $$('.grid', d).forEach(function (g) { var n = g.children.length; g.className = 'grid ' + (n % 3 === 0 ? 'g3' : 'g2'); });
      d.removeAttribute('data-ids');
    });
  }
  function fillAds(scope) {
    $$('.ad[data-ad]', scope).forEach(function (d) {
      var tpl = $('template.ad-src[data-w="' + AD[d.getAttribute('data-ad')] + '"]');
      d.removeAttribute('data-ad');
      if (!tpl || !tpl.content.querySelector('ins')) return;
      var frag = document.importNode(tpl.content, true);
      $$('script', frag).forEach(function (old) { var sc = document.createElement('script'); for (var k = 0; k < old.attributes.length; k++) sc.setAttribute(old.attributes[k].name, old.attributes[k].value); sc.text = old.textContent; old.parentNode.replaceChild(sc, old); });
      d.appendChild(frag);
    });
  }
  function render(html) { APP.innerHTML = html; fillAds(APP); }

  /* ---------- prima pagină ---------- */
  function home() {
    var nG = D.apps.filter(free).length;
    var cnt = {}; D.apps.forEach(function (a) { cnt[a.c] = (cnt[a.c] || 0) + 1; });
    var chips = [['🖼️ Editez poze', exUrl({ cat: 'foto' })], ['📄 Office gratuit', altUrl('office')], ['🎬 Editez video', exUrl({ cat: 'video' })], ['🔒 Parole sigure', exUrl({ cat: 'securitate' })], ['🤖 Unelte AI', aiListUrl()], ['🎮 Jocuri pe PC', exUrl({ cat: 'jocuri' })]];
    var altTop = ['photoshop', 'office', 'teamviewer', 'winrar', 'premiere', 'lightroom', '1password', 'illustrator', 'notion'].map(function (i) { return BYID[i]; }).filter(Boolean);
    render(
      '<section class="hero"><div class="wrap">' +
      '<h1>Găsește <span class="grad">aplicația potrivită</span></h1>' +
      '<p>Programe pentru calculator și telefon și unelte AI, explicate în română.</p>' +
      '<button class="hs js-search" type="button"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg><span>Ce vrei să faci? ex: program de editat poze</span><span class="btn p s" style="flex:none">Caută</span></button>' +
      '<div class="chips">' + chips.map(function (c) { return '<a class="chip" href="' + c[1] + '">' + c[0] + '</a>'; }).join('') + '</div>' +
      '<div class="stats"><span><b>' + D.apps.length + '</b> aplicații</span><span><b>' + nG + '</b> gratuite</span><span><b>' + D.ai.length + '</b> unelte AI</span><span>actualizat ' + esc(fmtDate(D.v)) + '</span></div></div></section>' +
      '<section class="wrap sec" style="margin-top:8px"><div class="cats">' + D.cats.map(function (c) { return '<a class="cat" style="--c:' + c[3] + '" href="' + exUrl({ cat: c[0] }) + '"><i>' + cIco(c[0]) + '</i><b>' + esc(c[1]) + '</b><small>' + plural(cnt[c[0]] || 0, 'aplicație', 'aplicații') + '</small></a>'; }).join('') + '</div></section>' +
      videoBlock() +
      sec('🔥 Cele mai populare aplicații', 'Programele folosite de cei mai mulți oameni', ['Vezi toate', exUrl({})], grid(APPS.slice(0, 8), appCard, true)) +
      adHtml('home') +
      sec('✨ Unelte AI populare', 'Asistenți, imagini, video și voce, cu inteligență artificială', ['Toate uneltele AI', aiListUrl()], grid(D.ai.slice(0, 8), aiCard, true)) +
      '<section class="wrap sec"><div class="sh"><div><h2>Cele mai bune unelte AI pentru…</h2><p>Liste alese pentru nevoi concrete</p></div></div><div class="band">' +
      [['s', 'linear-gradient(135deg,#0d9488,#2563eb)', 'Rezumate, explicații, prezentări'], ['c', 'linear-gradient(135deg,#8b5cf6,#ec4899)', 'Imagini, video scurt, voce'], ['a', 'linear-gradient(135deg,#f59e0b,#ef4444)', 'Reclame, e-mailuri, site-uri']].map(function (b) {
        var n = D.ai.filter(function (x) { return x.u.indexOf(b[0]) > -1; }).length;
        return '<a class="bc" style="--g:' + b[1] + '" href="' + aiListUrl({ pentru: b[0] }) + '"><small>' + plural(n, 'unealtă', 'unelte') + '</small><h3>' + PENTRU[b[0]] + '</h3><span>' + b[2] + '</span></a>';
      }).join('') + '</div></section>' +
      '<section class="wrap sec"><div class="sh"><div><h2>📱 Aplicații pe telefon</h2><p>Cele mai folosite aplicații pentru Android și iPhone</p></div></div><div class="band b2">' +
      [['android', 'a', 'linear-gradient(135deg,#16a34a,#0d9488)', 'Google Play'], ['iphone', 'i', 'linear-gradient(135deg,#334155,#6366f1)', 'App Store']].map(function (b) {
        var n = D.apps.filter(function (x) { return x.o.indexOf(b[1]) > -1; }).length;
        return '<a class="bc" style="--g:' + b[2] + '" href="' + exUrl({ os: b[0] }) + '"><small>' + plural(n, 'aplicație', 'aplicații') + '</small><h3><i class="bc-os">' + SVG[b[1]] + '</i>' + OSN[b[1]] + '</h3><span>Cele mai folosite, explicate în română</span></a>';
      }).join('') + '</div></section>' +
      sec('⇄ Alternative căutate', 'Variante gratuite pentru programele scumpe', ['Toate alternativele', HOME + 'p/alternative.html'], '<div class="alts">' + altTop.map(function (a) {
        var n = related(a, 24).filter(free).length;
        return '<a class="ac" href="' + altUrl(a.i) + '">' + logo(a, 'sm') + '<div><b>Alternative la ' + esc(a.n) + '</b><small>' + plural(n, 'variantă gratuită', 'variante gratuite') + '</small></div><span class="arr">→</span></a>';
      }).join('') + '</div>') +
      ownBlock(D.mac)
    );
  }
  var LUNI = ['ianuarie', 'februarie', 'martie', 'aprilie', 'mai', 'iunie', 'iulie', 'august', 'septembrie', 'octombrie', 'noiembrie', 'decembrie'];
  function fmtDate(s) { var p = s.split('-'); return +p[2] + ' ' + LUNI[+p[1] - 1] + ' ' + p[0]; }

  /* ---------- pagina aplicației ---------- */
  function cmds(a) {
    var r = [];
    if (a.wg) r.push(['Windows', 'winget install --id ' + a.wg + (/^[0-9A-Z]{12}$/.test(a.wg) ? ' -s msstore' : ' -e')]);
    if (a.br) r.push(['Mac', 'brew install --cask ' + a.br]);
    if (a.fh) r.push(['Linux', 'flatpak install flathub ' + a.fh]);
    return r;
  }
  function related(a, n) {
    var same = (GRP[a.g] || []).filter(function (x) { return x !== a; });
    var rg = GREL[a.g] || [];
    var more = APPS.filter(function (x) { return x !== a && same.indexOf(x) < 0 && (rg.indexOf(x.g) > -1 || (same.length < 4 && x.c === a.c)); });
    return same.sort(function (x, y) { return (free(y) - free(x)) || y.pop - x.pop; }).concat(more).slice(0, n);
  }
  function appPage() {
    var a = BYID[Q.get('id')];
    if (!a) return notFound('Aplicația nu există', 'Poate a fost redenumită. Caută-o sau răsfoiește catalogul.');
    var c = CAT[a.c], osn = a.o.split('').map(function (x) { return OSN[x]; });
    var pc = a.o.split('').filter(function (x) { return 'Wml'.indexOf(x) > -1; }).map(function (x) { return OSN[x]; });
    var rel = related(a, 8), cm = cmds(a), dom = a.s.replace(/^https?:\/\/(www\.)?/, '').replace(/\/.*$/, '');
    var own = a.o.indexOf('m') > -1 ? D.mac.filter(function (o) { return (OWNCAT[o.i] || []).indexOf(a.c) > -1; }).slice(0, 3) : [];
    setMeta(a.n + ': ce este, descărcare și alternative', a.n + (a.p === 'g' ? ' (gratuit)' : '') + ' pentru ' + osn.join(', ') + ': ' + a.d + ' Link oficial de descărcare și alternative.');
    render(
      '<div class="wrap">' + crumbs([['Acasă', HOME], [c.n, exUrl({ cat: a.c })], [a.n]]) +
      '<div class="th"><div style="min-width:0;display:flex;flex-direction:column;gap:18px">' +
      '<section class="box"><div class="tt">' + logo(a, 'xl') + '<div><h1>' + esc(a.n) + '</h1><p>' + esc(c.n) + (pc.length ? ' · ' + pc.join(', ') : '') + '</p></div></div>' +
      '<p class="lead">' + esc(a.d) + '</p><div class="tags">' + pretTag(a.p) + (a.oss ? '<span class="tag oss">Open-source</span>' : '') + osn.map(function (x) { return '<span class="tag">' + x + '</span>'; }).join('') + '</div>' +
      '<div class="acts"><a class="btn p" href="' + esc(a.s) + '" target="_blank" rel="noopener nofollow">' + SVG.ext + 'Descarcă de pe site-ul oficial</a><a class="btn" href="' + altUrl(a.i) + '">' + SVG.alt + 'Alternative</a><button class="btn js-share" type="button" aria-label="Distribuie">' + SVG.shr + '</button></div>' +
      '<p class="note">Linkul duce pe ' + esc(dom) + '. AplicatiiDB nu găzduiește fișiere: descarci mereu versiunea originală, direct de la producător.</p></section>' +
      videoBox(a) + MEDIA_PH + adHtml('app') +
      (cm.length ? '<section class="box"><h2>Instalare rapidă din linia de comandă</h2><div class="inst">' + cm.map(function (x) { return '<div class="cmd"><span>' + x[0] + '</span><code>' + esc(x[1]) + '</code><button type="button" data-copy="' + esc(x[1]) + '">Copiază</button></div>'; }).join('') + '</div><p class="note">Opțional, pentru utilizatori avansați: winget (Windows), Homebrew (Mac) și Flatpak (Linux) instalează și actualizează aplicația automat.</p></section>' : '') +
      faqBox(a, cm, dom, rel) +
      '</div><aside class="side"><section class="box"><h2>Pe scurt</h2><dl class="facts">' +
      '<div><dt>Preț</dt><dd>' + PRET[a.p] + '</dd></div><div><dt>Categorie</dt><dd><a href="' + exUrl({ cat: a.c }) + '">' + esc(c.n) + '</a></dd></div>' +
      (a.v ? '<div><dt>Versiune (Mac)</dt><dd>' + esc(a.v) + '</dd></div>' : '') +
      '<div><dt>Licență</dt><dd class="js-lic">' + (a.oss ? 'Open-source' : a.p === 'g' ? 'Gratuită' : a.p === 'f' ? 'Gratuită, cu funcții plătite' : 'Comercială') + '</dd></div>' +
      '<div><dt>Site oficial</dt><dd><a href="' + esc(a.s) + '" target="_blank" rel="noopener nofollow">' + esc(dom) + '</a></dd></div><div class="js-dev" hidden></div></dl>' +
      '<div class="osl" style="margin-top:14px">' + a.o.split('').map(function (x) { return '<span>' + SVG[x] + OSN[x] + '</span>'; }).join('') + '</div></section>' +
      adHtml('lateral') +
      (own.length ? '<section class="box"><h2>Pe Mac? Încearcă și</h2>' + own.map(function (o) { return '<a class="ac" style="margin-top:10px" href="' + o.u + '" rel="noopener"><div><b>' + esc(o.n) + '</b><small>' + esc(o.d) + '</small></div></a>'; }).join('') + '</section>' : '') +
      '</aside></div></div>' +
      sec('Alternative la ' + esc(a.n), 'Programe asemănătoare' + (rel.some(free) ? ', cele gratuite primele' : ''), ['Toate alternativele', altUrl(a.i)], grid(rel, appCard))
    );
    if (!SSR) ld({ '@context': 'https://schema.org', '@type': 'SoftwareApplication', name: a.n, description: a.d, applicationCategory: c.n, operatingSystem: osn.join(', '), url: location.href, sameAs: a.s, offers: { '@type': 'Offer', price: a.p === 'g' ? '0' : undefined, priceCurrency: 'EUR' } });
    faqLd(a, cm, dom, rel);
    loadMedia(a.i, a.n);
  }


  /* ---------- clipuri de pe canalul TutorialeVideoIT ---------- */
  var YTCH = 'https://www.youtube.com/@tutorialevideoit';
  var VIDEO = {
    cleanmymac: ['CwCOXUvNkHg'], handbrake: ['5BkYwW5WlPg'],
    chrome: ['b2Fvjx-YF4w'], audacity: ['UgR2MdmSe74'], capcut: ['eICd3lfoHSk'], 'geek-uninstaller': ['2zIoWR5HVVY'],
    appcleaner: ['yqG_RoQmCRk'], imageoptim: ['XKpznhAyVQI'], 'total-commander': ['UR-FG86YrA4'],
    malwarebytes: ['9bU5Ujczo3g'], adwcleaner: ['9bU5Ujczo3g'], 'have-i-been-pwned': ['XTcmWLLBZx4'],
    testm: ['pT2CawUFjGI', 15], internetguard: ['pT2CawUFjGI', 46], 'az-screen-recorder': ['pT2CawUFjGI', 79],
    localsend: ['pT2CawUFjGI', 108], fing: ['pT2CawUFjGI', 140]
  };
  var PLAY = '<svg viewBox="0 0 68 48" width="68" height="48" aria-hidden="true"><path d="M66.5 7.7a8.5 8.5 0 0 0-6-6C55.2.3 34 .3 34 .3s-21.2 0-26.5 1.4a8.5 8.5 0 0 0-6 6C.1 13 .1 24 .1 24s0 11 1.4 16.3a8.5 8.5 0 0 0 6 6C12.8 47.7 34 47.7 34 47.7s21.2 0 26.5-1.4a8.5 8.5 0 0 0 6-6C67.9 35 67.9 24 67.9 24s0-11-1.4-16.3z" fill="#f00"/><path d="M45 24 27 14v20z" fill="#fff"/></svg>';
  var AVCSS = '.avid h2{margin-bottom:14px}.avid-p,.avid iframe{position:relative;display:block;width:100%;aspect-ratio:16/9;border:0;border-radius:14px;overflow:hidden;padding:0;cursor:pointer;background:#000}.avid-p img{width:100%;height:100%;object-fit:cover;display:block;transition:transform .3s,filter .3s}.avid-p svg{position:absolute;left:50%;top:50%;width:68px;height:48px;transform:translate(-50%,-50%);filter:drop-shadow(0 4px 12px rgba(0,0,0,.35));transition:transform .2s}.avid-p:hover img{transform:scale(1.02);filter:brightness(.9)}.avid-p:hover svg{transform:translate(-50%,-50%) scale(1.08)}.avid-p:focus-visible{outline:3px solid var(--ac);outline-offset:3px}.avid-f{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-top:12px;font-size:.9rem;color:var(--mu)}.avid-f .btn{flex:none}@media(max-width:600px){.avid-f{flex-direction:column;align-items:flex-start}}';
  function videoBox(a) {
    var v = VIDEO[a.i];
    if (!v) return '';
    if (!document.getElementById('avid-css')) { var st = document.createElement('style'); st.id = 'avid-css'; st.textContent = AVCSS; document.head.appendChild(st); }
    return '<section class="box avid"><h2>Video: cum funcționează ' + esc(a.n) + '</h2>' +
      '<button class="avid-p" type="button" data-yt="' + v[0] + '" data-t="' + (v[1] || 0) + '" aria-label="Pornește clipul despre ' + esc(a.n) + '">' +
      '<img src="https://i.ytimg.com/vi/' + v[0] + '/hqdefault.jpg" alt="Clip video despre ' + esc(a.n) + '" loading="lazy" width="480" height="360">' + PLAY + '</button>' +
      '<div class="avid-f"><span>Clip de pe canalul <b>TutorialeVideoIT</b>' + (v[1] ? ', pornește direct de la ' + esc(a.n) : '') + '</span>' +
      '<a class="btn" href="' + YTCH + '?sub_confirmation=1" target="_blank" rel="noopener">Abonează-te</a></div></section>';
  }
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('.avid-p');
    if (!b) return;
    var f = document.createElement('iframe');
    f.src = 'https://www.youtube-nocookie.com/embed/' + b.getAttribute('data-yt') + '?autoplay=1&rel=0&start=' + b.getAttribute('data-t');
    f.title = b.getAttribute('aria-label');
    f.allow = 'accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture; fullscreen';
    f.setAttribute('allowfullscreen', '');
    b.replaceWith(f);
  });

  /* ---------- capturi + texte (ramura media de pe jsDelivr) ---------- */
  var MEDIA = ['https://cdn.jsdelivr.net/gh/seotoolpro/aplicatiidb@media/', 'https://fastly.jsdelivr.net/gh/seotoolpro/aplicatiidb@media/'];
  var MEDIA_PH = '<div class="js-media"><section class="box gal is-load" aria-hidden="true"><div class="gal-m"></div></section></div>';
  var SRCN = { flathub: 'Flathub', wikipedia: 'Wikimedia Commons', appstore: 'App Store', msstore: 'Microsoft Store', snap: 'Snapcraft', site: 'site-ul oficial', og: 'site-ul oficial' };
  var ICK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg>';
  function getJSON(path, k, cb) {
    var x = new XMLHttpRequest(), done = false, t = setTimeout(function () { if (!done) { done = true; x.abort(); next(); } }, 5000);
    function next() { if (k + 1 < MEDIA.length) getJSON(path, k + 1, cb); else cb(null); }
    x.open('GET', MEDIA[k] + path + (window.__ADBQ || ''));
    x.onload = function () { if (done) return; done = true; clearTimeout(t); var j = null; if (x.status === 200) { try { j = JSON.parse(x.responseText); } catch (e) {} } if (j) cb(j, MEDIA[k]); else next(); };
    x.onerror = function () { if (done) return; done = true; clearTimeout(t); next(); };
    x.send();
  }
  function loadMedia(fid, name) {
    var box = $('.js-media');
    if (!box) return;
    getJSON('a/' + fid + '.json', 0, function (m, base) {
      if (!box.isConnected) return;
      if (!m) { box.innerHTML = ''; return; }
      var shots = (m.s || []).map(function (x) { return { u: /^https?:/.test(x.u) ? x.u : base + x.u, w: x.w, h: x.h }; }).filter(function (x) {
        // de pe Wikimedia păstrăm doar capturi de ecran, nu fotografii (clădiri, oameni)
        // poza site-ului nu arată aplicația: o afișăm doar dacă e captură reală
        if (m.src === 'site' || m.src === 'og') return false;
        return m.src !== 'wikipedia' || /screen|shot|captur/i.test(x.u) || /\.png(\?|$)/i.test(x.u.split('?')[0]);
      }), h = '';
      if (shots.length) {
        h += '<section class="box gal"><h2>Cum arată ' + esc(name) + '</h2><button class="gal-m" type="button" data-i="0" aria-label="Mărește captura"><img src="' + esc(shots[0].u) + '" alt="Captură de ecran ' + esc(name) + '" referrerpolicy="no-referrer"' + (shots[0].w ? ' width="' + shots[0].w + '" height="' + shots[0].h + '"' : '') + '></button>' +
          (shots.length > 1 ? '<div class="gal-t">' + shots.map(function (x, k) { return '<button type="button" data-i="' + k + '"' + (k ? '' : ' class="on"') + ' aria-label="Captura ' + (k + 1) + '"><img src="' + esc(x.u) + '" alt="" loading="lazy" referrerpolicy="no-referrer"></button>'; }).join('') + '</div>' : '') +
          '<p class="note">' + (m.src === 'site' || m.src === 'og' ? 'Imagine de pe site-ul oficial ' + esc(name) + '.' : 'Capturi: ' + (m.credit ? '<a href="' + esc(m.credit) + '" target="_blank" rel="noopener nofollow">' + SRCN[m.src] + '</a>' : SRCN[m.src] || '') + '.') + '</p></section>';
      }
      var t = m.t;
      if (t) {
        h += '<section class="box prose"><h2>Despre ' + esc(name) + '</h2>' + t.despre.split(/\n\n+/).map(function (p) { return '<p>' + esc(p) + '</p>'; }).join('') +
          '<h3>Funcții principale</h3><ul class="ticks">' + t.functii.map(function (x) { return '<li>' + ICK + '<span>' + esc(x) + '</span></li>'; }).join('') + '</ul>' +
          '<h3>Pentru cine este potrivită</h3><p>' + esc(t.pentru) + '</p></section>' +
          '<section class="box"><div class="pc"><div class="pc-a"><h3>Avantaje</h3><ul>' + t.avantaje.map(function (x) { return '<li>' + esc(x) + '</li>'; }).join('') + '</ul></div>' +
          (t.dezavantaje && t.dezavantaje.length ? '<div class="pc-d"><h3>Dezavantaje</h3><ul>' + t.dezavantaje.map(function (x) { return '<li>' + esc(x) + '</li>'; }).join('') + '</ul></div>' : '') + '</div></section>';
      }
      box.innerHTML = h;
      var dv = $('.js-dev');
      if (dv && m.dev) { dv.outerHTML = (m.dev ? '<div><dt>Dezvoltator</dt><dd>' + esc(m.dev) + '</dd></div>' : '') + ''; }
      var li = $('.js-lic');
      if (li && m.lic && !/^Proprietar/.test(m.lic) && m.lic.length < 30) li.textContent += ' (' + m.lic + ')';
      if (shots.length) {
        ld({ '@context': 'https://schema.org', '@type': 'ImageGallery', name: 'Capturi ' + name, image: shots.map(function (x) { return x.u; }) });
        box.addEventListener('click', function (e) {
          var b = e.target.closest('button[data-i]');
          if (!b) return;
          var k = +b.getAttribute('data-i');
          if (b.classList.contains('gal-m')) return lightbox(shots, k, name);
          var mi = $('.gal-m img', box); mi.src = shots[k].u; mi.removeAttribute('width'); mi.removeAttribute('height');
          $('.gal-m', box).setAttribute('data-i', k);
          $$('.gal-t button', box).forEach(function (x, j) { x.classList.toggle('on', j === k); });
        });
      }
    });
  }
  function lightbox(shots, k, name) {
    var o = document.createElement('div');
    o.className = 'lb';
    o.setAttribute('role', 'dialog');
    o.setAttribute('aria-label', 'Capturi ' + name);
    o.innerHTML = '<img alt="" referrerpolicy="no-referrer"><button class="lb-x" type="button" aria-label="Închide">✕</button>' + (shots.length > 1 ? '<button class="lb-p" type="button" aria-label="Înapoi">‹</button><button class="lb-n" type="button" aria-label="Înainte">›</button><span class="lb-c"></span>' : '');
    function show() { $('img', o).src = shots[k].u; $('img', o).alt = 'Captură ' + (k + 1) + ' ' + name; var c = $('.lb-c', o); if (c) c.textContent = (k + 1) + ' / ' + shots.length; }
    function go(d) { k = (k + d + shots.length) % shots.length; show(); }
    function close() { o.remove(); document.removeEventListener('keydown', key); document.documentElement.style.overflow = ''; }
    function key(e) { if (e.key === 'Escape') close(); else if (e.key === 'ArrowRight') go(1); else if (e.key === 'ArrowLeft') go(-1); }
    o.addEventListener('click', function (e) { if (e.target.closest('.lb-p')) go(-1); else if (e.target.closest('.lb-n')) go(1); else if (e.target === o || e.target.closest('.lb-x')) close(); });
    document.addEventListener('keydown', key);
    document.documentElement.style.overflow = 'hidden';
    document.body.appendChild(o);
    show();
    $('.lb-x', o).focus();
  }
  function faqItems(a, cm, dom, rel) {
    var osn = a.o.split('').map(function (x) { return OSN[x]; }), fr = rel.filter(free).slice(0, 3).map(function (x) { return x.n; }), q = [];
    q.push(['Este ' + a.n + ' gratuit?', a.p === 'g' ? 'Da, ' + a.n + ' este gratuit' + (a.oss ? ' și open-source: codul sursă este public' : '') + '.' : a.p === 'f' ? a.n + ' are o variantă gratuită, iar unele funcții sunt disponibile doar contra cost.' : 'Nu, ' + a.n + ' este o aplicație cu plată.' + (fr.length ? ' Alternative gratuite: ' + fr.join(', ') + '.' : '')]);
    q.push(['Pe ce sisteme funcționează ' + a.n + '?', a.n + ' este disponibil pentru ' + osn.join(', ') + '.']);
    q.push(['De unde descarc ' + a.n + '?', 'Descarcă ' + a.n + ' doar de pe site-ul oficial, ' + dom + '. AplicatiiDB nu găzduiește fișiere, ci te trimite direct la producător.' + (cm.length ? ' Utilizatorii avansați îl pot instala și din linia de comandă, cu ' + cm.map(function (x) { return x[1].split(' ')[0]; }).join(', ') + '.' : '')]);
    if (rel.length) q.push(['Ce alternative are ' + a.n + '?', 'Printre alternative se numără ' + rel.slice(0, 4).map(function (x) { return x.n; }).join(', ') + '.' + (fr.length ? ' Gratuite: ' + fr.join(', ') + '.' : '')]);
    q.push(['Este sigur să instalez ' + a.n + '?', 'Da, dacă îl descarci de pe site-ul oficial al producătorului și îl ții actualizat. Evită site-urile care oferă versiuni modificate sau „crăcuite”.']);
    return q;
  }
  function faqBox(a, cm, dom, rel) {
    return '<section class="box faq"><h2>Întrebări frecvente</h2>' + faqItems(a, cm, dom, rel).map(function (x, k) { return '<details' + (k ? '' : ' open') + '><summary>' + esc(x[0]) + '</summary><p>' + esc(x[1]) + '</p></details>'; }).join('') + '</section>';
  }
  function faqLd(a, cm, dom, rel) {
    ld({ '@context': 'https://schema.org', '@type': 'FAQPage', mainEntity: faqItems(a, cm, dom, rel).map(function (x) { return { '@type': 'Question', name: x[0], acceptedAnswer: { '@type': 'Answer', text: x[1] } }; }) });
  }

  /* ---------- alternative ---------- */
  function altPage() {
    var a = BYID[Q.get('id')];
    if (!a) {
      setMeta('Alternative gratuite la programele populare', 'Alternative gratuite și open-source la Photoshop, Office, TeamViewer, WinRAR, Premiere și alte programe populare.');
      var seen = {}, list = APPS.filter(function (x) { if (seen[x.g] || (GRP[x.g] || []).length < 3) return false; seen[x.g] = 1; return true; });
      return render('<div class="wrap"><div class="ph"><h1>Alternative la programele populare</h1><p>Alege programul pe care vrei să-l înlocuiești și vezi variantele, gratuite primele.</p></div>' + adHtml('lista') +
        '<div class="alts">' + list.map(function (x) { var n = related(x, 24).length; return '<a class="ac" href="' + altUrl(x.i) + '">' + logo(x, 'sm') + '<div><b>Alternative la ' + esc(x.n) + '</b><small>' + plural(n, 'variantă', 'variante') + ' · ' + esc(CAT[x.c].n) + '</small></div><span class="arr">→</span></a>'; }).join('') + '</div></div>');
    }
    var rel = related(a, 24), nf = rel.filter(free).length;
    setMeta('Alternative la ' + a.n + (nf ? ': ' + plural(nf, 'variantă gratuită', 'variante gratuite') : ''), 'Cele mai bune alternative la ' + a.n + ', pentru Windows, Mac și Linux, cu preț, platforme și link oficial. ' + (nf ? 'Variantele gratuite apar primele.' : ''));
    render('<div class="wrap">' + crumbs([['Acasă', HOME], ['Alternative', HOME + 'p/alternative.html'], [a.n]]) +
      '<div class="ph"><h1>Alternative la ' + esc(a.n) + '</h1><p>' + esc(a.n) + ': ' + esc(a.d) + ' Dacă vrei altceva' + (a.p !== 'g' ? ' sau o variantă gratuită' : '') + ', iată ' + plural(rel.length, 'program asemănător', 'programe asemănătoare') + (nf ? ', dintre care ' + plural(nf, 'gratuit', 'gratuite') : '') + '.</p>' +
      '<div class="acts"><a class="btn s" href="' + appUrl(a.i) + '">Despre ' + esc(a.n) + '</a></div></div>' + adHtml('lista') +
      '<p class="cnt">' + plural(rel.length, 'alternativă', 'alternative') + '</p>' + grid(rel, appCard) + '</div>');
    if (!SSR) ld({ '@context': 'https://schema.org', '@type': 'ItemList', name: 'Alternative la ' + a.n, itemListElement: rel.map(function (x, k) { return { '@type': 'ListItem', position: k + 1, name: x.n, url: location.origin + appUrl(x.i) }; }) });
  }

  /* ---------- explorare ---------- */
  function chipRow(items, cur, key) {
    return '<div class="frow" role="group">' + items.map(function (x) { return '<button type="button" class="chip' + ((cur || '') === x[0] ? ' on' : '') + '" data-k="' + key + '" data-v="' + x[0] + '">' + x[1] + '</button>'; }).join('') + '</div>';
  }
  /* rând de filtre pe o singură linie (desktop), cu buton „+N” */
  function fitRows() {
    $$('.frow').forEach(function (row) {
      var mc = $('.mc', row);
      if (!mc) { mc = el('<button type="button" class="chip mc"></button>'); row.appendChild(mc); mc.onclick = function () { row.classList.toggle('open'); fit(row); }; }
      fit(row);
    });
    function fit(row) {
      var ch = $$('.chip[data-k]', row), mc = $('.mc', row);
      ch.forEach(function (c) { c.classList.remove('hid'); });
      mc.hidden = true;
      if (innerWidth <= 640 || row.scrollWidth <= row.clientWidth + 1 && !row.classList.contains('open')) { if (!row.classList.contains('open')) return; }
      if (row.classList.contains('open')) { mc.hidden = false; mc.textContent = 'Mai puține ▴'; return; }
      mc.hidden = false; mc.textContent = '+99 ▾';
      var lim = row.getBoundingClientRect().right - mc.offsetWidth - 8, hidden = 0, act = false;
      ch.forEach(function (c) { if (hidden || c.getBoundingClientRect().right > lim) { c.classList.add('hid'); hidden++; if (c.classList.contains('on')) act = true; } });
      if (act) { row.classList.add('open'); return fit(row); }
      if (!hidden) { mc.hidden = true; return; }
      mc.textContent = '+' + hidden + ' ▾';
    }
  }
  var rT; addEventListener('resize', function () { clearTimeout(rT); rT = setTimeout(fitRows, 150); });

  function segRow(label, items, cur, key) {
    return '<div class="seg"><span class="seg-l">' + label + '</span><div class="seg-b" role="group" aria-label="' + label + '">' + items.map(function (x) { return '<button type="button" class="sg' + ((cur || '') === x[0] ? ' on' : '') + '" data-k="' + key + '" data-v="' + x[0] + '" aria-pressed="' + ((cur || '') === x[0]) + '">' + x[1] + '</button>'; }).join('') + '</div></div>';
  }
  function explore() {
    var st = { cat: Q.get('cat') || '', os: Q.get('os') || '', pret: Q.get('pret') || '' }, shown = 24;
    if (st.cat && !CAT[st.cat]) st.cat = '';
    function list() {
      return APPS.filter(function (a) {
        return (!st.cat || a.c === st.cat) && (!st.os || a.o.indexOf(OSK[st.os]) > -1) && (!st.pret || (st.pret === 'gratuite' ? free(a) : st.pret === 'open-source' ? a.oss : true));
      });
    }
    function title() {
      var t = st.cat ? CAT[st.cat].n : 'Aplicații';
      if (st.pret === 'gratuite') t = (st.cat ? t + ': aplicații' : 'Aplicații') + ' gratuite';
      if (st.pret === 'open-source') t = (st.cat ? t + ': aplicații' : 'Aplicații') + ' open-source';
      if (st.os) t += ' pentru ' + OSN[OSK[st.os]];
      return t;
    }
    function draw() {
      var L = list(), t = title();
      setMeta(t, t + ': ' + plural(L.length, 'program', 'programe') + ' explicate în română, cu preț, platforme, alternative și link spre site-ul oficial.');
      $('#ex-h').textContent = t;
      $('#ex-c').textContent = plural(L.length, 'aplicație', 'aplicații');
      $('#ex-g').innerHTML = L.length ? grid(L.slice(0, shown), appCard) : '<div class="empty"><b>Nicio aplicație cu aceste filtre</b>Încearcă alt sistem sau altă categorie.</div>';
      $('#ex-m').hidden = L.length <= shown;
      $$('.fbar [data-k]').forEach(function (b) { var on = (st[b.getAttribute('data-k')] || '') === b.getAttribute('data-v'); b.classList.toggle('on', on); if (b.classList.contains('sg')) b.setAttribute('aria-pressed', on); });
      history.replaceState(null, '', exUrl(st));
      fitRows();
    }
    render('<div class="wrap"><div class="ph"><h1 id="ex-h">Aplicații</h1><p>Programe verificate pentru Windows, Mac, Linux, Android și iPhone, ordonate după popularitate. Fiecare are link spre site-ul oficial.</p></div>' +
      '<div class="fbar">' + chipRow([['', 'Toate categoriile']].concat(D.cats.map(function (c) { return [c[0], c[2] + ' ' + c[1]]; })), st.cat, 'cat') +
      '<div class="segs">' + segRow('Sistem', [['', 'Toate'], ['windows', SVG.W + 'Windows'], ['mac', SVG.m + 'Mac'], ['linux', SVG.l + 'Linux'], ['android', SVG.a + 'Android'], ['iphone', SVG.i + 'iPhone']], st.os, 'os') +
      segRow('Preț', [['', 'Toate'], ['gratuite', 'Gratuite / freemium'], ['open-source', 'Open-source']], st.pret, 'pret') + '</div></div>' +
      adHtml('lista') + '<p class="cnt" id="ex-c"></p><div id="ex-g"></div><div class="more" id="ex-m"><button class="btn" type="button">Arată mai multe</button></div></div>');
    APP.addEventListener('click', function (e) {
      var b = e.target.closest('.fbar [data-k]'); if (b) { st[b.getAttribute('data-k')] = b.getAttribute('data-v'); shown = 24; draw(); return; }
      if (e.target.closest('#ex-m button')) { shown += 24; draw(); }
    });
    draw();
  }

  /* ---------- unelte AI ---------- */
  function aiPage() {
    var id = Q.get('id');
    if (id) return aiTool(AIBY[id]);
    var st = { cat: Q.get('cat') || '', pret: Q.get('pret') || '', pentru: Q.get('pentru') || '', ro: Q.get('ro') || '' };
    if (st.cat && !AICAT[st.cat]) st.cat = '';
    function list() { return D.ai.filter(function (a) { return (!st.cat || a.c === st.cat) && (!st.pret || (st.pret === 'gratuite' ? a.p !== 'p' : true)) && (!st.pentru || a.u.indexOf(st.pentru) > -1) && (!st.ro || a.ro); }); }
    function draw() {
      var L = list(), t = (st.cat ? 'Unelte AI: ' + AICAT[st.cat].n : 'Unelte AI') + (st.pentru ? ' pentru ' + PENTRU[st.pentru].toLowerCase() : '') + (st.pret ? ' gratuite' : '') + (st.ro ? ' în română' : '');
      setMeta(t, t + ': ' + plural(L.length, 'unealtă', 'unelte') + ' de inteligență artificială explicate în română, cu preț, ce știu să facă și dacă înțeleg limba română.');
      $('#ex-h').textContent = t;
      $('#ex-c').textContent = plural(L.length, 'unealtă', 'unelte');
      $('#ex-g').innerHTML = L.length ? grid(L, aiCard) : '<div class="empty"><b>Nicio unealtă cu aceste filtre</b>Încearcă altă combinație.</div>';
      $$('.fbar [data-k]').forEach(function (b) { var on = (st[b.getAttribute('data-k')] || '') === b.getAttribute('data-v'); b.classList.toggle('on', on); if (b.classList.contains('sg')) b.setAttribute('aria-pressed', on); });
      history.replaceState(null, '', aiListUrl(st));
      fitRows();
    }
    render('<div class="wrap"><div class="ph"><h1 id="ex-h">Unelte AI</h1><p>Cele mai bune aplicații cu inteligență artificială, explicate pe scurt: ce fac, cât costă și dacă știu română.</p></div>' +
      '<div class="fbar">' + chipRow([['', 'Toate']].concat(D.aicats.map(function (c) { return [c[0], c[2] + ' ' + c[1]]; })), st.cat, 'cat') +
      '<div class="segs">' + segRow('Pentru', [['', 'Oricine'], ['s', '🎓 Studenți'], ['c', '🎥 Creatori'], ['a', '💼 Afaceri']], st.pentru, 'pentru') +
      segRow('Preț', [['', 'Toate'], ['gratuite', 'Gratuite / freemium']], st.pret, 'pret') + segRow('Limbă', [['', 'Toate'], ['1', 'Știu română']], st.ro, 'ro') + '</div></div>' +
      adHtml('lista') + '<p class="cnt" id="ex-c"></p><div id="ex-g"></div></div>');
    APP.addEventListener('click', function (e) { var b = e.target.closest('.fbar [data-k]'); if (b) { st[b.getAttribute('data-k')] = b.getAttribute('data-v'); draw(); } });
    draw();
  }
  function aiTool(a) {
    if (!a) return notFound('Unealta nu există', 'Poate a fost redenumită. Caută-o sau vezi toate uneltele AI.');
    var c = AICAT[a.c], rel = D.ai.filter(function (x) { return x.c === a.c && x !== a; }).sort(function (x, y) { return (y.p !== 'p') - (x.p !== 'p') || x.rk - y.rk; }).slice(0, 8);
    var dom = a.s.replace(/^https?:\/\/(www\.)?/, '').replace(/\/.*$/, '');
    var pentru = a.u.split('').map(function (x) { return PENTRU[x]; });
    setMeta(a.n + ': ce face, preț și alternative', a.n + ' (' + a.f + '): ' + a.d + ' ' + PRET[a.p] + (a.ro ? ', știe română.' : '.') + ' Alternative și link oficial.');
    render('<div class="wrap">' + crumbs([['Acasă', HOME], ['Unelte AI', aiListUrl()], [c.n, aiListUrl({ cat: a.c })], [a.n]]) +
      '<div class="th"><div style="min-width:0;display:flex;flex-direction:column;gap:18px"><section class="box"><div class="tt">' + logo(a, 'xl') + '<div><h1>' + esc(a.n) + '</h1><p>' + esc(a.f) + ' · ' + esc(c.n) + '</p></div></div>' +
      '<p class="lead">' + esc(a.d) + '</p><div class="tags">' + pretTag(a.p) + (a.ro ? '<span class="tag ro">Știe română</span>' : '<span class="tag">Doar în engleză</span>') + '</div>' +
      '<div class="acts"><a class="btn p" href="' + esc(a.s) + '" target="_blank" rel="noopener nofollow">' + SVG.ext + 'Deschide ' + esc(a.n) + '</a><button class="btn js-share" type="button" aria-label="Distribuie">' + SVG.shr + '</button></div>' +
      '<p class="note">Linkul duce pe ' + esc(dom) + ', site-ul oficial.</p></section>' + MEDIA_PH + adHtml('app') + '</div>' +
      '<aside class="side"><section class="box"><h2>Pe scurt</h2><dl class="facts"><div><dt>Firmă</dt><dd>' + esc(a.f) + '</dd></div><div><dt>Preț</dt><dd>' + PRET[a.p] + '</dd></div><div><dt>Limba română</dt><dd>' + (a.ro ? 'Da' : 'Nu') + '</dd></div><div><dt>Potrivit pentru</dt><dd>' + pentru.join(', ') + '</dd></div><div><dt>Site</dt><dd><a href="' + esc(a.s) + '" target="_blank" rel="noopener nofollow">' + esc(dom) + '</a></dd></div></dl></section>' + adHtml('lateral') + '</aside></div></div>' +
      sec('Alternative la ' + esc(a.n), 'Alte unelte AI din categoria ' + esc(c.n.toLowerCase()), ['Toate', aiListUrl({ cat: a.c })], grid(rel, aiCard)));
    loadMedia('ai-' + a.i, a.n);
  }

  function notFound(t, s) {
    render('<div class="wrap"><div class="ph"><h1>' + esc(t) + '</h1><p>' + esc(s) + '</p><div class="acts"><button class="btn p js-search" type="button">Caută</button><a class="btn" href="' + exUrl({}) + '">Toate aplicațiile</a></div></div></div>');
  }

  /* ---------- căutare ---------- */
  var IDX = D.apps.map(function (a) { return { t: 'a', o: a, n: norm(a.n), h: ' ' + norm(a.n + ' ' + a.d + ' ' + CAT[a.c].n + ' ' + a.g.replace(/-/g, ' ')).replace(/[^a-z0-9+.]+/g, ' ') }; })
    .concat(D.ai.map(function (a) { return { t: 'i', o: a, n: norm(a.n), h: ' ' + norm(a.n + ' ' + a.f + ' ' + a.d + ' ai ' + AICAT[a.c].n).replace(/[^a-z0-9+.]+/g, ' ') }; }));
  function find(q) {
    var w = norm(q).split(/\s+/).filter(Boolean); if (!w.length) return [];
    return IDX.map(function (x) {
      var s = 0;
      for (var k = 0; k < w.length; k++) {
        var t = w[k];
        if (x.h.indexOf(' ' + t) < 0) { if (!(SYN[t] || []).some(function (y) { return x.h.indexOf(' ' + y) > -1; })) return null; s += 1; continue; }
        var nn = ' ' + x.n.replace(/[^a-z0-9+.]+/g, ' ') + ' ';
        s += nn.indexOf(' ' + t + ' ') > -1 ? 12 : x.n.indexOf(t) === 0 ? 10 : nn.indexOf(' ' + t) > -1 ? 8 : x.n.indexOf(t) > -1 ? 6 : 1;
      }
      return { x: x, s: s + (x.t === 'a' ? x.o.pop / 10 : 0.5) };
    }).filter(Boolean).sort(function (a, b) { return b.s - a.s; }).slice(0, 12).map(function (r) { return r.x; });
  }
  function searchOverlay() {
    var so = $('#so'), inp = $('#so-q'), res = $('#so-res'), sel = 0, cur = [];
    if (!so) return;
    function open() { so.classList.add('open'); inp.value = ''; draw(); setTimeout(function () { inp.focus(); }, 30); }
    function close() { so.classList.remove('open'); inp.blur(); }
    function href(x) { return x.t === 'a' ? appUrl(x.o.i) : aiUrl(x.o.i); }
    function draw() {
      var q = inp.value.trim();
      cur = q ? find(q) : APPS.slice(0, 5).map(function (a) { return { t: 'a', o: a }; }).concat(D.ai.slice(0, 3).map(function (a) { return { t: 'i', o: a }; }));
      sel = 0;
      if (!cur.length) { res.innerHTML = '<div class="so-e">Nimic pentru „' + esc(q) + '”. Încearcă alt cuvânt, de exemplu „poze” sau „pdf”.</div>'; return; }
      var h = q ? '' : '<div class="so-g">Populare</div>';
      res.innerHTML = h + cur.map(function (x, k) {
        var o = x.o, sub = x.t === 'a' ? CAT[o.c].n + ' · ' + PRET[o.p] : 'Unealtă AI · ' + o.f;
        return '<a class="so-i' + (k === 0 ? ' on' : '') + '" href="' + href(x) + '">' + logo(o, 'sm') + '<div><b>' + esc(o.n) + '</b><small>' + esc(sub + ' · ' + o.d) + '</small></div></a>';
      }).join('');
    }
    function mark() { $$('.so-i', res).forEach(function (a, k) { a.classList.toggle('on', k === sel); if (k === sel) a.scrollIntoView({ block: 'nearest' }); }); }
    document.addEventListener('click', function (e) { if (e.target.closest('.js-search')) { e.preventDefault(); open(); } });
    so.addEventListener('click', function (e) { if (e.target === so || e.target.closest('.js-so-x')) close(); });
    inp.addEventListener('input', draw);
    inp.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowDown') { sel = Math.min(sel + 1, cur.length - 1); mark(); e.preventDefault(); }
      else if (e.key === 'ArrowUp') { sel = Math.max(sel - 1, 0); mark(); e.preventDefault(); }
      else if (e.key === 'Enter' && cur[sel]) location.href = href(cur[sel]);
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') close();
      else if (e.key === '/' && !/INPUT|TEXTAREA/.test((document.activeElement || {}).tagName || '')) { e.preventDefault(); open(); }
    });
  }

  /* ---------- general ---------- */
  function chrome() {
    var tt = $('#tt');
    if (tt) tt.onclick = function () { var n = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark'; root.setAttribute('data-theme', n); try { localStorage.setItem('adb-theme', n); } catch (e) { } };
    var dr = $('#drawer');
    $$('.js-menu').forEach(function (b) { b.onclick = function () { dr.classList.add('open'); }; });
    if (dr) dr.addEventListener('click', function (e) { if (e.target.closest('.shade,.x')) dr.classList.remove('open'); });
    var nav = /\/p\/(exploreaza|aplicatie)/.test(PATH) ? (Q.get('pret') === 'gratuite' ? 'gratuite' : 'aplicatii') : /\/p\/ai\.html/.test(PATH) ? 'ai' : /\/p\/alternative/.test(PATH) ? 'alternative' : /\/search|\/\d{4}\/\d{2}\//.test(PATH) ? 'articole' : '';
    $$('[data-nav]').forEach(function (a) { a.classList.toggle('on', a.getAttribute('data-nav') === nav); });
    document.addEventListener('click', function (e) {
      var c = e.target.closest('[data-copy]'); if (c) copy(c.getAttribute('data-copy'));
      var sb = e.target.closest('.js-share'); if (sb) share(sb);
    });
  }
  function cookieRo() {
    function fix() {
      var b = document.getElementById('cookieChoiceInfo'); if (!b || b.getAttribute('data-ro')) return !!b;
      var t = b.querySelector('.cookie-choices-text'), btn = b.querySelectorAll('.cookie-choices-button');
      if (t) t.textContent = 'Acest site folosește cookie-uri de la Google pentru a-și furniza serviciile și pentru a analiza traficul.';
      if (btn.length > 1) { btn[0].textContent = 'Politica de cookies'; btn[0].setAttribute('href', HOME + 'p/politica-de-confidentialitate.html'); btn[0].removeAttribute('target'); btn[btn.length - 1].textContent = 'Am înțeles'; } else if (btn.length) btn[0].textContent = 'Am înțeles';
      b.setAttribute('data-ro', '1'); return true;
    }
    if (fix()) return;
    var mo = new MutationObserver(function () { if (fix()) mo.disconnect(); });
    mo.observe(document.body, { childList: true }); setTimeout(function () { mo.disconnect(); }, 15000);
  }
  (function () {
    var cf = $('.contact-form-widget'), pb = $('.post-body');
    if (cf && pb && /\/p\/contact\.html$/.test(PATH)) { pb.appendChild(cf); cf.hidden = false; }
  })();
  cookieRo();
  chrome();
  searchOverlay();
  if (/\/p\/aplicatie\.html$/.test(PATH)) appPage();
  else if (/\/p\/exploreaza\.html$/.test(PATH)) explore();
  else if (/\/p\/ai\.html$/.test(PATH)) aiPage();
  else if (/\/p\/alternative\.html$/.test(PATH)) altPage();
  else if (root.classList.contains('is-home-view') && !location.search) {
    home();
    ld({ '@context': 'https://schema.org', '@type': 'WebSite', name: 'AplicatiiDB', url: location.origin + HOME, inLanguage: 'ro-RO' });
  }
  else if (root.classList.contains('is-post')) fillAds(document);
  embeds();
  if (APP2) APP2.hidden = true;
  root.classList.add('adb-ok');
})();
