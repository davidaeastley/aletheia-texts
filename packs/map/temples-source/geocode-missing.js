const fs = require('fs');
const path = require('path');
const dedicated = fs.readFileSync('dedicated.txt', 'utf8').split('\n').map(l => l.trim()).filter(Boolean);
const missing = ['Praia Cape Verde Temple','Mendoza Argentina Temple','Salvador Brazil Temple','Abidjan Ivory Coast Temple','Syracuse Utah Temple','Antofagasta Chile Temple','Farmington New Mexico Temple','Grand Junction Colorado Temple','Bahía Blanca Argentina Temple','Alabang Philippines Temple','Davao Philippines Temple','Bacolod Philippines Temple','Yorba Linda California Temple','Belo Horizonte Brazil Temple','Phnom Penh Cambodia Temple','Miraflores Guatemala City Guatemala Temple','Cody Wyoming Temple','San Luis Potosí Mexico Temple','Wichita Kansas Temple','Modesto California Temple'];
const addrByName = {};
dedicated.forEach(l => { const [name, address] = l.split('|'); addrByName[name] = address; });

(async () => {
  for (const name of missing) {
    const addr = addrByName[name];
    const q = encodeURIComponent(addr);
    const url = `https://nominatim.openstreetmap.org/search?q=${q}&format=json&limit=1`;
    try {
      const r = await fetch(url, { headers: { 'User-Agent': 'Aletheia-app-temples-map-builder/1.0 (one-time geocode, davidaeastley github)' } });
      const j = await r.json();
      if (j && j[0]) console.log(name + '|' + j[0].lat + '|' + j[0].lon);
      else console.log(name + '|NOTFOUND|' + addr);
    } catch (e) { console.log(name + '|ERROR|' + e.message); }
    await new Promise(res => setTimeout(res, 1100));
  }
})();
