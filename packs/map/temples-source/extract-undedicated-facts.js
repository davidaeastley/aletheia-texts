// Merges undedicated-raw.json (status, coordinates, address -- from Wikipedia + geocoding, see
// extract-undedicated.js/geocode-undedicated.js/address-undedicated.js) with audit-facts.json (every
// fact churchofjesuschristtemples.org publishes on each temple's own page, already scraped for all 387
// temples by audit-temple-pages.js -- the same source extract-extra-facts.js already draws on for the
// 231 dedicated temples) to produce undedicated.txt: one clean pipe-delimited row per not-yet-dedicated
// temple, in the same spirit as dedicated.txt + extra-facts.txt. Facts only, never that site's prose.
// Run from this directory: node extract-undedicated-facts.js
const fs = require('fs');
const path = require('path');

const raw = JSON.parse(fs.readFileSync(path.join(__dirname, 'undedicated-raw.json'), 'utf8'));
const audit = JSON.parse(fs.readFileSync(path.join(__dirname, 'audit-facts.json'), 'utf8'));

function fold(s) {
  return s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase()
    .replace(/[‘’ʼ']/g, '').replace(/\btemple\b/g, '').replace(/[^a-z0-9]+/g, ' ').trim();
}
const auditByFold = new Map();
for (const [name, facts] of Object.entries(audit)) auditByFold.set(fold(name), facts);

const MONTHS = ['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december'];
function parseDateBy(rawVal) {
  if (!rawVal) return null;
  const m = rawVal.match(/(\d{1,2})(?:[–-]\d{1,2}\s+\w+)?\s+(\w+)\s+(\d{4})(?:\s+by\s+(.+))?$/i);
  if (!m) return null;
  const mon = MONTHS.indexOf(m[2].toLowerCase()); if (mon < 0) return null;
  return { iso: m[3] + '-' + String(mon + 1).padStart(2, '0') + '-' + String(parseInt(m[1], 10)).padStart(2, '0'), by: m[4] ? m[4].trim() : null };
}
function firstNumber(s) { if (!s) return null; const m = s.match(/[\d,]+(\.\d+)?/); return m ? parseFloat(m[0].replace(/,/g, '')) : null; }

let auditMatched = 0;
const rows = raw.map(t => {
  const facts = auditByFold.get(fold(t.name));
  if (facts) auditMatched++;
  const announced = facts && parseDateBy(facts['Announcement']);
  let groundbreaking = facts && parseDateBy(facts['Groundbreaking and Site Dedication'] || facts['Groundbreaking'] || facts['Site Dedication'] || facts['Construction Commencement']);
  // the official site hasn't always published a groundbreaking page fact yet for a temple that broke
  // ground very recently; Wikipedia's "Under construction" table date IS a groundbreaking date, so
  // fall back to it (t.date/t.by) for under-construction rows only -- not for Announced rows, where
  // that same column is the ANNOUNCEMENT date, already captured above from the official site when
  // available, or from Wikipedia's date/by below when it is not.
  if (!groundbreaking && t.status === 'under-construction' && t.date) groundbreaking = { iso: wikiDateIso(t.date), by: t.by && t.by !== 'TBA' ? t.by : null };
  // the official site's Announcement fact is a bare date, never a "by" name; Wikipedia's Announced
  // table has the announcing authority, so take the date from whichever source has it and the name
  // from Wikipedia regardless.
  const announcedFinal = announced || (t.date ? { iso: wikiDateIso(t.date), by: null } : null);
  if (announcedFinal && t.status === 'announced' && t.by && t.by !== 'TBA') announcedFinal.by = t.by;
  const siteAcres = firstNumber((facts && facts['Site']) || t.siteAcresText);
  const floorAreaSqFt = firstNumber((facts && facts['Total Floor Area']) || t.floorAreaText);
  return [
    t.name,
    t.status,
    t.address || '',
    t.lat, t.lon,
    announcedFinal ? announcedFinal.iso : '',
    announcedFinal && announcedFinal.by ? announcedFinal.by : '',
    groundbreaking ? groundbreaking.iso : '',
    groundbreaking && groundbreaking.by ? groundbreaking.by : '',
    siteAcres != null ? siteAcres : '',
    floorAreaSqFt != null ? floorAreaSqFt : '',
    (facts && facts['Exterior Finish']) || '',
    (facts && facts['Architectural Features']) || '',
  ].join('|');
});

function wikiDateIso(d) {   // "13 December 2026" -> "2026-12-13"
  const m = d.match(/(\d{1,2})\s+(\w+)\s+(\d{4})/); if (!m) return '';
  const mon = MONTHS.indexOf(m[2].toLowerCase()); if (mon < 0) return '';
  return m[3] + '-' + String(mon + 1).padStart(2, '0') + '-' + String(parseInt(m[1], 10)).padStart(2, '0');
}

fs.writeFileSync(path.join(__dirname, 'undedicated.txt'), rows.join('\n') + '\n', 'utf8');
console.log('Wrote undedicated.txt:', rows.length, 'rows. Matched to an official-site page:', auditMatched + '/' + raw.length);
const fields = ['status', 'address', 'lat', 'lon', 'announced', 'announcedBy', 'groundbreaking', 'groundbrokenBy', 'siteAcres', 'floorAreaSqFt', 'exteriorFinish', 'architecturalFeatures'];
const counts = fields.map(() => 0);
rows.forEach(r => { const parts = r.split('|').slice(1); parts.forEach((p, i) => { if (p !== '') counts[i]++; }); });
fields.forEach((f, i) => console.log(' ', counts[i] + '/' + rows.length, f));
