// node scripts/brand/render.js <work folder from prepare.py>
// Lays out the logo, the icons and the Play feature graphic in Chrome. See build.sh.
const { chromium } = require('playwright-core');
const fs = require('fs'), path = require('path');
const { pathToFileURL } = require('url');
const root = path.resolve(__dirname, '../..'), work = path.resolve(process.argv[2]);
const url = (f) => pathToFileURL(f).href;
const INK = '#2B1300', CREAM = '#FFF4E6';
const words = fs.readFileSync(path.join(root, 'store/logo/svg/logo-wordmark.svg'), 'utf8');
const burst = url(path.join(root, 'store/logo/svg/adaptive-background.svg'));
const rim = url(path.join(work, 'hero-rim.png')), mono = url(path.join(work, 'hero-mono.png'));
const RATIO = fs.readFileSync(path.join(work, 'hero-rim.png')).readUInt32BE(20) / fs.readFileSync(path.join(work, 'hero-rim.png')).readUInt32BE(16);

const img = (src, x, y, w, more = '') => `<img src="${src}" style="position:absolute;left:${x}px;top:${y}px;width:${w}px;height:${src === burst ? w : w * RATIO}px;${more}">`;
// The khatam, the eight-point star of Moroccan tilework, as a halo
const star = (cx, cy, r, fill, op) => {
  const pts = [...Array(16)].map((_, i) => { const a = (i * Math.PI) / 8, q = i % 2 ? r * 0.765 : r; return `${cx + q * Math.sin(a)},${cy - q * Math.cos(a)}`; });
  return `<polygon points="${pts.join(' ')}" fill="${fill}" opacity="${op}"/>`;
};
const halo = (s, cx, cy, r) => `<svg width="${s}" height="${s}" style="position:absolute;left:0;top:0">${star(cx, cy, r * 1.1, '#FFD23F', 0.55)}${star(cx, cy, r, '#FFF0D2', 0.9)}${star(cx, cy, r * 0.86, '#FFC266', 0.75)}</svg>`;
// The square picture: the sunburst, the star, and the hero from the chest up. Everything is in thousandths of its side.
const square = (s) => { const k = s / 1000; return img(burst, 0, 0, s) + halo(s, 470 * k, 400 * k, 372 * k) + img(rim, -18 * k, 46 * k, 1060 * k, `filter:drop-shadow(0 ${10 * k}px ${14 * k}px rgba(90,30,0,.45))`); };
const badge = (x, y, d) => `<div style="position:absolute;left:${x}px;top:${y}px;width:${d}px;height:${d}px;border-radius:50%;background:${INK}">
<div style="position:absolute;inset:${d * 0.018}px;border-radius:50%;background:${CREAM}"></div>
<div style="position:absolute;left:${d * 0.04}px;top:${d * 0.04}px;width:${d * 0.92}px;height:${d * 0.92}px;border-radius:50%;overflow:hidden">${square(d * 0.92)}</div></div>`;
const wordmark = (x, y, w) => `<div style="position:absolute;left:${x}px;top:${y}px;width:${w}px">${words.replace(/width="\d+" height="\d+"/, `style="width:100%;display:block;overflow:visible"`)}</div>`;

// Adaptive icon layers: 1024 is 108 dp and only the middle 66 dp (626 px) is always seen.
const layer = (src) => img(src, 512 - 300, 222, 600);
const shots = [
  ['icon.png', 1024, 1024, square(1024)],
  ['background.png', 1024, 1024, img(burst, 0, 0, 1024) + halo(1024, 490, 440, 250)],
  ['foreground.png', 1024, 1024, layer(rim)],
  ['monochrome.png', 1024, 1024, layer(mono)],
  ['mark.png', 1024, 1024, badge(16, 16, 992)],
  ['stacked.png', 1800, 1500, badge(450, 30, 900) + wordmark(60, 1000, 1690)],
  ['horizontal.png', 2277, 600, badge(20, 20, 560) + wordmark(630, 120, 1610)],
  ['wordmark.png', 1796, 360, wordmark(0, 0, 1796)],
];
const scene = path.join(work, 'feature-scene.png');
if (fs.existsSync(scene)) shots.push(['feature.png', 1024, 500, `<img src="${url(scene)}" style="position:absolute;left:0;top:0;width:1024px;height:500px;object-fit:cover">
<div style="position:absolute;inset:0;background:linear-gradient(90deg,rgba(232,93,4,.96) 0,rgba(255,122,0,.9) 34%,rgba(255,122,0,0) 66%)"></div>
${wordmark(36, 128, 560)}
<div style="position:absolute;left:42px;top:270px;width:520px;color:${CREAM};font:italic 900 27px 'Segoe UI',Inter,Arial;text-shadow:2px 2px 0 rgba(43,19,0,.6)">Run Morocco. Outrun the giant bottle!</div>
${img(rim, 660, 22, 345, 'filter:drop-shadow(0 8px 14px rgba(43,19,0,.5))')}`]);

(async () => {
  const b = await chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : { channel: 'chrome' });
  const p = await b.newPage();
  for (const [name, w, h, body] of shots) {
    const f = path.join(work, 'page.html');
    fs.writeFileSync(f, `<meta charset="utf8"><body style="margin:0;background:transparent;overflow:hidden">${body}</body>`);
    await p.setViewportSize({ width: w, height: h });
    await p.goto(url(f), { waitUntil: 'load' });
    await p.evaluate(() => Promise.all([...document.images].map((i) => i.decode())));
    await p.screenshot({ path: path.join(work, name), omitBackground: true });
  }
  await b.close();
})().catch((e) => { console.error(e); process.exit(1); });
