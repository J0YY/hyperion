import { chromium } from 'playwright';
import { mkdirSync } from 'fs';
const OUT = '/tmp/hyperion'; mkdirSync(OUT, { recursive: true });
const browser = await chromium.launch({
  args: ['--use-gl=angle', '--use-angle=swiftshader', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader'],
});
const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
const errors = [];
page.on('console', (m) => { if (m.type() === 'error') errors.push('CONSOLE: ' + m.text()); });
page.on('pageerror', (e) => errors.push('PAGEERROR: ' + e.message));
await page.goto('http://localhost:4173/', { waitUntil: 'networkidle' });
await page.waitForTimeout(2500);

// Main view with new buttons visible
await page.screenshot({ path: `${OUT}/A-main-buttons.png` });
console.log('triggers present:', !!(await page.$('#research-trigger')), !!(await page.$('#demos-trigger')));

// Research overlay
const rt = await page.$('#research-trigger');
if (rt) { await rt.click(); await page.waitForTimeout(1500); await page.screenshot({ path: `${OUT}/B-research.png` });
  // advance a few slides
  await page.keyboard.press('ArrowRight'); await page.keyboard.press('ArrowRight'); await page.keyboard.press('ArrowRight');
  await page.waitForTimeout(1500); await page.screenshot({ path: `${OUT}/C-research-slide.png` });
  await page.keyboard.press('Escape'); await page.waitForTimeout(800);
}

// Demos
const dt = await page.$('#demos-trigger');
if (dt) { await dt.click(); await page.waitForTimeout(900); await page.screenshot({ path: `${OUT}/D-demos-panel.png` });
  const play = await page.$('.demo-play');
  if (play) { await play.click(); await page.waitForTimeout(3500); await page.screenshot({ path: `${OUT}/E-demo-card.png` }); }
  else console.log('!! .demo-play not found');
}

console.log('\n=== JS errors (' + errors.length + ') ===');
errors.slice(0, 30).forEach((e) => console.log(e));
await browser.close();
