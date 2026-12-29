/**
 * AplicatiiDB · worker pentru www.aplicatiidb.ro (ruta: www.aplicatiidb.ro/*)
 *
 * Adrese curate, scrise pe server (titlu, descriere, canonică, Open Graph, JSON-LD și text citibil fără JavaScript):
 *   /aplicatie/<id>          pagina unei aplicații
 *   /ai/<id>                 pagina unei unelte AI
 *   /alternative/<id>        alternative la o aplicație
 *   /categorie/<cat>         aplicațiile dintr-o categorie (filtrele rămân în ?os=…&pret=…)
 *   /categorie-ai/<cat>      uneltele AI dintr-o categorie
 *   /aplicatii/android, /aplicatii/iphone   aplicațiile pentru telefon (filtrul de preț rămâne în ?pret=…)
 *   /sitemap-aplicatii.xml   toate adresele de mai sus
 *   /robots.txt
 * Restul site-ului trece neatins spre Blogger. Adresele vechi cu ?id= nu sunt redirecționate:
 * primesc doar canonica spre adresa curată.
 *
 * Fără secrete și fără KV: catalogul vine din GitHub (prin jsDelivr), paginile se țin în cache-ul Cloudflare.
 */

const SITE = "https://www.aplicatiidb.ro";
const VER = "3"; // schimbă-l ca să golești cache-ul paginilor
const CDN = ["https://cdn.jsdelivr.net/gh/seotoolpro/aplicatiidb", "https://fastly.jsdelivr.net/gh/seotoolpro/aplicatiidb"];
const RAW = "https://raw.githubusercontent.com/seotoolpro/aplicatiidb";
const OG_IMG = "https://cdn.jsdelivr.net/gh/seotoolpro/aplicatiidb@main/cdn/og.jpg";
const UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36";
const TTL_PAGINA = 3600;
const TTL_CATALOG = 600;

const ROBOTS = `User-agent: Mediapartners-Google
Disallow:

User-agent: *
Disallow: /search
Allow: /

Sitemap: ${SITE}/sitemap.xml
Sitemap: ${SITE}/sitemap-pages.xml
Sitemap: ${SITE}/sitemap-aplicatii.xml
`;

const PRET = { g: "Gratuit", f: "Are variantă gratuită", p: "Plătit" };
const OSN = { W: "Windows", m: "Mac", l: "Linux", a: "Android", i: "iPhone", w: "Web" };
const OSK = { windows: "W", mac: "m", linux: "l", android: "a", iphone: "i" };
const PENTRU = { s: "Studenți și elevi", c: "Creatori de conținut", a: "Afaceri mici" };
const GREL = { "player-video": ["media-center"], "media-center": ["player-video"], "player-audio": ["muzica"], muzica: ["player-audio"], "editor-foto": ["raw", "desen"], raw: ["editor-foto"], desen: ["editor-foto", "vectorial"], vectorial: ["desen", "ui-design"], "editor-text": ["editor-cod"], "editor-cod": ["editor-text", "ide"], captura: ["inregistrare"], inregistrare: ["captura"], "chat-echipe": ["video-call"], "video-call": ["chat-echipe"], descarcari: ["torrent", "descarcare-video"], torrent: ["descarcari"] };
const SRC_OK = (m) => m && m.src !== "site" && m.src !== "og";

export default {
  async fetch(req, env, ctx) {
    const url = new URL(req.url);
    try {
      return await site(req, ctx, url);
    } catch (e) {
      // orice problemă: pagina merge mai departe direct din Blogger
      return fetch(req);
    }
  },
};

/* ---------- utilitare ---------- */
const esc = (s) => String(s == null ? "" : s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
const plural = (n, a, b) => n + " " + (n === 1 ? a : (n % 100 >= 20 || (n % 100 === 0 && n > 0) ? "de " : "") + b);
const free = (a) => a.p !== "p";
const domeniu = (u) => String(u || "").replace(/^https?:\/\/(www\.)?/, "").replace(/\/.*$/, "");
const ldScript = (o) => '<script type="application/ld+json">' + JSON.stringify(o).replace(/</g, "\\u003c") + "</script>";
const crumbsLd = (items) => ({ "@context": "https://schema.org", "@type": "BreadcrumbList", itemListElement: items.map(([n, u], k) => ({ "@type": "ListItem", position: k + 1, name: n, item: u ? SITE + u : undefined })) });
const crumbsHtml = (items) => '<nav class="crumbs">' + items.map(([n, u]) => (u ? '<a href="' + esc(u) + '">' + esc(n) + "</a>" : "<span>" + esc(n) + "</span>")).join(" › ") + "</nav>";

/* ---------- catalogul (build/date.js din GitHub) ---------- */
let MEM = null;
async function catalog(ctx) {
  if (MEM && MEM.exp > Date.now()) return MEM.d;
  const cheie = new Request(SITE + "/__catalog?v=" + VER);
  let txt = null;
  const hit = await caches.default.match(cheie);
  if (hit) txt = await hit.text();
  if (!txt) {
    for (const u of [CDN[0] + "@main/build/date.js", CDN[1] + "@main/build/date.js", RAW + "/main/build/date.js"]) {
      try {
        const r = await fetch(u, { cf: { cacheTtl: 300 } });
        if (r.ok) { const t = await r.text(); if (t.indexOf('"apps"') > -1) { txt = t; break; } }
      } catch (_) {}
    }
    if (!txt) throw new Error("catalog indisponibil");
    ctx.waitUntil(caches.default.put(cheie, new Response(txt, { headers: { "Cache-Control": "public, max-age=" + TTL_CATALOG } })));
  }
  const D = JSON.parse(txt.slice(txt.indexOf("{"), txt.lastIndexOf("}") + 1));
  const d = { D, CAT: {}, AICAT: {}, BY: {}, AIBY: {}, GRP: {} };
  D.cats.forEach((c) => (d.CAT[c[0]] = { id: c[0], n: c[1] }));
  D.aicats.forEach((c) => (d.AICAT[c[0]] = { id: c[0], n: c[1] }));
  D.ai.forEach((a, k) => { a.rk = k; d.AIBY[a.i] = a; });
  d.APPS = D.apps.slice().sort((a, b) => b.pop - a.pop);
  d.APPS.forEach((a) => { d.BY[a.i] = a; (d.GRP[a.g] = d.GRP[a.g] || []).push(a); });
  MEM = { d, exp: Date.now() + TTL_CATALOG * 1000 };
  return d;
}

// aceleași reguli ca în tema.js
function related(d, a, n) {
  const same = (d.GRP[a.g] || []).filter((x) => x !== a);
  const rg = GREL[a.g] || [];
  const more = d.APPS.filter((x) => x !== a && same.indexOf(x) < 0 && (rg.indexOf(x.g) > -1 || (same.length < 4 && x.c === a.c)));
  return same.sort((x, y) => (free(y) - free(x)) || y.pop - x.pop).concat(more).slice(0, n);
}

async function media(fid) {
  for (const b of CDN) {
    try {
      const r = await fetch(b + "@media/a/" + fid + ".json", { cf: { cacheTtl: 3600 } });
      if (r.ok) return { m: await r.json(), base: b + "@media/" };
      if (r.status === 404) return null;
    } catch (_) {}
  }
  return null;
}
function primaCaptura(md) {
  if (!md || !SRC_OK(md.m) || !(md.m.s || []).length) return null;
  const s = md.m.s.find((x) => md.m.src !== "wikipedia" || /screen|shot|captur/i.test(x.u) || /\.png(\?|$)/i.test(x.u.split("?")[0]));
  return s ? (/^https?:/.test(s.u) ? s.u : md.base + s.u) : null;
}
function textHtml(t, nume) {
  if (!t) return "";
  return "<h2>Despre " + esc(nume) + "</h2>" + String(t.despre || "").split(/\n\n+/).map((p) => "<p>" + esc(p) + "</p>").join("") +
    ((t.functii || []).length ? "<h3>Funcții principale</h3><ul>" + t.functii.map((x) => "<li>" + esc(x) + "</li>").join("") + "</ul>" : "") +
    (t.pentru ? "<h3>Pentru cine este potrivită</h3><p>" + esc(t.pentru) + "</p>" : "") +
    ((t.avantaje || []).length ? "<h3>Avantaje</h3><ul>" + t.avantaje.map((x) => "<li>" + esc(x) + "</li>").join("") + "</ul>" : "") +
    ((t.dezavantaje || []).length ? "<h3>Dezavantaje</h3><ul>" + t.dezavantaje.map((x) => "<li>" + esc(x) + "</li>").join("") + "</ul>" : "");
}
const listaLinkuri = (titlu, items, url) => (items.length ? "<h2>" + esc(titlu) + "</h2><ul>" + items.map((x) => '<li><a href="' + url(x) + '">' + esc(x.n) + "</a> · " + esc(x.d) + "</li>").join("") + "</ul>" : "");

/* ---------- adresele de pe aplicatiidb.ro ---------- */
async function site(req, ctx, url) {
  const p = url.pathname;
  if (req.method !== "GET" && req.method !== "HEAD") return fetch(req);
  if (p === "/robots.txt") return new Response(ROBOTS, { headers: { "Content-Type": "text/plain; charset=utf-8", "Cache-Control": "public, max-age=3600" } });
  if (p === "/sitemap-aplicatii.xml") return sitemap(ctx);

  const m = /^\/(aplicatie|ai|alternative|categorie|categorie-ai)\/([a-z0-9-]+)\/?$/.exec(p) || /^\/(aplicatii)\/(android|iphone)\/?$/.exec(p);
  // restul paginilor vin din Blogger; linkurile vechi din articole devin adrese curate,
  // iar adresele vechi cu ?id= primesc canonica spre adresa curată
  if (!m) return curataPagina(await fetch(req), canonicaVeche(p, url.searchParams), p === "/p/aplicatie.html" && !url.searchParams.get("id"));
  const [, tip, id] = m;
  if (url.hostname !== "www.aplicatiidb.ro" || p.endsWith("/")) return Response.redirect(SITE + "/" + tip + "/" + id + url.search, 301);

  const qs = new URLSearchParams(url.search);
  const cheie = new Request(SITE + p + "?" + [...qs].sort().map(([k, v]) => k + "=" + v).join("&") + "&__v=" + VER);
  const hit = await caches.default.match(cheie);
  if (hit) return hit;

  const d = await catalog(ctx);
  const pag = await (tip === "aplicatie" ? paginaApp(d, id) : tip === "ai" ? paginaAi(d, id) : tip === "alternative" ? paginaAlt(d, id) : tip === "categorie" ? paginaCat(d, id, qs) : tip === "aplicatii" ? paginaOs(d, id, qs) : paginaAiCat(d, id, qs));

  const baza = await fetch(SITE + pag.baza, { headers: { "User-Agent": UA, Accept: "text/html" } });
  if (!baza.ok) return baza;
  const vars = "<script>window.ADB_PATH=" + JSON.stringify(pag.baza) + ";window.ADB_QS=" + JSON.stringify(pag.qs) + ";window.ADB_SSR=1;</script>";

  if (!pag.ok) {
    const res = new HTMLRewriter()
      .on("html", { element(e) { e.setAttribute("class", ((e.getAttribute("class") || "") + " app-page").trim()); } })
      .on("title", { element(e) { e.setInnerContent(pag.titlu + " · AplicatiiDB"); } })
      .on("head", { element(e) { e.append('<meta name="robots" content="noindex,follow">' + vars, { html: true }); } })
      .transform(baza);
    return new Response(res.body, { status: 404, headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store" } });
  }

  const canon = SITE + pag.canon;
  const setA = (a, v) => ({ element(e) { e.setAttribute(a, v); } });
  const res = new HTMLRewriter()
    .on("html", { element(e) { e.setAttribute("class", ((e.getAttribute("class") || "") + " app-page").trim()); } })
    .on("title", { element(e) { e.setInnerContent(pag.titlu + " · AplicatiiDB"); } })
    .on('meta[name="description"]', setA("content", pag.desc))
    .on('link[rel="canonical"]', setA("href", canon))
    .on('meta[property="og:url"]', setA("content", canon))
    .on('meta[property="og:title"]', setA("content", pag.titlu))
    .on('meta[property="og:description"]', setA("content", pag.desc))
    .on('meta[property="og:image"]', setA("content", pag.img || OG_IMG))
    .on('meta[property="og:image:width"]', { element(e) { if (pag.img) e.remove(); } })
    .on('meta[property="og:image:height"]', { element(e) { if (pag.img) e.remove(); } })
    .on("head", { element(e) { e.append(vars + pag.ld.map(ldScript).join(""), { html: true }); } })
    .on("#app", { element(e) { e.setInnerContent('<div class="wrap ssr">' + pag.html + "</div>", { html: true }); } })
    .transform(baza);
  const html = await new Response(res.body).text();
  ctx.waitUntil(caches.default.put(cheie, new Response(html, { headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "public, max-age=" + TTL_PAGINA } })));
  return new Response(html, { status: 200, headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "public, max-age=600", "X-AplicatiiDB": "ssr" } });
}

function canonicaVeche(p, q) {
  const id = q.get("id"), cat = q.get("cat"), curat = /^[a-z0-9-]+$/;
  if (p === "/p/aplicatie.html" && id && curat.test(id)) return "/aplicatie/" + id;
  if (p === "/p/alternative.html" && id && curat.test(id)) return "/alternative/" + id;
  if (p === "/p/ai.html" && id && curat.test(id)) return "/ai/" + id;
  if (p === "/p/exploreaza.html" && cat && curat.test(cat)) return "/categorie/" + cat;
  if (p === "/p/exploreaza.html" && !cat && /^(android|iphone)$/.test(q.get("os") || "")) return "/aplicatii/" + q.get("os");
  if (p === "/p/ai.html" && cat && curat.test(cat)) return "/categorie-ai/" + cat;
  return null;
}
function linkCurat(href) {
  const m = /^(?:https?:\/\/(?:www\.aplicatiidb\.ro|aplicatiidb\.blogspot\.com))?(\/p\/(?:aplicatie|alternative|ai|exploreaza)\.html)\?([^#]*)(#.*)?$/.exec(href || "");
  if (!m) return null;
  const q = new URLSearchParams(m[2]), nou = canonicaVeche(m[1], q);
  if (!nou) return null;
  q.delete("id"); q.delete("cat"); if (nou.indexOf("/aplicatii/") === 0) q.delete("os");
  return nou + (q.toString() ? "?" + q : "") + (m[3] || "");
}
function curataPagina(r, canon, sablon) {
  if (!(r.headers.get("Content-Type") || "").includes("text/html")) return r;
  // /p/aplicatie.html fără ?id= e doar șablonul paginilor de aplicații: nu-l arătăm în Google
  if (sablon) r = new HTMLRewriter().on("head", { element(e) { e.append('<meta name="robots" content="noindex,follow">', { html: true }); } }).transform(r);
  let rw = new HTMLRewriter().on("a[href]", { element(e) {
    // HTMLRewriter dă atributul așa cum e scris în HTML (cu &amp;)
    const n = linkCurat(String(e.getAttribute("href")).replace(/&amp;/g, "&"));
    if (n) e.setAttribute("href", n.replace(/&/g, "&amp;"));
  } });
  if (canon) rw = rw
    .on('link[rel="canonical"]', { element(e) { e.setAttribute("href", SITE + canon); } })
    .on('meta[property="og:url"]', { element(e) { e.setAttribute("content", SITE + canon); } });
  return rw.transform(r);
}

/* ---------- paginile ---------- */
async function paginaApp(d, id) {
  const a = d.BY[id];
  if (!a) return { ok: false, baza: "/p/aplicatie.html", qs: "?id=" + id, titlu: "Aplicația nu există" };
  const c = d.CAT[a.c], osn = a.o.split("").map((x) => OSN[x]), dom = domeniu(a.s);
  const rel = related(d, a, 8), md = await media(a.i), t = md && md.m.t;
  const titlu = a.n + ": ce este, descărcare și alternative";
  const desc = a.n + (a.p === "g" ? " (gratuit)" : "") + " pentru " + osn.join(", ") + ": " + a.d + " Link oficial de descărcare și alternative.";
  const html = crumbsHtml([["Acasă", "/"], [c.n, "/categorie/" + c.id], [a.n]]) +
    "<h1>" + esc(a.n) + "</h1><p>" + esc(a.d) + "</p><ul>" +
    "<li><b>Categorie:</b> " + esc(c.n) + "</li><li><b>Sisteme:</b> " + esc(osn.join(", ")) + "</li><li><b>Preț:</b> " + PRET[a.p] + (a.oss ? " · open-source" : "") + "</li>" +
    (md && md.m.dev ? "<li><b>Dezvoltator:</b> " + esc(md.m.dev) + "</li>" : "") + (a.v ? "<li><b>Versiune:</b> " + esc(a.v) + "</li>" : "") +
    '<li><b>Site oficial:</b> <a href="' + esc(a.s) + '" rel="noopener nofollow">' + esc(dom) + "</a></li></ul>" +
    textHtml(t, a.n) + listaLinkuri("Alternative la " + a.n, rel, (x) => "/aplicatie/" + x.i) +
    '<p><a href="/alternative/' + esc(a.i) + '">Toate alternativele la ' + esc(a.n) + "</a></p>";
  const soft = { "@context": "https://schema.org", "@type": "SoftwareApplication", name: a.n, description: a.d, applicationCategory: c.n, operatingSystem: osn.join(", "), url: SITE + "/aplicatie/" + a.i, sameAs: a.s };
  if (a.v) soft.softwareVersion = a.v;
  if (a.p === "g") soft.offers = { "@type": "Offer", price: "0", priceCurrency: "EUR" };
  const img = primaCaptura(md);
  if (img) soft.screenshot = img;
  return { ok: true, baza: "/p/aplicatie.html", qs: "?id=" + a.i, canon: "/aplicatie/" + a.i, titlu, desc, img, html,
    ld: [soft, crumbsLd([["Acasă", "/"], [c.n, "/categorie/" + c.id], [a.n, "/aplicatie/" + a.i]])] };
}

async function paginaAi(d, id) {
  const a = d.AIBY[id];
  if (!a) return { ok: false, baza: "/p/ai.html", qs: "?id=" + id, titlu: "Unealta nu există" };
  const c = d.AICAT[a.c], dom = domeniu(a.s), md = await media("ai-" + a.i), t = md && md.m.t;
  const rel = d.D.ai.filter((x) => x.c === a.c && x !== a).sort((x, y) => (y.p !== "p") - (x.p !== "p") || x.rk - y.rk).slice(0, 8);
  const titlu = a.n + ": ce face, preț și alternative";
  const desc = a.n + " (" + a.f + "): " + a.d + " " + PRET[a.p] + (a.ro ? ", știe română." : ".") + " Alternative și link oficial.";
  const pentru = a.u.split("").map((x) => PENTRU[x]).filter(Boolean);
  const html = crumbsHtml([["Acasă", "/"], ["Unelte AI", "/p/ai.html"], [c.n, "/categorie-ai/" + c.id], [a.n]]) +
    "<h1>" + esc(a.n) + "</h1><p>" + esc(a.d) + "</p><ul>" +
    "<li><b>Firmă:</b> " + esc(a.f) + "</li><li><b>Preț:</b> " + PRET[a.p] + "</li><li><b>Limba română:</b> " + (a.ro ? "Da" : "Nu") + "</li>" +
    (pentru.length ? "<li><b>Potrivit pentru:</b> " + esc(pentru.join(", ")) + "</li>" : "") +
    '<li><b>Site oficial:</b> <a href="' + esc(a.s) + '" rel="noopener nofollow">' + esc(dom) + "</a></li></ul>" +
    textHtml(t, a.n) + listaLinkuri("Alternative la " + a.n, rel, (x) => "/ai/" + x.i);
  const soft = { "@context": "https://schema.org", "@type": "SoftwareApplication", name: a.n, description: a.d, applicationCategory: "Inteligență artificială: " + c.n, operatingSystem: "Web", url: SITE + "/ai/" + a.i, sameAs: a.s, author: { "@type": "Organization", name: a.f } };
  if (a.p === "g") soft.offers = { "@type": "Offer", price: "0", priceCurrency: "EUR" };
  const img = primaCaptura(md);
  if (img) soft.screenshot = img;
  return { ok: true, baza: "/p/ai.html", qs: "?id=" + a.i, canon: "/ai/" + a.i, titlu, desc, img, html,
    ld: [soft, crumbsLd([["Acasă", "/"], ["Unelte AI", "/p/ai.html"], [c.n, "/categorie-ai/" + c.id], [a.n, "/ai/" + a.i]])] };
}

async function paginaAlt(d, id) {
  const a = d.BY[id];
  if (!a) return { ok: false, baza: "/p/alternative.html", qs: "?id=" + id, titlu: "Aplicația nu există" };
  const rel = related(d, a, 24), nf = rel.filter(free).length;
  const titlu = "Alternative la " + a.n + (nf ? ": " + plural(nf, "variantă gratuită", "variante gratuite") : "");
  const desc = "Cele mai bune alternative la " + a.n + ", pentru Windows, Mac și Linux, cu preț, platforme și link oficial. " + (nf ? "Variantele gratuite apar primele." : "");
  const html = crumbsHtml([["Acasă", "/"], ["Alternative", "/p/alternative.html"], [a.n]]) +
    "<h1>Alternative la " + esc(a.n) + "</h1><p>" + esc(a.n) + ": " + esc(a.d) + " Iată " + plural(rel.length, "program asemănător", "programe asemănătoare") + (nf ? ", dintre care " + plural(nf, "gratuit", "gratuite") : "") + ".</p>" +
    '<p><a href="/aplicatie/' + esc(a.i) + '">Despre ' + esc(a.n) + "</a></p>" +
    "<ol>" + rel.map((x) => '<li><a href="/aplicatie/' + esc(x.i) + '">' + esc(x.n) + "</a> · " + PRET[x.p] + " · " + esc(x.d) + "</li>").join("") + "</ol>";
  return { ok: true, baza: "/p/alternative.html", qs: "?id=" + a.i, canon: "/alternative/" + a.i, titlu, desc: desc.trim(), html,
    ld: [crumbsLd([["Acasă", "/"], ["Alternative", "/p/alternative.html"], [a.n, "/alternative/" + a.i]]),
      { "@context": "https://schema.org", "@type": "ItemList", name: "Alternative la " + a.n, itemListElement: rel.map((x, k) => ({ "@type": "ListItem", position: k + 1, name: x.n, url: SITE + "/aplicatie/" + x.i })) }] };
}

function paginaCat(d, id, q) {
  const c = d.CAT[id];
  const rest = new URLSearchParams(q); rest.delete("cat");
  if (!c) return { ok: false, baza: "/p/exploreaza.html", qs: "", titlu: "Categoria nu există" };
  const os = OSK[q.get("os")] ? q.get("os") : "", pret = /^(gratuite|open-source)$/.test(q.get("pret") || "") ? q.get("pret") : "";
  const L = d.APPS.filter((a) => a.c === id && (!os || a.o.indexOf(OSK[os]) > -1) && (!pret || (pret === "gratuite" ? free(a) : a.oss)));
  let t = c.n;
  if (pret === "gratuite") t += ": aplicații gratuite";
  if (pret === "open-source") t += ": aplicații open-source";
  if (os) t += " pentru " + OSN[OSK[os]];
  const desc = t + ": " + plural(L.length, "program", "programe") + " explicate în română, cu preț, platforme, alternative și link spre site-ul oficial.";
  const qsT = "?cat=" + id + (rest.toString() ? "&" + rest : "");
  const html = crumbsHtml([["Acasă", "/"], ["Aplicații", "/p/exploreaza.html"], [c.n]]) +
    "<h1>" + esc(t) + "</h1><p>" + esc(desc) + "</p><ol>" + L.map((a) => '<li><a href="/aplicatie/' + esc(a.i) + '">' + esc(a.n) + "</a> · " + PRET[a.p] + " · " + esc(a.d) + "</li>").join("") + "</ol>";
  return { ok: true, baza: "/p/exploreaza.html", qs: qsT, canon: "/categorie/" + id, titlu: t, desc, html,
    ld: [crumbsLd([["Acasă", "/"], ["Aplicații", "/p/exploreaza.html"], [c.n, "/categorie/" + id]]),
      { "@context": "https://schema.org", "@type": "ItemList", name: t, numberOfItems: L.length, itemListElement: L.slice(0, 50).map((x, k) => ({ "@type": "ListItem", position: k + 1, name: x.n, url: SITE + "/aplicatie/" + x.i })) }] };
}

function paginaOs(d, id, q) {
  const k = OSK[id], pret = /^(gratuite|open-source)$/.test(q.get("pret") || "") ? q.get("pret") : "";
  const L = d.APPS.filter((a) => a.o.indexOf(k) > -1 && (!pret || (pret === "gratuite" ? free(a) : a.oss)));
  const t = "Aplicații" + (pret === "gratuite" ? " gratuite" : pret === "open-source" ? " open-source" : "") + " pentru " + OSN[k];
  const desc = t + ": " + plural(L.length, "aplicație", "aplicații") + " explicate în română, cu preț, platforme, alternative și link spre site-ul oficial.";
  const qsT = "?os=" + id + (pret ? "&pret=" + pret : "");
  const html = crumbsHtml([["Acasă", "/"], ["Aplicații", "/p/exploreaza.html"], [OSN[k]]]) +
    "<h1>" + esc(t) + "</h1><p>" + esc(desc) + "</p><ol>" + L.map((a) => '<li><a href="/aplicatie/' + esc(a.i) + '">' + esc(a.n) + "</a> · " + PRET[a.p] + " · " + esc(a.d) + "</li>").join("") + "</ol>";
  return { ok: true, baza: "/p/exploreaza.html", qs: qsT, canon: "/aplicatii/" + id, titlu: t, desc, html,
    ld: [crumbsLd([["Acasă", "/"], ["Aplicații", "/p/exploreaza.html"], [OSN[k], "/aplicatii/" + id]]),
      { "@context": "https://schema.org", "@type": "ItemList", name: t, numberOfItems: L.length, itemListElement: L.slice(0, 50).map((x, n) => ({ "@type": "ListItem", position: n + 1, name: x.n, url: SITE + "/aplicatie/" + x.i })) }] };
}

function paginaAiCat(d, id, q) {
  const c = d.AICAT[id];
  const rest = new URLSearchParams(q); rest.delete("cat");
  if (!c) return { ok: false, baza: "/p/ai.html", qs: "", titlu: "Categoria nu există" };
  const pentru = PENTRU[q.get("pentru")] ? q.get("pentru") : "", pret = q.get("pret") === "gratuite", ro = !!q.get("ro");
  const L = d.D.ai.filter((a) => a.c === id && (!pret || a.p !== "p") && (!pentru || a.u.indexOf(pentru) > -1) && (!ro || a.ro));
  const t = "Unelte AI: " + c.n + (pentru ? " pentru " + PENTRU[pentru].toLowerCase() : "") + (pret ? " gratuite" : "") + (ro ? " în română" : "");
  const desc = t + ": " + plural(L.length, "unealtă", "unelte") + " de inteligență artificială explicate în română, cu preț, ce știu să facă și dacă înțeleg limba română.";
  const qsT = "?cat=" + id + (rest.toString() ? "&" + rest : "");
  const html = crumbsHtml([["Acasă", "/"], ["Unelte AI", "/p/ai.html"], [c.n]]) +
    "<h1>" + esc(t) + "</h1><p>" + esc(desc) + "</p><ol>" + L.map((a) => '<li><a href="/ai/' + esc(a.i) + '">' + esc(a.n) + "</a> · " + PRET[a.p] + " · " + esc(a.d) + "</li>").join("") + "</ol>";
  return { ok: true, baza: "/p/ai.html", qs: qsT, canon: "/categorie-ai/" + id, titlu: t, desc, html,
    ld: [crumbsLd([["Acasă", "/"], ["Unelte AI", "/p/ai.html"], [c.n, "/categorie-ai/" + id]]),
      { "@context": "https://schema.org", "@type": "ItemList", name: t, numberOfItems: L.length, itemListElement: L.map((x, k) => ({ "@type": "ListItem", position: k + 1, name: x.n, url: SITE + "/ai/" + x.i })) }] };
}

/* ---------- sitemap ---------- */
async function sitemap(ctx) {
  const cheie = new Request(SITE + "/sitemap-aplicatii.xml?__v=" + VER);
  const hit = await caches.default.match(cheie);
  if (hit) return hit;
  const d = await catalog(ctx), zi = d.D.v || new Date().toISOString().slice(0, 10);
  const u = (loc, freq, pr) => "<url><loc>" + SITE + esc(loc) + "</loc><lastmod>" + zi + "</lastmod><changefreq>" + freq + "</changefreq><priority>" + pr + "</priority></url>";
  // alternative: primele 3 aplicații din fiecare grup cu cel puțin 3 programe (restul ar fi aproape identice)
  const alt = [];
  for (const g in d.GRP) if (d.GRP[g].length >= 3) alt.push(...d.GRP[g].slice(0, 3));
  const linii = [
    u("/", "daily", "1.0"), u("/p/exploreaza.html", "daily", "0.9"), u("/p/ai.html", "daily", "0.9"), u("/p/alternative.html", "weekly", "0.8"),
    u("/aplicatii/android", "weekly", "0.8"), u("/aplicatii/iphone", "weekly", "0.8"),
    ...d.D.cats.map((c) => u("/categorie/" + c[0], "weekly", "0.8")),
    ...d.D.aicats.map((c) => u("/categorie-ai/" + c[0], "weekly", "0.8")),
    ...d.APPS.map((a) => u("/aplicatie/" + a.i, "weekly", "0.7")),
    ...d.D.ai.map((a) => u("/ai/" + a.i, "weekly", "0.7")),
    ...alt.map((a) => u("/alternative/" + a.i, "weekly", "0.6")),
  ];
  const xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + linii.join("\n") + "\n</urlset>\n";
  const r = new Response(xml, { headers: { "Content-Type": "application/xml; charset=utf-8", "Cache-Control": "public, max-age=3600" } });
  ctx.waitUntil(caches.default.put(cheie, r.clone()));
  return r;
}
