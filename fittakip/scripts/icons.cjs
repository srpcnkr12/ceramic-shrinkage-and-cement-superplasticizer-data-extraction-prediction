// Simgeleri ve açılış ekranını üretir (geliştirme aracı; Playwright gerekir)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const root = path.join(__dirname, '..');
const svg = fs.readFileSync(path.join(root, 'www/icons/icon.svg'), 'utf8');
const full = svg.replace('rx="112"', 'rx="0"');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  const shot = async (html, w, h, out) => {
    await p.setViewportSize({ width: w, height: h });
    await p.setContent(`<html><body style="margin:0;background:#060706">${html}</body></html>`);
    await p.screenshot({ path: out, omitBackground: false });
  };
  const sq = (s, src) => `<div style="width:${s}px;height:${s}px">${src.replace('<svg ', `<svg width="${s}" height="${s}" `)}</div>`;
  await shot(sq(192, svg), 192, 192, path.join(root, 'www/icons/icon-192.png'));
  await shot(sq(512, svg), 512, 512, path.join(root, 'www/icons/icon-512.png'));
  const ios = path.join(root, 'ios/App/App/Assets.xcassets');
  await shot(sq(1024, full), 1024, 1024, path.join(ios, 'AppIcon.appiconset/AppIcon-512@2x.png'));
  const splash = `<div style="width:2732px;height:2732px;display:grid;place-items:center">${sq(420, svg)}</div>`;
  for (const f of ['splash-2732x2732.png', 'splash-2732x2732-1.png', 'splash-2732x2732-2.png'])
    await shot(splash, 2732, 2732, path.join(ios, 'Splash.imageset', f));
  await b.close(); console.log('ok');
})();
