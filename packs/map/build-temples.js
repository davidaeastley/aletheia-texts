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
const EXTRA_RAW = fs.readFileSync(path.join(SRC, 'extra-facts.txt'), 'utf8').split('\n').map(l => l.trim()).filter(Boolean);
const UNDEDICATED_RAW = fs.readFileSync(path.join(SRC, 'undedicated.txt'), 'utf8').split('\n').map(l => l.trim()).filter(Boolean);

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
// Announcement/groundbreaking/public-open-house dates, exterior finish, architectural features and
// rededication (for renovated temples): churchofjesuschristtemples.org, each temple's own page
// (facts only, not its prose) -- see temples-source/extract-extra-facts.js
const extra = new Map();
EXTRA_RAW.forEach(line => {
  const [name, announced, groundbreaking, groundbrokenBy, openHouseStart, openHouseEnd, openHouseDays, exteriorFinish, architecturalFeatures, rededicated, rededicatedBy] = line.split('|');
  extra.set(fold(name), { announced, groundbreaking, groundbrokenBy, openHouseStart, openHouseEnd, openHouseDays, exteriorFinish, architecturalFeatures, rededicated, rededicatedBy });
});

function slugify(name) {
  return name.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase()
    .replace(/[‘’ʼ']/g, '')
    .replace(/\./g, '').replace(/\btemple\b/g, '').trim()
    .replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
}

const TODAY = new Date().toISOString().slice(0, 10);
function statusOf(flag, rededicated) {
  // Wikipedia's flag is the primary signal, but it can lag behind a renovation that
  // churchofjesuschristtemples.org has already announced a future rededication date for
  // (found 2026-12-06: Anchorage Alaska Temple was mid-renovation with no Wikipedia flag yet).
  if (rededicated && rededicated > TODAY) return 'under-renovation';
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
  if (t.status === 'announced' || t.status === 'under-construction') {
    parts.push(t.announced
      ? 'The ' + t.name + ' was announced on ' + longDate(t.announced) + (t.announcedBy ? ' by ' + t.announcedBy : '') + '.'
      : 'The ' + t.name + ' has been announced.');
    if (t.groundbreaking) parts.push('Its groundbreaking took place on ' + longDate(t.groundbreaking) + (t.groundbrokenBy ? ', by ' + t.groundbrokenBy : '') + '.');
    const stats = [];
    if (t.siteAcres) stats.push('sits on a ' + t.siteAcres + '-acre site');
    if (t.floorAreaSqFt) stats.push('is planned to have ' + t.floorAreaSqFt.toLocaleString('en-US') + ' square feet of floor space');
    if (stats.length) parts.push('It ' + stats.join(' and ') + '.');
    parts.push(t.status === 'under-construction' ? 'It is currently under construction.' : 'It has not yet broken ground.');
    return parts.join(' ');
  }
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

function loadRendering(slug) {
  const p = path.join(SRC, 'renderings', slug + '.jpg');
  if (!fs.existsSync(p)) return null;
  return 'data:image/jpeg;base64,' + fs.readFileSync(p).toString('base64');
}
function loadPhoto(slug) {
  const p = path.join(SRC, 'photos', slug + '.jpg');
  if (!fs.existsSync(p)) return null;
  return 'data:image/jpeg;base64,' + fs.readFileSync(p).toString('base64');
}

const unmatched = [], unmatchedDim = [], unmatchedElev = [];
const temples = DEDICATED.map((line, i) => {
  const [name, address, dedicated, dedicatedBy, floorArea, siteAcres, flag] = line.split('|');
  const c = coords.get(fold(name));
  if (!c) unmatched.push(name);
  const dim = dimensions.get(fold(name)); if (!dim) unmatchedDim.push(name);
  const elevFt = elevations.get(fold(name)); if (elevFt == null) unmatchedElev.push(name);
  const heightFt = heights.get(fold(name));
  const ex = extra.get(fold(name)) || {};
  const slug = slugify(name);
  return {
    slug,
    name,
    number: i + 1,
    status: statusOf(flag, ex.rededicated),
    lat: c ? c.lat : null,
    lon: c ? c.lon : null,
    address,
    announced: ex.announced || null,
    groundbreaking: ex.groundbreaking || null,
    groundbrokenBy: ex.groundbrokenBy || null,
    openHouseStart: ex.openHouseStart || null,
    openHouseEnd: ex.openHouseEnd || null,
    openHouseDays: ex.openHouseDays ? parseInt(ex.openHouseDays, 10) : null,
    exteriorFinish: ex.exteriorFinish || null,
    architecturalFeatures: ex.architecturalFeatures || null,
    rededicated: ex.rededicated || null,
    rededicatedBy: ex.rededicatedBy || null,
    announcedBy: null,
    dedicated: dedicated || null,
    dedicatedBy: dedicatedBy || null,
    siteAcres: siteAcres ? parseFloat(siteAcres) : null,
    floorAreaSqFt: floorArea ? parseInt(floorArea, 10) : null,
    heightFt: heightFt != null && !isNaN(heightFt) ? heightFt : null,
    ordinanceRooms: dim ? dim.ordinanceRooms : null,
    elevationFt: elevFt != null && !isNaN(elevFt) ? elevFt : null,
    photo: loadPhoto(slug),
    rendering: null,
  };
});

// Not-yet-dedicated temples (Announced / Under Construction): Wikipedia's "List of temples" page for
// status, coordinates (Wikidata map links where present) and groundbreaking/announcement dates where the
// official site doesn't have them yet; churchofjesuschristtemples.org for the richer per-page facts;
// OpenStreetMap Nominatim for geocoding the handful with no site yet, and for every address (reverse
// geocoded uniformly for consistency) -- see extract-undedicated.js / geocode-undedicated.js /
// address-undedicated.js / extract-undedicated-facts.js. No "number" (dedication order isn't settled)
// and never a photo -- only the official architectural rendering, where the Church has published one
// (see fetch-renderings.js), clearly labelled wherever it's shown so it can't be mistaken for a photo.
const undedicatedTemples = UNDEDICATED_RAW.map(line => {
  const [name, status, address, lat, lon, announced, announcedBy, groundbreaking, groundbrokenBy, siteAcres, floorAreaSqFt, exteriorFinish, architecturalFeatures] = line.split('|');
  const slug = slugify(name);
  return {
    slug,
    name,
    number: null,
    status,
    lat: lat ? parseFloat(lat) : null,
    lon: lon ? parseFloat(lon) : null,
    address: address || null,
    announced: announced || null,
    announcedBy: announcedBy || null,
    groundbreaking: groundbreaking || null,
    groundbrokenBy: groundbrokenBy || null,
    openHouseStart: null,
    openHouseEnd: null,
    openHouseDays: null,
    exteriorFinish: exteriorFinish || null,
    architecturalFeatures: architecturalFeatures || null,
    rededicated: null,
    rededicatedBy: null,
    dedicated: null,
    dedicatedBy: null,
    siteAcres: siteAcres ? parseFloat(siteAcres) : null,
    floorAreaSqFt: floorAreaSqFt ? parseInt(floorAreaSqFt, 10) : null,
    heightFt: null,
    ordinanceRooms: null,
    elevationFt: null,
    photo: null,
    rendering: loadRendering(slug),
  };
});
temples.push(...undedicatedTemples);
temples.forEach(t => { t.history = history(t); });

const dedicatedCount = temples.filter(t => t.status === 'dedicated' || t.status === 'under-renovation' || t.status === 'temporarily-closed').length;
console.log('Dedicated temples:', dedicatedCount);
console.log('Undedicated temples:', undedicatedTemples.length, '(' + undedicatedTemples.filter(t => t.status === 'announced').length + ' announced, ' + undedicatedTemples.filter(t => t.status === 'under-construction').length + ' under construction)');
console.log('With a rendering:', undedicatedTemples.filter(t => t.rendering).length + '/' + undedicatedTemples.length);
console.log('With a photo:', temples.filter(t => t.status === 'dedicated' || t.status === 'under-renovation' || t.status === 'temporarily-closed').filter(t => t.photo).length + '/' + dedicatedCount);
console.log('Total temples in pack:', temples.length);
console.log('Unmatched coordinates (' + unmatched.length + '):', unmatched.join('; ') || '(none)');
console.log('Unmatched dimensions/ordinance rooms (' + unmatchedDim.length + '):', unmatchedDim.join('; ') || '(none)');
console.log('Unmatched elevations (' + unmatchedElev.length + '):', unmatchedElev.join('; ') || '(none)');
console.log('With height:', temples.filter(t => t.heightFt != null).length + '/' + dedicatedCount + ' dedicated temples (not published for the rest, mostly smaller temple designs)');

// Reuse the Leaflet engine from church-map.json, but a WORLDWIDE land/lake/river dataset (unlike
// church-map.json's, which is cropped to the Bible lands + Europe) -- temples exist everywhere,
// including Asia, Australia, New Zealand and the Pacific. Plus worldwide country boundaries and
// US state/province boundaries. All Natural Earth, public domain; see build-world-land.js/build-borders.js
const churchMap = JSON.parse(fs.readFileSync(path.join(__dirname, 'church-map.json'), 'utf8'));
const worldLand = JSON.parse(fs.readFileSync(path.join(__dirname, 'world-land.json'), 'utf8'));
const borders = JSON.parse(fs.readFileSync(path.join(__dirname, 'world-borders.json'), 'utf8'));
const pack = {
  v: 1,
  source: 'Dedication facts: Wikipedia "List of temples..." (CC BY-SA). Coordinates: Wikidata (CC0). Ordinance room counts, elevation, building height, announcement/groundbreaking/open-house/rededication dates, exterior finish and architectural features: churchofjesuschristtemples.org (facts only). Undedicated temples’ status, coordinates and dates: Wikipedia "List of temples..." (CC BY-SA). Geocoding and addresses: OpenStreetMap Nominatim, © OpenStreetMap contributors (ODbL). Undedicated-temple renderings and dedicated-temple photos: churchofjesuschrist.org, under its published media-use terms (a rendering is never a photo, and is always labelled as such). Base map and boundaries: Natural Earth (public domain). Map engine: Leaflet (BSD-2-Clause).',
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
  license: 'Dedication facts: Wikipedia, "List of temples of the Church of Jesus Christ of Latter-day Saints" (CC BY-SA 4.0). Coordinates: Wikidata (CC0). Ordinance room counts, elevation, building height, announcement/groundbreaking/open-house/rededication dates, exterior finish and architectural features: churchofjesuschristtemples.org (facts only). Undedicated temples’ status, coordinates and dates: Wikipedia (CC BY-SA 4.0). Geocoding and addresses: OpenStreetMap Nominatim, © OpenStreetMap contributors (ODbL). Undedicated-temple renderings and dedicated-temple photos: churchofjesuschrist.org, under its published media-use terms. Base map: Natural Earth (public domain). Map engine: Leaflet (BSD-2-Clause).',
  file: 'map/temples.json',
  bytes,
  sha256,
};
const idx = manifest.packs.findIndex(p => p.id === 'temples-map');
if (idx >= 0) manifest.packs[idx] = entry; else manifest.packs.push(entry);
const lines = manifest.packs.map(p => '  ' + JSON.stringify(p));
fs.writeFileSync(manifestPath, '{\n"version": ' + manifest.version + ',\n"packs": [\n' + lines.join(',\n') + '\n]\n}\n', 'utf8');
console.log('manifest.json updated,', manifest.packs.length, 'total packs');
