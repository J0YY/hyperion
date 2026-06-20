// Screenshot each Hyperion stage from the running preview server, for visual QA.
import { chromium } from 'playwright';

const URL = process.env.URL || 'http://localhost:4173/';
const OUT = '/tmp/hyperion';
import { mkdirSync } from 'fs';
mkdirSync(OUT, { recursive: true });

const stages = ['terrain', 'gates', 'currents', 'ride', 'network'];

const browser = await chromium.launch({
  args: ['--use-gl=angle', '--use-angle=swiftshader', '--ignore-gpu-blocklist',
         '--enable-webgl', '--enable-unsafe-swiftshader'],
});
const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });

const errors = [];
page.on('console', (m) => { if (m.type() === 'error') errors.push('CONSOLE: ' + m.text()); });
page.on('pageerror', (e) => errors.push('PAGEERROR: ' + e.message));

await page.goto(URL, { waitUntil: 'networkidle' });
await page.waitForTimeout(2500); // let data load + loader hide

for (let i = 0; i < stages.length; i++) {
  await page.keyboard.press(String(i + 1));
  await page.waitForTimeout(i === 1 ? 6500 : 3000); // gates auto-sweep is ~5s
  await page.screenshot({ path: `${OUT}/${i + 1}-${stages[i]}.png` });
  console.log(`shot ${stages[i]}`);
}

// On the network stage, click Find Route for the money shot.
const go = await page.$('.route-go');
if (go) {
  await go.click();
  await page.waitForTimeout(2800);
  await page.screenshot({ path: `${OUT}/6-route.png` });
  console.log('shot route');
} else {
  console.log('!! .route-go not found');
}

console.log('\n=== JS errors (' + errors.length + ') ===');
errors.slice(0, 40).forEach((e) => console.log(e));
await browser.close();
