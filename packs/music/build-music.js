// Builds packs/music/music-index.json -- the metadata-only "Index of Songs" / collection-list
// pack for Aletheia's Music section (Other -> Music -> LDS Music/Latin Hymnody... -> subpages).
// Phase 1 of the plan: no page images or song-level data yet (those come per-collection, once
// the user supplies each hymnbook/songbook's scan) -- this pack carries only each collection's
// own metadata, so the 6 subpages can list and navigate before any scans are ingested.
// Source: the user's own compiled research spreadsheet, converted to source .txt files by
// music-source/xlsx-to-txt.py (facts only, not copied prose from any site).
// Run from this directory: node build-music.js
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

const SRC = path.join(__dirname, 'music-source');
const read = name => fs.readFileSync(path.join(SRC, name), 'utf8').split('\n').map(l => l.trim()).filter(Boolean);

const ENGLISH = read('english.txt');
const GUIDE_LANGUAGES = read('guide-languages.txt');
const OTHER_LANGUAGES = read('other-languages.txt');

// An original essay (never copied from any source -- see music-source/history-essay.txt),
// split into its paragraphs and its trailing "Sources:" citation line.
const HISTORY_RAW = fs.readFileSync(path.join(SRC, 'history-essay.txt'), 'utf8').trim();
const [HISTORY_BODY, HISTORY_SOURCES] = (() => {
  const i = HISTORY_RAW.indexOf('Sources:');
  return [HISTORY_RAW.slice(0, i).trim(), HISTORY_RAW.slice(i + 'Sources:'.length).trim()];
})();
const historyParagraphs = HISTORY_BODY.split(/\n\s*\n/).map(p => p.trim()).filter(Boolean);

// Category (as compiled in the spreadsheet) -> which of the 6 subpages a collection belongs to.
// "Other LDS movement" always goes to subpage 5, regardless of which sheet/language it came from.
function subpageOf(category) {
  if (category === 'Other LDS movement') return 'other-movement';
  if (category === 'English hymnbook') return 'lds-hymnbooks';
  if (category === "English children's songbook" || category === 'English auxiliary / other') return 'other-lds';
  if (category.startsWith('Non-English')) return 'non-english';
  return 'other-lds';
}

function slugify(s) {
  return s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase()
    .replace(/[‘’ʼ']/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
}

// Sheet-music scope policy: only the main LDS church's own hymnody is worth digitizing, and
// only where it's either in English (readable/usable regardless of date) or old enough
// (pre-1927, the year the Church standardized on one English hymnal) that no later English
// reprint already covers the same songs. "Other LDS movement" (RLDS/Community of Christ,
// fundamentalist groups, etc.) is never in scope, regardless of language or date.
function sheetEligible(category, language, year) {
  if (category === 'Other LDS movement') return false;
  if (language === 'English') return true;
  const y = parseInt(year, 10);
  return Number.isFinite(y) && y < 1927;
}

let seq = 0;
function parseRows(lines, sheetLabel) {
  return lines.map(line => {
    const [category, year, title, language, status, notes, source] = line.split('|');
    seq += 1;
    return {
      id: String(seq).padStart(3, '0') + '-' + slugify(title).slice(0, 60),
      category,
      subpage: subpageOf(category),
      year: year || null,
      title,
      language: language || null,
      status: status || null,
      notes: notes || null,
      source,
      sheet: sheetLabel,
      // true once music-source/ingest-collection.py has produced this collection's own pack
      // (packs/music/<id>.json); see that script for the ingestion pipeline.
      hasPack: fs.existsSync(path.join(__dirname, String(seq).padStart(3, '0') + '-' + slugify(title).slice(0, 60) + '.json')),
      // whether this collection is in scope for sheet-music digitization at all (see sheetEligible above)
      sheetEligible: sheetEligible(category, language, year),
    };
  });
}

const collections = [
  ...parseRows(ENGLISH, 'English'),
  ...parseRows(GUIDE_LANGUAGES, 'Guide languages'),
  ...parseRows(OTHER_LANGUAGES, 'Other languages'),
];

const bySubpage = {};
collections.forEach(c => { bySubpage[c.subpage] = (bySubpage[c.subpage] || 0) + 1; });

const pack = {
  v: 1,
  source: 'Compiled from the user’s own research: the Church History Library’s Hymns Research Guide (history.churchofjesuschrist.org), the 1985 Ensign article "Latter-day Saint Hymnbooks, Then and Now", Wikipedia, HymnWiki, Hymnary.org and SingPraises.net (singpraises.net), with the underlying list facts cross-checked by the user. Facts only -- not copied prose from any source.',
  collections,
  history: { paragraphs: historyParagraphs, sources: HISTORY_SOURCES },
};
const outPath = path.join(__dirname, 'music-index.json');
const json = JSON.stringify(pack);
fs.writeFileSync(outPath, json, 'utf8');
const bytes = Buffer.byteLength(json, 'utf8');
const sha256 = crypto.createHash('sha256').update(json, 'utf8').digest('hex');
console.log('Wrote', outPath, bytes, 'bytes, sha256', sha256);
console.log('Collections:', collections.length);
Object.entries(bySubpage).forEach(([k, v]) => console.log(' ', k + ':', v));

// Update manifest.json: replace any existing 'music-index' entry, or append
const manifestPath = path.join(__dirname, '..', 'manifest.json');
const manifest = JSON.parse(fs.readFileSync(manifestPath, 'utf8'));
const entry = {
  id: 'music-index',
  kind: 'music-index',
  name: 'Index of Songs (Music collection list)',
  year: '',
  license: 'Compiled from the Church History Library’s Hymns Research Guide, the 1985 Ensign article "Latter-day Saint Hymnbooks, Then and Now", Wikipedia, HymnWiki, Hymnary.org and SingPraises.net. Facts only.',
  file: 'music/music-index.json',
  bytes,
  sha256,
};
const idx = manifest.packs.findIndex(p => p.id === 'music-index');
if (idx >= 0) manifest.packs[idx] = entry; else manifest.packs.push(entry);
const lines = manifest.packs.map(p => '  ' + JSON.stringify(p));
fs.writeFileSync(manifestPath, '{\n"version": ' + manifest.version + ',\n"packs": [\n' + lines.join(',\n') + '\n]\n}\n', 'utf8');
console.log('manifest.json updated,', manifest.packs.length, 'total packs');
