// Capturi ale paginilor noi, cu imaginile reale (rulează pe GitHub)
const { chromium } = require('playwright');
const ids = (process.argv[2] || 'vlc').split(',');
(async () => {
  const b = await chromium.launch();
  for (const id of ids) {
    for (const [th, w, n] of [['light', 1366, 'desktop'], ['dark', 1366, 'desktop-dark'], ['light', 390, 'telefon']]) {
      const p = await b.newPage({ viewport: { width: w, height: 900 }, deviceScaleFactor: w < 500 ? 2 : 1 });
      await p.addInitScript(t => localStorage.setItem('adb-theme', t), th);
      const u = id.startsWith('ai-') ? 'ai.html?id=' + id.slice(3) : 'aplicatie.html?id=' + id;
      await p.goto('http://localhost:8787/p/' + u, { waitUntil: 'networkidle' }).catch(() => {});
      await p.waitForTimeout(2500);
      await p.screenshot({ path: `prev/${id}-${n}.jpg`, type: 'jpeg', quality: 82, fullPage: true });
      await p.close();
    }
  }
  await b.close();
})();
