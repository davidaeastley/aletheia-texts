// Downloads the official exterior photo churchofjesuschrist.org shows on each DEDICATED temple's own
// detail page. Every dedicated temple has already had its public open house and dedication, so this
// site's current hero image is reliably a real photograph of the finished building, not a rendering
// (confirmed earlier -- see fetch-renderings.js's own notes, which skip the couple of undedicated
// temples where the opposite is true). Run from this directory: node fetch-photos.js
const fs = require('fs');
const path = require('path');
const DEDICATED = fs.readFileSync(path.join(__dirname, 'dedicated.txt'), 'utf8').split('\n').map(l => l.trim()).filter(Boolean);
const UA = 'Mozilla/5.0 (compatible; AletheiaAppResearch/1.0; contact: github.com/davidaeastley/Aletheia)';
function sleep(ms) { return new Promise(r => setTimeout(r, ms)); }

function churchSlug(name) {   // churchofjesuschrist.org keeps "temple" in its slug, unlike our own slugify()
  return name.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase()
    .replace(/[‘’ʼ']/g, '').replace(/\./g, '').trim()
    .replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
}
function ourSlug(name) {   // matches build-temples.js's slugify(), so the pack can look photos up by it
  return name.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase()
    .replace(/[‘’ʼ']/g, '').replace(/\./g, '').replace(/\btemple\b/g, '').trim()
    .replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
}
// churchofjesuschrist.org has since renamed these on its own site (not just the fan site -- see
// build-temples.js's own NAME_ALIASES, which handles the same two temples for a different reason)
const CHURCH_SLUG_ALIASES = {
  'provo-utah-temple': 'provo-utah-rock-canyon-temple',
  'gila-valley-arizona-temple': 'the-gila-valley-arizona-temple',
  // churchSlug() strips periods and apostrophes, but the official site keeps them literally for these
  'st-george-utah-temple': 'st.-george-utah-temple',
  'washington-dc-temple': 'washington-d.c.-temple',
  'nukualofa-tonga-temple': "nuku'alofa-tonga-temple",
  'st-louis-missouri-temple': 'st.-louis-missouri-temple',
  'st-paul-minnesota-temple': 'st.-paul-minnesota-temple',
};

const outDir = path.join(__dirname, 'photos');
fs.mkdirSync(outDir, { recursive: true });
const results = [];

(async () => {
  for (const line of DEDICATED) {
    const [name] = line.split('|');
    const slug = ourSlug(name);
    let cSlug = churchSlug(name);
    cSlug = CHURCH_SLUG_ALIASES[cSlug] || cSlug;
    const pageUrl = 'https://www.churchofjesuschrist.org/temples/details/' + cSlug + '?lang=eng';
    try {
      const pageRes = await fetch(pageUrl, { headers: { 'User-Agent': UA } });
      if (!pageRes.ok) { results.push({ name, error: 'page HTTP ' + pageRes.status, url: pageUrl }); await sleep(400); continue; }
      const html = await pageRes.text();
      const m = html.match(/Details_detail-image[^"]*"><div class="Image_image[^"]*"><img src="(https:\/\/www\.churchofjesuschrist\.org\/imgs\/[^"]+?)\/full\/\d+%2C\/0\/default"/);
      if (!m) { results.push({ name, skipped: 'no image published', url: pageUrl }); await sleep(400); continue; }
      let width = 900, buf = null;
      while (width >= 400) {
        const imgRes = await fetch(m[1] + '/full/' + width + ',/0/default', { headers: { 'User-Agent': UA } });
        if (imgRes.ok) { buf = Buffer.from(await imgRes.arrayBuffer()); break; }
        width -= 200;
      }
      if (!buf) { results.push({ name, error: 'image fetch failed at all widths', url: pageUrl }); await sleep(400); continue; }
      fs.writeFileSync(path.join(outDir, slug + '.jpg'), buf);
      results.push({ name, slug, bytes: buf.length });
    } catch (e) {
      results.push({ name, error: e.message });
    }
    await sleep(500);
  }
  fs.writeFileSync(path.join(__dirname, 'photos-report.json'), JSON.stringify(results, null, 1), 'utf8');
  const ok = results.filter(r => r.slug).length, skipped = results.filter(r => r.skipped).length, failed = results.filter(r => r.error).length;
  console.log('Downloaded:', ok, ' Skipped:', skipped, ' Failed:', failed, ' Total:', results.length);
  if (skipped) results.filter(r => r.skipped).forEach(r => console.log('  SKIPPED:', r.name, '-', r.url));
  if (failed) results.filter(r => r.error).forEach(r => console.log('  FAILED:', r.name, '-', r.error, r.url || ''));
})();
