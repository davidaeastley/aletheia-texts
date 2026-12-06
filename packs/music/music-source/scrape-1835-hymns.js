// One-off scrape of the Joseph Smith Papers' facsimile of the 1835 "A Collection of Sacred
// Hymns, for the Church of the Latter Day Saints" (josephsmithpapers.org -- Church History
// Department/Intellectual Reserve). Downloads every page image and extracts each page's own
// transcript ("clearText", embedded in the site's Next.js page data) so a song map (page ranges
// per hymn) can be built. The 1835 text itself is public domain; this just fetches the Church's
// own digitized facsimile of it, as the user asked.
// Run from this directory: node scrape-1835-hymns.js
const fs = require('fs');
const path = require('path');

const BASE = 'https://www.josephsmithpapers.org';
const SLUG = 'collection-of-sacred-hymns-1835';
const UA = 'Mozilla/5.0 (compatible; AletheiaAppResearch/1.0; contact: github.com/davidaeastley/Aletheia)';
const OUT_DIR = path.join(__dirname, 'scans', '1835-hymns');
fs.mkdirSync(OUT_DIR, { recursive: true });
function sleep(ms) { return new Promise(r => setTimeout(r, ms)); }

function extractNextData(html) {
  const m = html.match(/<script id="__NEXT_DATA__"[^>]*>([\s\S]*?)<\/script>/);
  if (!m) throw new Error('no __NEXT_DATA__ found');
  return JSON.parse(m[1]);
}

(async () => {
  // 1. Fetch page 1 to get the full gallery (every page's image stem + printed label)
  const firstRes = await fetch(`${BASE}/paper-summary/${SLUG}/1`, { headers: { 'User-Agent': UA } });
  const firstData = extractNextData(await firstRes.text());
  const gallery = firstData.props.pageProps.gallery;
  console.log('Gallery pages:', gallery.length);

  const pages = [];
  for (const g of gallery) {
    const idx = g.href.split('/').pop();
    const res = await fetch(`${BASE}${g.href}`, { headers: { 'User-Agent': UA } });
    const data = extractNextData(await res.text());
    const pp = data.props.pageProps;
    const clearText = (pp.summary && pp.summary.clearText) || '';
    const editorialPageNumber = pp.summary && pp.summary.editorialPageNumber;
    const text = clearText.replace(/<[^>]+>/g, '\n').replace(/\n{2,}/g, '\n').trim();
    pages.push({ idx: +idx, label: g.label, editorialPageNumber, image: g.image, text });
    console.log(idx, g.label, JSON.stringify(text.slice(0, 60)));

    // download the full-resolution page image
    const downloadUrl = BASE + '/bc-jsp/content/jsp/images' + g.image.replace('_thumb.jpg', '_download.jpg');
    const imgRes = await fetch(downloadUrl, { headers: { 'User-Agent': UA } });
    if (imgRes.ok) {
      const buf = Buffer.from(await imgRes.arrayBuffer());
      fs.writeFileSync(path.join(OUT_DIR, 'page-' + String(idx).padStart(3, '0') + '.jpg'), buf);
    } else {
      console.log('  IMAGE FAILED', downloadUrl, imgRes.status);
    }
    await sleep(300);
  }
  fs.writeFileSync(path.join(OUT_DIR, 'pages.json'), JSON.stringify(pages, null, 1), 'utf8');
  console.log('Wrote', path.join(OUT_DIR, 'pages.json'), '--', pages.length, 'pages');
})();
