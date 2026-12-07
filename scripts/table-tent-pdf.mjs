// Prints the Campaign page's bar table tent as a 4 x 6 in PDF for partner bars.
//
//   1. npm run dev            (in another terminal)
//   2. node scripts/table-tent-pdf.mjs
//
// Writes public/campaign/table-tent.pdf. Uses the Chrome already installed on
// this Mac; nothing is downloaded. Rerun after changing the tent.
import { chromium } from 'playwright-core';
import { mkdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const url = process.env.SITE_URL || 'http://localhost:4321';
// A printed card must link to the published site, not this machine.
const published = 'https://connorshibley.github.io/around-site';
const out = join(root, 'public/campaign/table-tent.pdf');

const browser = await chromium.launch({ channel: 'chrome', headless: true });
try {
  const page = await browser.newPage();
  await page.emulateMedia({ media: 'screen' });
  await page.goto(url + '/campaign', { waitUntil: 'load' });
  const width = await page.evaluate(async (published) => {
    const tent = document.querySelector('.tent');
    for (const img of tent.querySelectorAll('img')) img.loading = 'eager';
    await Promise.all([...tent.querySelectorAll('img')].map((img) => img.decode()));
    await document.fonts.ready;
    for (const a of tent.querySelectorAll('a')) a.href = published + new URL(a.href).pathname.replace(/^\/around-site/, '') + new URL(a.href).hash;
    const width = tent.getBoundingClientRect().width;
    const style = document.createElement('style');
    style.textContent = `body * { visibility: hidden; }
      .tent, .tent * { visibility: visible; }
      .tent { position: fixed; inset: 0 auto auto 0; width: ${width}px; margin: 0; border: 0; border-radius: 0; box-shadow: none; }`;
    document.head.append(style);
    scrollTo(0, 0);
    return width;
  }, published);
  mkdirSync(dirname(out), { recursive: true });
  // The card is laid out at its on-screen width; scale it up to exactly 4 in (96 CSS px per inch).
  await page.pdf({ path: out, width: '4in', height: '6in', printBackground: true, margin: { top: 0, right: 0, bottom: 0, left: 0 }, pageRanges: '1', scale: (4 * 96) / width });
  console.log('Wrote', out);
} finally {
  await browser.close();
}
