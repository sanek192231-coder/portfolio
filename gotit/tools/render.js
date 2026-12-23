// node tools/render.js <src dir> <variant 25|15> <out dir> [first frame] [last frame, exclusive] [step]
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
(async () => {
  const [src, v, out, a = '0', b = '', step = '1'] = process.argv.slice(2);
  fs.mkdirSync(out, { recursive: true });
  const br = await chromium.launch(); const pg = await (await br.newContext({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 })).newPage();
  pg.on('pageerror', e => console.log('PAGE ERROR', e.message)); pg.on('console', m => m.type() === 'error' && console.log('console', m.text()));
  await pg.goto('file://' + path.resolve(src, 'index.html') + '?v=' + v); await pg.evaluate(() => window.ready);
  const D = await pg.evaluate(() => CFG.D), end = b ? +b : Math.round(D * 30);
  for (let i = +a; i < end; i += +step) {
    await pg.evaluate(t => seek(t), i / 30);
    await pg.screenshot({ path: path.join(out, String(i + 1).padStart(4, '0') + '.jpg'), type: 'jpeg', quality: 95 });
  }
  await br.close();
})();
