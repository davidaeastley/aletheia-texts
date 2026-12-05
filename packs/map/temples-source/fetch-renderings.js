// Downloads the official exterior image churchofjesuschrist.org (the Church's own site, not the fan
// site churchofjesuschristtemples.org and not Newsroom's scattered per-article images, which has no
// bulk gallery) currently shows on each undedicated temple's own detail page. For a temple with no
// groundbreaking yet, or no public open house yet, this is reliably the architectural rendering (the
// anticipated design) -- no photograph of the finished building can exist. The couple of temples whose
// public open house has ALREADY happened (building complete, real photos likely already replacing the
// rendering on that page) are skipped here on purpose: they'll get a real photo once dedicated, via the
// same (separate, not-yet-built) pipeline as the other 231 dedicated temples' photos -- never a rendering
// passed off as a photo, and never this site's photo passed off as a photo for an undedicated temple.
// Run from this directory: node fetch-renderings.js
const fs = require('fs');
const path = require('path');
const raw = JSON.parse(fs.readFileSync(path.join(__dirname, 'undedicated-raw.json'), 'utf8'));
const audit = JSON.parse(fs.readFileSync(path.join(__dirname, 'audit-facts.json'), 'utf8'));
const UA = 'Mozilla/5.0 (compatible; AletheiaAppResearch/1.0; contact: github.com/davidaeastley/Aletheia)';
function sleep(ms) { return new Promise(r => setTimeout(r, ms)); }

function fold(s) {
  return s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase()
    .replace(/[‘’ʼ']/g, '').replace(/\btemple\b/g, '').replace(/[^a-z0-9]+/g, ' ').trim();
}
const auditByFold = new Map();
for (const [name, facts] of Object.entries(audit)) auditByFold.set(fold(name), facts);

function churchSlug(name) {   // churchofjesuschrist.org keeps "temple" in its slug, unlike our own slugify()
  return name.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase()
    .replace(/[‘’ʼ']/g, '').replace(/\./g, '').trim()
    .replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
}
function ourSlug(name) {   // matches build-temples.js's slugify(), so the pack can look renderings up by it
  return name.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase()
    .replace(/[‘’ʼ']/g, '').replace(/\./g, '').replace(/\btemple\b/g, '').trim()
    .replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
}
const MONTHS = ['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december'];
function openHouseAlreadyPast(raw, today) {
  if (!raw) return false;
  const all = [...raw.matchAll(/(\d{1,2})\s+(\w+)\s+(\d{4})/g)];
  if (!all.length) return false;
  const last = all[all.length - 1], mon = MONTHS.indexOf(last[2].toLowerCase());
  if (mon < 0) return false;
  return new Date(+last[3], mon, +last[1]) < today;
}

const outDir = path.join(__dirname, 'renderings');
fs.mkdirSync(outDir, { recursive: true });
const today = new Date();
const results = [];

(async () => {
  for (const t of raw) {
    const facts = auditByFold.get(fold(t.name)) || {};
    if (openHouseAlreadyPast(facts['Public Open House'], today)) {
      results.push({ name: t.name, skipped: 'public open house already past -- will get a real photo once dedicated' });
      continue;
    }
    const slug = ourSlug(t.name), cSlug = churchSlug(t.name);
    const pageUrl = 'https://www.churchofjesuschrist.org/temples/details/' + cSlug + '?lang=eng';
    try {
      const pageRes = await fetch(pageUrl, { headers: { 'User-Agent': UA } });
      if (!pageRes.ok) { results.push({ name: t.name, error: 'page HTTP ' + pageRes.status, url: pageUrl }); await sleep(400); continue; }
      const html = await pageRes.text();
      const m = html.match(/Details_detail-image[^"]*"><div class="Image_image[^"]*"><img src="(https:\/\/www\.churchofjesuschrist\.org\/imgs\/[^"]+?)\/full\/\d+%2C\/0\/default"/);
      if (!m) { results.push({ name: t.name, skipped: 'no rendering published yet (no site selected, most likely)', url: pageUrl }); await sleep(400); continue; }
      const imgUrl = m[1] + '/full/900,/0/default';
      const imgRes = await fetch(imgUrl, { headers: { 'User-Agent': UA } });
      if (!imgRes.ok) { results.push({ name: t.name, error: 'image HTTP ' + imgRes.status, url: imgUrl }); await sleep(400); continue; }
      const buf = Buffer.from(await imgRes.arrayBuffer());
      fs.writeFileSync(path.join(outDir, slug + '.jpg'), buf);
      results.push({ name: t.name, slug, bytes: buf.length });
    } catch (e) {
      results.push({ name: t.name, error: e.message });
    }
    await sleep(500);
  }
  fs.writeFileSync(path.join(__dirname, 'renderings-report.json'), JSON.stringify(results, null, 1), 'utf8');
  const ok = results.filter(r => r.slug).length, skipped = results.filter(r => r.skipped).length, failed = results.filter(r => r.error).length;
  console.log('Downloaded:', ok, ' Skipped (already past open house):', skipped, ' Failed:', failed, ' Total:', results.length);
  if (failed) results.filter(r => r.error).forEach(r => console.log('  FAILED:', r.name, '-', r.error));
})();
