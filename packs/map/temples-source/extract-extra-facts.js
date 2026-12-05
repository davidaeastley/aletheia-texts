// Turns audit-facts.json (raw per-page scrape, see audit-temple-pages.js) into a clean source file,
// extra-facts.txt, of the fields churchofjesuschristtemples.org publishes that our pilot dataset (built
// from Wikipedia's dedicated-temples table) never captured: Announcement date, Groundbreaking date (+ who),
// Public Open House dates, Exterior Finish, Architectural Features, and Rededication (+ who, for renovated
// temples) -- facts only, never that site's own prose. Matched to dedicated.txt by the same fold()/alias
// logic build-temples.js already uses, so build-temples.js can just read this file like its other sources.
// Run from this directory: node extract-extra-facts.js
const fs = require('fs');
const path = require('path');

const audit = JSON.parse(fs.readFileSync(path.join(__dirname, 'audit-facts.json'), 'utf8'));
const dedicated = fs.readFileSync(path.join(__dirname, 'dedicated.txt'), 'utf8').split('\n').map(l => l.trim()).filter(Boolean);

const NAME_ALIASES = { 'provo utah': 'provo utah rock canyon', 'gila valley arizona': 'the gila valley arizona' };
function fold(s) {
  const f = s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase()
    .replace(/[‘’ʼ']/g, '')
    .replace(/\btemple\b/g, '').replace(/[^a-z0-9]+/g, ' ').trim();
  return NAME_ALIASES[f] || f;
}
const auditByFold = new Map();
for (const [name, facts] of Object.entries(audit)) auditByFold.set(fold(name), facts);

const MONTHS = ['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december'];
// "23 February 2002 by H. Bruce Stucki" -> { iso: '2002-02-23', by: 'H. Bruce Stucki' }. Handles a
// multi-day range (rededications are sometimes dedicated room-by-room over several days) by keeping
// the LAST day, matching how a single dedication day is recorded elsewhere in this data model.
function parseDateBy(raw) {
  if (!raw) return null;
  const m = raw.match(/(\d{1,2})(?:[–-]\d{1,2}\s+\w+)?\s+(\w+)\s+(\d{4})(?:\s+by\s+(.+))?$/i);
  if (!m) return null;
  const day = parseInt(m[1], 10), mon = MONTHS.indexOf(m[2].toLowerCase()), year = parseInt(m[3], 10);
  if (mon < 0) return null;
  const iso = year + '-' + String(mon + 1).padStart(2, '0') + '-' + String(day).padStart(2, '0');
  return { iso, by: m[4] ? m[4].trim() : null };
}
function ymd(year, monName, day) { const mon = MONTHS.indexOf(monName.toLowerCase()); if (mon < 0) return null; return year + '-' + String(mon + 1).padStart(2, '0') + '-' + String(parseInt(day, 10)).padStart(2, '0'); }
// "15 September–11 November 2023 | 57 days" -> { startIso, endIso, days: 57 }. Four shapes seen on the
// site: cross-year ("19 December 1955–18 February 1956"), cross-month same year, same-month
// ("6–15 June 1991"), and a single day with no range at all.
function parseOpenHouse(raw) {
  if (!raw) return null;
  const m = raw.match(/^(.+?)\s*\|\s*(\d+)\s*days?$/i);
  const range = m ? m[1] : raw, days = m ? parseInt(m[2], 10) : null;
  let mm, startIso, endIso;
  if ((mm = range.match(/^(\d{1,2})\s+(\w+)\s+(\d{4})[–-](\d{1,2})\s+(\w+)\s+(\d{4})$/))) {
    startIso = ymd(mm[3], mm[2], mm[1]); endIso = ymd(mm[6], mm[5], mm[4]);
  } else if ((mm = range.match(/^(\d{1,2})\s+(\w+)[–-](\d{1,2})\s+(\w+)\s+(\d{4})$/))) {
    startIso = ymd(mm[5], mm[2], mm[1]); endIso = ymd(mm[5], mm[4], mm[3]);
  } else if ((mm = range.match(/^(\d{1,2})[–-](\d{1,2})\s+(\w+)\s+(\d{4})$/))) {
    startIso = ymd(mm[4], mm[3], mm[1]); endIso = ymd(mm[4], mm[3], mm[2]);
  } else if ((mm = range.match(/^(\d{1,2})\s+(\w+)\s+(\d{4})$/))) {
    startIso = endIso = ymd(mm[3], mm[2], mm[1]);
  }
  if (!startIso && !endIso) return null;
  return { startIso, endIso: endIso || startIso, days };
}

const rows = [];
const skipped = [];
dedicated.forEach(line => {
  const [name] = line.split('|');
  const facts = auditByFold.get(fold(name));
  if (!facts) { skipped.push(name); return; }
  const announced = parseDateBy(facts['Announcement']);
  const groundbreaking = parseDateBy(facts['Groundbreaking and Site Dedication'] || facts['Groundbreaking'] || facts['Site Dedication']);
  const openHouse = parseOpenHouse(facts['Public Open House']);
  const rededicated = parseDateBy(facts['Rededication']);
  const exteriorFinish = (facts['Exterior Finish'] || '').trim();
  const architecturalFeatures = (facts['Architectural Features'] || '').trim();
  rows.push([
    name,
    announced ? announced.iso : '',
    groundbreaking ? groundbreaking.iso : '',
    groundbreaking && groundbreaking.by ? groundbreaking.by : '',
    openHouse ? openHouse.startIso : '',
    openHouse ? openHouse.endIso : '',
    openHouse && openHouse.days != null ? openHouse.days : '',
    exteriorFinish,
    architecturalFeatures,
    rededicated ? rededicated.iso : '',
    rededicated && rededicated.by ? rededicated.by : '',
  ].join('|'));
});

fs.writeFileSync(path.join(__dirname, 'extra-facts.txt'), rows.join('\n') + '\n', 'utf8');
console.log('Wrote extra-facts.txt:', rows.length, 'rows. Skipped (no audit match):', skipped.join('; ') || '(none)');

// Quick sanity report: how many of each field actually parsed to something
const fields = ['announced', 'groundbreaking', 'groundbrokenBy', 'openHouseStart', 'openHouseEnd', 'openHouseDays', 'exteriorFinish', 'architecturalFeatures', 'rededicated', 'rededicatedBy'];
const counts = fields.map(() => 0);
rows.forEach(r => { const parts = r.split('|').slice(1); parts.forEach((p, i) => { if (p) counts[i]++; }); });
fields.forEach((f, i) => console.log(' ', counts[i] + '/' + rows.length, f));
