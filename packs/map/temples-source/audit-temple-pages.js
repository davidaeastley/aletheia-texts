// Audits every temple page on churchofjesuschristtemples.org: extracts every "<h4 class=label>Key:</h4>Value"
// fact pair (the same block scrape-heights.js reads Height from), so we can check whether our data model
// (dedicated.txt + dimensions.txt + elevations.txt + heights.txt) is missing anything the site actually publishes.
// Run from this directory: node audit-temple-pages.js
const fs = require('fs');
const path = require('path');

const urls = fs.readFileSync(path.join(__dirname, 'temple-urls.txt'), 'utf8').split('\n').map(l => l.trim()).filter(Boolean);
const UA = 'Mozilla/5.0 (compatible; AletheiaAppResearch/1.0; contact: github.com/davidaeastley/Aletheia)';
function sleep(ms) { return new Promise(r => setTimeout(r, ms)); }

(async () => {
  const perTemple = {};
  const labelCount = new Map();
  const failed = [];
  for (let i = 0; i < urls.length; i++) {
    const rel = urls[i];
    const url = 'https://churchofjesuschristtemples.org' + rel;
    try {
      const res = await fetch(url, { headers: { 'User-Agent': UA } });
      const html = await res.text();
      const titleM = html.match(/<title>([^<]*)\s*\|\s*ChurchofJesusChristTemples\.org<\/title>/i);
      const name = titleM ? titleM[1].trim() : rel;
      const facts = {};
      // Value may contain markup (e.g. a link to the dedicatory prayer, "<a href=...>7 August 2005</a> by Gordon B. Hinckley"),
      // so take everything up to the next <br> or the next label, not just a run of non-tag text.
      const re = /<h4 class="label">([^<:]+):&nbsp;?\s*<\/h4>\s*([\s\S]*?)(?:<br\s*\/?>|(?=<h4 class="label">)|$)/g;
      let m;
      while ((m = re.exec(html))) {
        const label = m[1].trim();
        let value = m[2].replace(/<[^>]+>/g, ' ').replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&').replace(/\s+/g, ' ').trim();
        facts[label] = value;
        labelCount.set(label, (labelCount.get(label) || 0) + 1);
      }
      perTemple[name] = facts;
    } catch (e) {
      failed.push(rel + ' (' + e.message + ')');
    }
    if (i % 30 === 0) console.log(i + '/' + urls.length);
    await sleep(300);
  }
  fs.writeFileSync(path.join(__dirname, 'audit-facts.json'), JSON.stringify(perTemple), 'utf8');
  console.log('\nLabel frequency across', Object.keys(perTemple).length, 'pages:');
  [...labelCount.entries()].sort((a, b) => b[1] - a[1]).forEach(([k, v]) => console.log(' ', v, k));
  console.log('\nFailed (' + failed.length + '):', failed.join('; ') || '(none)');
})();
