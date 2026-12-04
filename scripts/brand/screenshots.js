// Takes the store screenshots from the web build, at the exact sizes the stores want.
//   npx expo export --platform web --output-dir <dist>
//   node scripts/brand/screenshots.js <dist> [out=store/screenshots] [set,set] [name,name]
// Needs playwright-core and Chrome. Test runs never reach the online leaderboard: its requests are blocked.
const { chromium } = require('playwright-core');
const http = require('http'), fs = require('fs'), path = require('path');
const [, , dist, out = 'store/screenshots', sets, only] = process.argv;

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png', '.jpg': 'image/jpeg', '.ttf': 'font/ttf', '.m4a': 'audio/mp4' };
const server = http.createServer((q, r) => {
  let f = path.join(dist, decodeURIComponent(q.url.split('?')[0]));
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(dist, 'index.html');
  r.setHeader('content-type', TYPES[path.extname(f)] || 'application/octet-stream');
  fs.createReadStream(f).pipe(r);
});

const SETS = {
  'ios-6.7': { lang: 'en', width: 430, height: 932 },
  'ios-6.7-fr': { lang: 'fr', width: 430, height: 932 },
  'ios-6.7-ar': { lang: 'ar', width: 430, height: 932 },
  'android-phone': { lang: 'en', width: 432, height: 768, scale: 2.5 },
  // Only the street, for render.js to put behind the Google Play banner
  scene: { lang: 'en', width: 1024, height: 500, scale: 2, names: ['feature-scene'] },
};
const PLAY = { en: 'Play the Cities', fr: 'Jouer les villes', ar: 'العب المدن' };
const NAMES = { fr: { Tangier: 'Tanger' }, ar: { Casablanca: 'الدار البيضاء', Marrakech: 'مراكش', Tangier: 'طنجة', Rabat: 'الرباط' } };
const SHOP = { en: 'Suits', fr: 'Tenues', ar: 'البدلات' };

// Where in each city to stand. `set` goes into the game's state, so the picture is a moment of a real run.
const SHOTS = {
  '1-title': { screen: 'title' },
  '2-casablanca': { city: 'Casablanca', z: 334, clear: 1, at: { y: 1.25, vy: 4 }, set: { cans: 16, bonus: 330 } },
  '3-marrakech': { city: 'Marrakech', z: 520, set: { cans: 26, bonus: 520 }, at: { runPhase: 2 } },
  '4-chase': { city: 'Casablanca', z: 1230, from: 60, gap: 6, set: { cans: 48, bonus: 1230 }, at: { runPhase: 2 } },
  '5-cities': { screen: 'cities' },
  '6-tangier': { city: 'Tangier', z: 802, set: { cans: 41, bonus: 900 }, at: { runPhase: 5.1 } },
  '7-rabat-night': { city: 'Rabat', z: 362, set: { cans: 19, bonus: 360 }, at: { runPhase: 2 } },
  '8-suits': { screen: 'shop' },
  'feature-scene': { city: 'Casablanca', z: 700, cam: { pos: [0.5, 3.2, -3], look: [-9, 8, -40] } },
};
if (process.env.SHOTS) Object.assign(SHOTS, JSON.parse(process.env.SHOTS)); // try other spots without editing this file

const SAVE = {
  name: 'Charbaman', unlocked: 8, coached: true, reviewAsked: true, wallet: 1340,
  best: { casablanca: 10180, rabat: 11250, safi: 12430, agadir: 9870, marrakech: 13120 },
  stars: { casablanca: 3, rabat: 2, safi: 2, agadir: 1, marrakech: 2 },
  suits: ['classic', 'mint', 'majorelle'], suit: 'classic',
};

(async () => {
  await new Promise((r) => server.listen(0, r));
  const url = `http://localhost:${server.address().port}`;
  const b = await chromium.launch({ ...(process.env.CHROME ? { executablePath: process.env.CHROME } : { channel: 'chrome' }), args: ['--use-angle=d3d11', '--mute-audio', '--ignore-gpu-blocklist'] });
  for (const [set, { lang, width, height, scale = 3, names }] of Object.entries(SETS)) {
    if (sets && !sets.split(',').includes(set)) continue;
    fs.mkdirSync(path.join(out, set), { recursive: true });
    const ctx = await b.newContext({ viewport: { width, height }, deviceScaleFactor: scale, locale: lang });
    await ctx.route(/googleapis|firebase/, (r) => r.abort());
    await ctx.addInitScript((s) => localStorage.setItem('charbaman:save:v1', s), JSON.stringify({ ...SAVE, settings: { sound: false, music: false, haptics: false, lang, graphics: 'high' } }));
    for (const [name, o] of Object.entries(SHOTS)) {
      if (names ? !names.includes(name) : name === 'feature-scene') continue;
      if (only && !only.split(',').includes(name)) continue;
      const p = await ctx.newPage();
      p.on('pageerror', (e) => console.log('PAGEERR', set, name, e.message.slice(0, 300)));
      await p.goto(url);
      await p.waitForTimeout(2500);
      if (o.screen === 'shop') await p.getByText(SHOP[lang]).first().click();
      if (o.screen === 'cities' || o.city) await p.getByText(PLAY[lang]).first().click();
      await p.waitForTimeout(900);
      if (o.city) {
        await p.getByText(NAMES[lang]?.[o.city] ?? o.city, { exact: true }).first().click({ force: true });
        await p.waitForFunction(() => globalThis.__charbaGfx && globalThis.__charbaGame, null, { timeout: 60000 });
        await p.waitForTimeout(1200);
        await p.keyboard.press('Space');
        await p.waitForTimeout(2600); // the city's name has come and gone
        await p.evaluate(async (o) => {
          const s = globalThis.__charbaGame, sleep = (ms) => new Promise((r) => setTimeout(r, ms));
          s.z = o.z - (o.from || 14);
          s.checkpointZ = Math.max(0, s.z - 5);
          Object.assign(s, { x: o.x || 0, y: 0, vy: 0, slide: 0, tajine: 0, stun: 0, invuln: 99, health: 3, lives: 3 }, o.set);
          for (let k = 0; s.z < o.z && k < 900; k++) {
            // Nothing may trip him on the way to the spot, and nothing stands right in front of him there.
            for (const e of s.entities) {
              const front = e.z - e.depth / 2;
              if (e.z > s.z - 4 && front < Math.min(s.z + 20, o.z + (e.kind === 'can' ? 2 : (o.clear || 5)))) e.done = true, (e.z = s.z - 80);
            }
            if (o.gap) s.chaseGap = o.gap;
            await sleep(6);
          }
          Object.assign(s, { invuln: 0, shield: 0, magnet: 0, skate: 0, rush: 0 }, o.at);
          if (o.cam) {
            globalThis.__charbaGfx.debugCamera = o.cam;
            const c = document.querySelector('canvas');
            for (const el of document.body.querySelectorAll('*')) if (!el.contains(c)) el.style.visibility = 'hidden';
          }
          await sleep(o.settle || 60);
          globalThis.requestAnimationFrame = () => 0;
          await sleep(120);
        }, o);
      }
      await p.screenshot({ path: path.join(out, set, `${name}.png`) });
      await p.close();
      console.log(set, name);
    }
    await ctx.close();
  }
  await b.close();
  server.close();
})().catch((e) => { console.error(e); process.exit(1); });
