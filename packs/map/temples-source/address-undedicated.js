// Builds a "City, State, Country" address string (matching dedicated.txt's own style) for all 154
// undedicated temples, via OpenStreetMap Nominatim reverse geocoding on each temple's own coordinates
// (Wikidata-sourced where Wikipedia had a map link, our own forward-geocode otherwise -- see
// extract-undedicated.js / geocode-undedicated.js). One request per second per Nominatim's usage policy.
// Run from this directory: node address-undedicated.js
const fs = require('fs');
const path = require('path');
const data = JSON.parse(fs.readFileSync(path.join(__dirname, 'undedicated-raw.json'), 'utf8'));
const UA = 'AletheiaAppResearch/1.0 (github.com/davidaeastley/Aletheia; non-commercial temple-location lookup, one-time, rate-limited)';
function sleep(ms) { return new Promise(r => setTimeout(r, ms)); }

function addressOf(a) {
  const city = a.city || a.town || a.village || a.municipality || a.county || a.state_district || '';
  const state = a.state || a.region || '';
  const country = a.country || '';
  const parts = [city, state, country].filter(Boolean);
  // drop a redundant state when it duplicates the city (small countries/city-states)
  return [...new Set(parts)].join(', ');
}

(async () => {
  for (const t of data) {
    if (t.lat == null) continue;
    const url = 'https://nominatim.openstreetmap.org/reverse?format=jsonv2&addressdetails=1&accept-language=en&lat=' + t.lat + '&lon=' + t.lon;
    try {
      const res = await fetch(url, { headers: { 'User-Agent': UA } });
      const j = await res.json();
      t.address = j.address ? addressOf(j.address) : null;
    } catch (e) { t.address = null; t.addressFailed = e.message; }
    await sleep(1100);
  }
  fs.writeFileSync(path.join(__dirname, 'undedicated-raw.json'), JSON.stringify(data, null, 1), 'utf8');
  const noAddr = data.filter(t => !t.address);
  console.log('No address resolved (' + noAddr.length + '):', noAddr.map(t => t.name).join('; ') || '(none)');
})();
