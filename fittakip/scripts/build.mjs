// www klasörünü hazırlar: yerel fontu kopyalar ve derleme damgası yazar.
// (Uygulama internet olmadan da aynı görünsün diye font uygulamanın içine gömülür.)
import { mkdirSync, copyFileSync, writeFileSync, existsSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const www = join(root, 'www');
const fontSrc = join(root, 'node_modules/@fontsource-variable/manrope/files');
mkdirSync(join(www, 'fonts'), { recursive: true });
for (const f of ['manrope-latin-wght-normal.woff2', 'manrope-latin-ext-wght-normal.woff2']) {
  const src = join(fontSrc, f);
  if (existsSync(src)) copyFileSync(src, join(www, 'fonts', f));
}
const stamp = Date.now();
writeFileSync(join(www, 'js/build.js'), `window.FT_BUILD = ${stamp};\n`);
console.log('www hazır, derleme damgası:', new Date(stamp).toLocaleString('tr-TR'));
