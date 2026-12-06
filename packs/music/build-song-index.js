// Builds packs/music/song-index.json -- a data-light, text-only cross-collection index of
// every song in every ingested collection pack (packs/music/<id>.json). No page images: just
// the identifiers ingest-collection.py / add-song-identifiers.py already stamped on each song
// entry (id, lyricsId, tuneId), grouped by "song identity" (lyricsId + tuneId) so the same
// song's appearances across different hymnbooks/songbooks collapse into one entry with an
// attestation count -- lets the app's Song Index sort/filter by name, tune, or how many books
// a song appears in.
//
// tuneId is null on every song right now (no song-map has real tune names yet), so songs only
// ever group by lyricsId for the moment; a song identity's tuneId becomes meaningful collection
// by collection as tune names are added to song-maps and re-ingested.
//
// Run from this directory: node build-song-index.js
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

const HERE = __dirname;
const MANIFEST_PATH = path.join(HERE, '..', 'manifest.json');

const manifest = JSON.parse(fs.readFileSync(MANIFEST_PATH, 'utf8'));
const collectionEntries = manifest.packs.filter(p => p.kind === 'music-collection');

const bySongIdentity = new Map();
let totalSongs = 0;

for (const entry of collectionEntries) {
  const packPath = path.join(HERE, entry.id + '.json');
  if (!fs.existsSync(packPath)) { console.warn('skip', entry.id, '(no pack file)'); continue; }
  const pack = JSON.parse(fs.readFileSync(packPath, 'utf8'));
  for (const s of (pack.songs || [])) {
    totalSongs += 1;
    const songIdentity = s.lyricsId + '::' + (s.tuneId || '');
    let group = bySongIdentity.get(songIdentity);
    if (!group) {
      group = { songIdentity, lyricsId: s.lyricsId, tuneId: s.tuneId || null, title: s.title, tune: s.tune || null, attestations: [] };
      bySongIdentity.set(songIdentity, group);
    }
    group.attestations.push({
      id: s.id,
      collectionId: entry.id,
      collectionTitle: pack.collection.title,
      year: pack.collection.year || null,
      number: s.number,
      title: s.title,
      tune: s.tune || null,
    });
  }
}

const songs = [...bySongIdentity.values()];
songs.forEach(g => g.attestations.sort((a, b) => (a.year || '9999').localeCompare(b.year || '9999')));
songs.sort((a, b) => a.title.localeCompare(b.title));

const pack = { v: 1, songs };
const outPath = path.join(HERE, 'song-index.json');
const json = JSON.stringify(pack);
fs.writeFileSync(outPath, json, 'utf8');
const bytes = Buffer.byteLength(json, 'utf8');
const sha256 = crypto.createHash('sha256').update(json, 'utf8').digest('hex');
console.log('Wrote', outPath, bytes, 'bytes, sha256', sha256);
console.log('Collections indexed:', collectionEntries.length, '/ songs:', totalSongs, '/ distinct song identities:', songs.length);

const entry = {
  id: 'song-index',
  kind: 'song-index',
  name: 'Song Index (cross-collection song list)',
  year: '',
  license: 'Derived from the user’s own song-map transcriptions of each collection’s table of contents. Facts only.',
  file: 'music/song-index.json',
  bytes,
  sha256,
};
const idx = manifest.packs.findIndex(p => p.id === 'song-index' && p.kind === 'song-index');
if (idx >= 0) manifest.packs[idx] = entry; else manifest.packs.push(entry);
const lines = manifest.packs.map(p => '  ' + JSON.stringify(p));
fs.writeFileSync(MANIFEST_PATH, '{\n"version": ' + manifest.version + ',\n"packs": [\n' + lines.join(',\n') + '\n]\n}\n', 'utf8');
console.log('manifest.json updated,', manifest.packs.length, 'total packs');
