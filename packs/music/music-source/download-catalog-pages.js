// Bulk-downloads page images for a catalog.churchofjesuschrist.org-hosted
// hymnbook, once its page-id list has been extracted (see ids-<slug>.json,
// produced via the React-Fiber-walk technique run in the browser against
// https://catalog.churchofjesuschrist.org/assets?id=<ASSET_ID>&crate=0&index=0&lang=eng).
// Each page is fetched unauthenticated from the catalog's own delivery API:
//   GET /api/delivery/<pageId>?op=ORIGINAL
// Usage: node download-catalog-pages.js <slug>
// Reads ids-<slug>.json ([[pageId, filename], ...]) and writes
// scans/<slug>/page-NNN.jpg for each entry, skipping ones already present.
const fs = require('fs');
const path = require('path');

const slug = process.argv[2];
if (!slug) { console.error('usage: node download-catalog-pages.js <slug>'); process.exit(1); }

const idsFile = path.join(__dirname, `ids-${slug}.json`);
const ids = JSON.parse(fs.readFileSync(idsFile, 'utf8'));
const outDir = path.join(__dirname, 'scans', slug);
fs.mkdirSync(outDir, { recursive: true });

const UA = 'Mozilla/5.0 (compatible; AletheiaAppResearch/1.0; contact: github.com/davidaeastley/Aletheia)';
function sleep(ms) { return new Promise(r => setTimeout(r, ms)); }

(async () => {
  let ok = 0, failed = 0, skipped = 0;
  for (let i = 0; i < ids.length; i++) {
    const [id] = ids[i];
    const outPath = path.join(outDir, 'page-' + String(i + 1).padStart(3, '0') + '.jpg');
    if (fs.existsSync(outPath) && fs.statSync(outPath).size > 1000) { skipped++; continue; }
    const url = `https://catalog.churchofjesuschrist.org/api/delivery/${id}?op=ORIGINAL`;
    try {
      const res = await fetch(url, { headers: { 'User-Agent': UA } });
      if (!res.ok) { console.log('FAILED', i + 1, id, res.status); failed++; continue; }
      const buf = Buffer.from(await res.arrayBuffer());
      fs.writeFileSync(outPath, buf);
      ok++;
      if ((i + 1) % 25 === 0) console.log(`${slug}: ${i + 1}/${ids.length}`);
    } catch (e) {
      console.log('ERROR', i + 1, id, e.message);
      failed++;
    }
    await sleep(150);
  }
  console.log(`${slug} done: ${ok} downloaded, ${skipped} skipped (already had), ${failed} failed, total ${ids.length}`);
})();
