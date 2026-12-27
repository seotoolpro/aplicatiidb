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
