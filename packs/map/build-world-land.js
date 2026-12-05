// Extracts WORLDWIDE Natural Earth 1:50m land, lakes and rivers (public domain) for the
// Interactive Map of Latter-day Temples -- unlike tools/map/vec.cs (used for church-map.json),
// this is not cropped to the Bible lands + Europe, so Asia, Australia, New Zealand and the
// Pacific islands all render. Run from this directory: node build-world-land.js <sourceDir>
// sourceDir must contain ne_50m_land.geojson, ne_50m_lakes.geojson and
// ne_50m_rivers_lake_centerlines.geojson (see https://github.com/nvkelso/natural-earth-vector).
const fs = require('fs');
const path = require('path');

const dir = process.argv[2];
if (!dir) { console.error('usage: node build-world-land.js <sourceDir>'); process.exit(1); }

function round(n) { return Math.round(n * 1000) / 1000; }
function pt(p) { return [round(p[0]), round(p[1])]; }
function polys(file) {
  const d = JSON.parse(fs.readFileSync(file, 'utf8'));
  const out = [];
  for (const f of d.features) {
    const g = f.geometry; if (!g) continue;
    const pgs = g.type === 'Polygon' ? [g.coordinates] : g.type === 'MultiPolygon' ? g.coordinates : [];
    for (const pg of pgs) out.push(pg.map(ring => ring.map(pt)));
  }
  return out;
}
function lines(file) {
  const d = JSON.parse(fs.readFileSync(file, 'utf8'));
  const out = [];
  for (const f of d.features) {
    const g = f.geometry; if (!g) continue;
    const lns = g.type === 'LineString' ? [g.coordinates] : g.type === 'MultiLineString' ? g.coordinates : [];
    for (const ln of lns) out.push(ln.map(pt));
  }
  return out;
}

const land = polys(path.join(dir, 'ne_50m_land.geojson'));
const lakes = polys(path.join(dir, 'ne_50m_lakes.geojson'));
const rivers = lines(path.join(dir, 'ne_50m_rivers_lake_centerlines.geojson'));

const out = { land, lakes, rivers };
const outPath = path.join(__dirname, 'world-land.json');
fs.writeFileSync(outPath, JSON.stringify(out), 'utf8');
console.log('land', land.length, 'lakes', lakes.length, 'rivers', rivers.length, 'bytes', fs.statSync(outPath).size);
