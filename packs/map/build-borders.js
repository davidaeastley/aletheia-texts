// Extracts worldwide country boundary lines and US state/province boundary lines from
// Natural Earth 1:50m cultural vectors (public domain), for the Interactive Map of Latter-day
// Temples. Run from this directory: node build-borders.js <sourceDir>
// sourceDir must contain ne_50m_admin_0_boundary_lines_land.geojson and
// ne_50m_admin_1_states_provinces_lines.geojson (see https://github.com/nvkelso/natural-earth-vector).
const fs = require('fs');
const path = require('path');

const dir = process.argv[2];
if (!dir) { console.error('usage: node build-borders.js <sourceDir>'); process.exit(1); }

function round(n) { return Math.round(n * 1000) / 1000; }
function lines(file) {
  const d = JSON.parse(fs.readFileSync(file, 'utf8'));
  const out = [];
  for (const f of d.features) {
    const g = f.geometry; if (!g) continue;
    const parts = g.type === 'LineString' ? [g.coordinates] : g.type === 'MultiLineString' ? g.coordinates : [];
    for (const ln of parts) out.push(ln.map(p => [round(p[0]), round(p[1])]));
  }
  return out;
}

const borders = lines(path.join(dir, 'ne_50m_admin_0_boundary_lines_land.geojson'));

const admin1 = JSON.parse(fs.readFileSync(path.join(dir, 'ne_50m_admin_1_states_provinces_lines.geojson'), 'utf8'));
const usStateLines = [];
for (const f of admin1.features) {
  if (f.properties.ADM0_A3 !== 'USA') continue;
  const g = f.geometry; if (!g) continue;
  const parts = g.type === 'LineString' ? [g.coordinates] : g.type === 'MultiLineString' ? g.coordinates : [];
  for (const ln of parts) usStateLines.push(ln.map(p => [round(p[0]), round(p[1])]));
}

const out = { borders, usStateLines };
const outPath = path.join(__dirname, 'world-borders.json');
fs.writeFileSync(outPath, JSON.stringify(out), 'utf8');
console.log('borders', borders.length, 'usStateLines', usStateLines.length, 'bytes', fs.statSync(outPath).size);
