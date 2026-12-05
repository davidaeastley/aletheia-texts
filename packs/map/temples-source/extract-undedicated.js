// Parses the Parsoid HTML of Wikipedia's "List of temples of The Church of Jesus Christ of Latter-day
// Saints" (wiki-temples.html, fetched directly via curl -- not through a markdown-converting fetcher,
// since the table rows carry structured facts and, where present, exact Wikidata-style coordinates via
// a <a class="mw-kartographer-maplink" data-lat=... data-lon=...> cell that a markdown conversion drops).
// Covers every NOT-YET-DEDICATED temple: Dedication scheduled + Under construction (both -> our
// 'under-construction' status, since our 5-status model has no separate "awaiting dedication" bucket)
// and Announced (-> 'announced'). Facts only, CC BY-SA attribution as already recorded elsewhere.
// Run from this directory: node extract-undedicated.js
const fs = require('fs');
const path = require('path');
const html = fs.readFileSync(path.join(__dirname, 'wiki-temples.html'), 'utf8');

function sectionBounds(id) {
  const m = html.match(new RegExp('id="' + id + '">'));
  if (!m) throw new Error('section not found: ' + id);
  return m.index;
}
function clean(s) {
  return s.replace(/<sup[\s\S]*?<\/sup>/g, '').replace(/<[^>]+>/g, '').replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&').replace(/\s+/g, ' ').trim();
}
function parseSection(start, end, ourStatus) {
  const chunk = html.slice(start, end);
  const rows = [...chunk.matchAll(/<tr[^>]*typeof="mw:Transclusion"[\s\S]*?<\/tr>/g)];
  return rows.map(rm => {
    const row = rm[0];
    const latLon = row.match(/data-lat="(-?[\d.]+)"[\s\S]*?data-lon="(-?[\d.]+)"/);
    const cells = [...row.matchAll(/<td[^>]*>([\s\S]*?)<\/td>/g)].map(c => c[1]);
    // cells: [0]=image/map, [1]=No, [2]=name(link), [3]=status text, [4]=floor, [5]=site, [6]=date, [7]=by, [8]=editlink
    const name = clean(cells[2] || '');
    const statusText = clean(cells[3] || '').toLowerCase();
    const floor = clean(cells[4] || '');
    const site = clean(cells[5] || '');
    const date = clean(cells[6] || '');
    const by = clean(cells[7] || '');
    return {
      name,
      status: ourStatus,
      wikiStatus: statusText,
      lat: latLon ? parseFloat(latLon[1]) : null,
      lon: latLon ? parseFloat(latLon[2]) : null,
      floorAreaText: floor,
      siteAcresText: site,
      date,   // groundbreaking date for under-construction/dedication-scheduled rows, announcement date for announced rows
      by,
    };
  }).filter(r => r.name);
}

const dedScheduledStart = sectionBounds('Dedication_scheduled');
const underConstructionStart = sectionBounds('Under_construction');
const announcedStart = sectionBounds('Announced');
const underRenovationStart = sectionBounds('Under_renovation');

const dedScheduled = parseSection(dedScheduledStart, underConstructionStart, 'under-construction');
const underConstruction = parseSection(underConstructionStart, announcedStart, 'under-construction');
const announced = parseSection(announcedStart, underRenovationStart, 'announced');

console.log('Dedication scheduled:', dedScheduled.length);
console.log('Under construction:', underConstruction.length);
console.log('Announced:', announced.length);
const withCoords = [...dedScheduled, ...underConstruction, ...announced].filter(r => r.lat != null).length;
console.log('Total:', dedScheduled.length + underConstruction.length + announced.length, '-- with coordinates:', withCoords);

const all = [...dedScheduled, ...underConstruction, ...announced];
fs.writeFileSync(path.join(__dirname, 'undedicated-raw.json'), JSON.stringify(all, null, 1), 'utf8');
console.log('Wrote undedicated-raw.json');
