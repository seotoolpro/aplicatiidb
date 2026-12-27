# De făcut după ce cumpărăm domeniul (aprobat în principiu, nu începe fără acord)

Domeniu propus: www.aplicatiidb.ro (de confirmat la cumpărare).

1. Adrese curate prin worker Cloudflare (ca la JocuriDB /joc/<slug>):
   /aplicatie/<id>, /ai/<id>, /alternative/<id>, /categorie/<cat>.
   Worker-ul scrie pe server titlul, descrierea, textul, capturile și JSON-LD.
   /p/aplicatie.html?id=<id> → 301 spre adresa nouă.
2. Sitemap: /sitemap-aplicatii.xml (aplicații, AI, alternative, categorii),
   actualizat automat; legat în robots.txt; trimis o dată în Search Console.
3. Ordine: worker testat pe workers.dev → domeniu în Cloudflare → domeniu la Blogger
   → ruta worker-ului → scoatem noindex → Search Console.

## Stare (27 dec. 2026)
- Domeniul www.aplicatiidb.ro e legat (Blogger + Cloudflare, www pe Proxied, SSL Full).
- Worker-ul `aplicatiidb` (worker/aplicatiidb.js) e activ pe ruta www.aplicatiidb.ro/*:
  adrese curate, sitemap-aplicatii.xml, robots.txt, canonică spre adresa curată pentru ?id=,
  linkurile vechi din articole rescrise automat. Fără redirecționări (site nepublicat).
- Rămas pentru lansare: scoatem noindex din temă, pornim „Vizibil pentru motoarele de căutare” în Blogger,
  regula pentru roboții AI (cu facebookexternalhit permis), Search Console + sitemap.

## Lansat (27 dec. 2026)
- noindex scos din temă, „Vizibil pentru motoarele de căutare” pornit, regula pentru roboții AI activă (Googlebot/Bing/Facebook trec).
- Search Console (proprietate Domeniu aplicatiidb.ro): sitemap-aplicatii.xml (1.935), sitemap.xml (5), sitemap-pages.xml (8), toate „Succes”.
