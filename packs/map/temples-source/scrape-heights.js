// Fetches each temple page from churchofjesuschristtemples.org and extracts the building's
// Height fact (feet). Polite: rate-limited, descriptive User-Agent. Writes Name|HeightFt lines.
const fs = require('fs');
const path = require('path');

const urls = fs.readFileSync(process.argv[2], 'utf8').split('\n').map(l => l.trim()).filter(Boolean);
const outPath = process.argv[3];
const UA = 'Mozilla/5.0 (compatible; AletheiaAppResearch/1.0; contact: github.com/davidaeastley/Aletheia)';

function sleep(ms) { return new Promise(r => setTimeout(r, ms)); }

(async () => {
  const out = [];
  const failed = [];
  for (let i = 0; i < urls.length; i++) {
    const rel = urls[i];
    const url = 'https://churchofjesuschristtemples.org' + rel;
    try {
      const res = await fetch(url, { headers: { 'User-Agent': UA } });
      const html = await res.text();
      const titleM = html.match(/<title>([^<]*)\s*\|\s*ChurchofJesusChristTemples\.org<\/title>/i);
      const name = titleM ? titleM[1].trim() : null;
      const heightM = html.match(/<h4 class="label">Height:&nbsp;\s*<\/h4>\s*([0-9,.]+)\s*feet/i);
      const heightFt = heightM ? parseFloat(heightM[1].replace(/,/g, '')) : null;
      if (name && heightFt != null) out.push(name + '|' + heightFt);
      else failed.push(rel + ' (name=' + name + ' height=' + heightFt + ')');
    } catch (e) {
      failed.push(rel + ' (error: ' + e.message + ')');
    }
    if (i % 20 === 0) console.log(i + '/' + urls.length);
    await sleep(350);
  }
  fs.writeFileSync(outPath, out.join('\n') + '\n', 'utf8');
  console.log('Done. Got height for', out.length, 'of', urls.length);
  console.log('Missing/failed (' + failed.length + '):');
  failed.forEach(f => console.log(' -', f));
})();
