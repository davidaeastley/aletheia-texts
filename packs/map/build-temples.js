// Builds packs/map/temples.json (the "Interactive Map of Latter-day Temples" pack) from
// tools/temples/source/dedicated.txt (Wikipedia's dedicated-temples table, CC BY-SA, facts only)
// and tools/temples/source/coords.txt (Wikidata P625 coordinates, CC0), reusing the Leaflet
// engine and the plain-dark-map land/lake/river vectors already bundled in church-map.json.
// Run from this directory: node build-temples.js
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

const SRC = path.join(__dirname, 'temples-source');
const DEDICATED = fs.readFileSync(path.join(SRC, 'dedicated.txt'), 'utf8').split('\n').map(l => l.trim()).filter(Boolean);
const COORDS_RAW = fs.readFileSync(path.join(SRC, 'coords.txt'), 'utf8').split('\n').map(l => l.trim()).filter(Boolean);
const DIMENSIONS_RAW = fs.readFileSync(path.join(SRC, 'dimensions.txt'), 'utf8').split('\n').map(l => l.trim()).filter(Boolean);
const ELEVATIONS_RAW = fs.readFileSync(path.join(SRC, 'elevations.txt'), 'utf8').split('\n').map(l => l.trim()).filter(Boolean);
const HEIGHTS_RAW = fs.readFileSync(path.join(SRC, 'heights.txt'), 'utf8').split('\n').map(l => l.trim()).filter(Boolean);

// churchofjesuschristtemples.org has since renamed these two (the original Provo Utah Temple became
// "Provo Utah Rock Canyon Temple" once a second Provo temple was built nearby; "Gila Valley" dropped "The")
const NAME_ALIASES = { 'provo utah': 'provo utah rock canyon', 'gila valley arizona': 'the gila valley arizona' };
function fold(s) {
  const f = s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase()
    .replace(/[‘’ʼ']/g, '')   // apostrophes (Nuku'alofa)
    .replace(/\btemple\b/g, '').replace(/[^a-z0-9]+/g, ' ').trim();
  return NAME_ALIASES[f] || f;
}

const coords = new Map();
COORDS_RAW.forEach(line => {
  const [name, lat, lon] = line.split('|');
  coords.set(fold(name), { lat: parseFloat(lat), lon: parseFloat(lon) });
});

// Ordinance ("instruction") room counts: churchofjesuschristtemples.org, Temple Dimensions page (facts only, not its prose)
const dimensions = new Map();
DIMENSIONS_RAW.forEach(line => {
  const [name, instructionRooms] = line.split('|');
  dimensions.set(fold(name), { ordinanceRooms: instructionRooms === '-' ? null : parseInt(instructionRooms, 10) });
});
// Elevation above sea level: churchofjesuschristtemples.org, Temple Elevations page (facts only, not its prose)
const elevations = new Map();
ELEVATIONS_RAW.forEach(line => {
  const [name, feet] = line.split('|');
  elevations.set(fold(name), parseFloat(feet));
});
// Building height: churchofjesuschristtemples.org, each temple's own page (facts only, not its prose) --
// not published for every temple (smaller "small temple" designs often omit it); see scrape-heights.js
const heights = new Map();
HEIGHTS_RAW.forEach(line => {
  const [name, feet] = line.split('|');
  heights.set(fold(name), parseFloat(feet));
});

function slugify(name) {
  return name.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase()
    .replace(/[‘’ʼ']/g, '')
    .replace(/\./g, '').replace(/\btemple\b/g, '').trim()
    .replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
}

function statusOf(flag) {
  if (!flag) return 'dedicated';
  const f = flag.toLowerCase();
  if (f.includes('renovation') || f.includes('rededication')) return 'under-renovation';
  if (f.includes('closed') || f.includes('temporarily')) return 'temporarily-closed';
  return 'dedicated';
}

const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
function longDate(iso) {
  if (!iso) return null;
  const [y, m, d] = iso.split('-').map(Number);
  return MONTHS[m - 1] + ' ' + d + ', ' + y;
}

// An original, templated 1-2 paragraph summary built only from this record's own fields --
// never copied from any site's prose. See the plan's "Data acquisition" section.
function history(t) {
  const parts = [];
  const ord = t.number + (t.number % 10 === 1 && t.number % 100 !== 11 ? 'st' : t.number % 10 === 2 && t.number % 100 !== 12 ? 'nd' : t.number % 10 === 3 && t.number % 100 !== 13 ? 'rd' : 'th');
  let s1 = 'The ' + t.name + ' is the ' + ord + ' temple of The Church of Jesus Christ of Latter-day Saints';
  if (t.dedicated) s1 += ', dedicated on ' + longDate(t.dedicated) + (t.dedicatedBy ? ' by ' + t.dedicatedBy : '') + '.';
  else s1 += '.';
  parts.push(s1);
  const stats = [];
  if (t.siteAcres) stats.push('sits on a ' + t.siteAcres + '-acre site');
  if (t.floorAreaSqFt) stats.push('has ' + t.floorAreaSqFt.toLocaleString('en-US') + ' square feet of floor space');
  if (stats.length) parts.push('It ' + stats.join(' and ') + '.');
  if (t.status === 'under-renovation') parts.push('It is currently closed for renovation.');
  else if (t.status === 'temporarily-closed') parts.push('It is currently temporarily closed.');
  return parts.join(' ');
}

const unmatched = [], unmatchedDim = [], unmatchedElev = [];
const temples = DEDICATED.map((line, i) => {
  const [name, address, dedicated, dedicatedBy, floorArea, siteAcres, flag] = line.split('|');
  const c = coords.get(fold(name));
  if (!c) unmatched.push(name);
  const dim = dimensions.get(fold(name)); if (!dim) unmatchedDim.push(name);
  const elevFt = elevations.get(fold(name)); if (elevFt == null) unmatchedElev.push(name);
  const heightFt = heights.get(fold(name));
  return {
    slug: slugify(name),
    name,
    number: i + 1,
    status: statusOf(flag),
    lat: c ? c.lat : null,
    lon: c ? c.lon : null,
    address,
    dedicated: dedicated || null,
    dedicatedBy: dedicatedBy || null,
    siteAcres: siteAcres ? parseFloat(siteAcres) : null,
    floorAreaSqFt: floorArea ? parseInt(floorArea, 10) : null,
    heightFt: heightFt != null && !isNaN(heightFt) ? heightFt : null,
    ordinanceRooms: dim ? dim.ordinanceRooms : null,
    elevationFt: elevFt != null && !isNaN(elevFt) ? elevFt : null,
    photo: null,
  };
});
temples.forEach(t => { t.history = history(t); });

console.log('Total dedicated temples:', temples.length);
console.log('Unmatched coordinates (' + unmatched.length + '):', unmatched.join('; ') || '(none)');
console.log('Unmatched dimensions/ordinance rooms (' + unmatchedDim.length + '):', unmatchedDim.join('; ') || '(none)');
console.log('Unmatched elevations (' + unmatchedElev.length + '):', unmatchedElev.join('; ') || '(none)');
console.log('With height:', temples.filter(t => t.heightFt != null).length + '/' + temples.length + ' (not published for the rest, mostly smaller temple designs)');

// Reuse the Leaflet engine from church-map.json, but a WORLDWIDE land/lake/river dataset (unlike
// church-map.json's, which is cropped to the Bible lands + Europe) -- temples exist everywhere,
// including Asia, Australia, New Zealand and the Pacific. Plus worldwide country boundaries and
// US state/province boundaries. All Natural Earth, public domain; see build-world-land.js/build-borders.js
const churchMap = JSON.parse(fs.readFileSync(path.join(__dirname, 'church-map.json'), 'utf8'));
const worldLand = JSON.parse(fs.readFileSync(path.join(__dirname, 'world-land.json'), 'utf8'));
const borders = JSON.parse(fs.readFileSync(path.join(__dirname, 'world-borders.json'), 'utf8'));
const pack = {
  v: 1,
  source: 'Dedication facts: Wikipedia "List of temples..." (CC BY-SA). Coordinates: Wikidata (CC0). Ordinance room counts, elevation and building height: churchofjesuschristtemples.org (facts only). Base map and boundaries: Natural Earth (public domain). Map engine: Leaflet (BSD-2-Clause).',
  temples,
  land: worldLand,
  borders: borders.borders,
  usStateLines: borders.usStateLines,
  css: churchMap.css,
  js: churchMap.js,
};
const outPath = path.join(__dirname, 'temples.json');
const json = JSON.stringify(pack);
fs.writeFileSync(outPath, json, 'utf8');
const bytes = Buffer.byteLength(json, 'utf8');
const sha256 = crypto.createHash('sha256').update(json, 'utf8').digest('hex');
console.log('Wrote', outPath, bytes, 'bytes, sha256', sha256);

// Update manifest.json: replace any existing 'temples-map' entry, or append
const manifestPath = path.join(__dirname, '..', 'manifest.json');
const manifest = JSON.parse(fs.readFileSync(manifestPath, 'utf8'));
const entry = {
  id: 'temples-map',
  kind: 'temple-map',
  name: 'Interactive Map of Latter-day Temples',
  year: '',
  license: 'Dedication facts: Wikipedia, "List of temples of the Church of Jesus Christ of Latter-day Saints" (CC BY-SA 4.0). Coordinates: Wikidata (CC0). Ordinance room counts, elevation and building height: churchofjesuschristtemples.org (facts only). Base map: Natural Earth (public domain). Map engine: Leaflet (BSD-2-Clause).',
  file: 'map/temples.json',
  bytes,
  sha256,
};
const idx = manifest.packs.findIndex(p => p.id === 'temples-map');
if (idx >= 0) manifest.packs[idx] = entry; else manifest.packs.push(entry);
const lines = manifest.packs.map(p => '  ' + JSON.stringify(p));
fs.writeFileSync(manifestPath, '{\n"version": ' + manifest.version + ',\n"packs": [\n' + lines.join(',\n') + '\n]\n}\n', 'utf8');
console.log('manifest.json updated,', manifest.packs.length, 'total packs');
