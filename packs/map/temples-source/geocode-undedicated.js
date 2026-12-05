// Geocodes the ~46 undedicated temples that Wikipedia's table has no coordinates for yet (usually
// because no precise site has been publicly identified -- a country- or city-level marker is the best
// available location in that case). Uses OpenStreetMap Nominatim's public search API, one request per
// second per its usage policy, with a descriptive User-Agent identifying this app and contact.
// Run from this directory: node geocode-undedicated.js
const fs = require('fs');
const path = require('path');
const data = JSON.parse(fs.readFileSync(path.join(__dirname, 'undedicated-raw.json'), 'utf8'));
const UA = 'AletheiaAppResearch/1.0 (github.com/davidaeastley/Aletheia; non-commercial temple-location lookup, one-time, rate-limited)';
function sleep(ms) { return new Promise(r => setTimeout(r, ms)); }

(async () => {
  for (const t of data) {
    if (t.lat != null) continue;
    const q = t.name.replace(/\s*Temple\s*$/, '').trim();
    const url = 'https://nominatim.openstreetmap.org/search?format=json&limit=1&q=' + encodeURIComponent(q);
    try {
      const res = await fetch(url, { headers: { 'User-Agent': UA } });
      const arr = await res.json();
      if (arr && arr[0]) { t.lat = parseFloat(arr[0].lat); t.lon = parseFloat(arr[0].lon); t.geocoded = true; t.geocodeQuery = q; }
      else { t.geocodeFailed = q; }
    } catch (e) { t.geocodeFailed = q + ' (' + e.message + ')'; }
    await sleep(1100);
  }
  fs.writeFileSync(path.join(__dirname, 'undedicated-raw.json'), JSON.stringify(data, null, 1), 'utf8');
  const stillMissing = data.filter(t => t.lat == null);
  console.log('Still missing coordinates (' + stillMissing.length + '):', stillMissing.map(t => t.name).join('; ') || '(none)');
})();
