# Turns one hymnbook/songbook scan (a PDF) into its own downloadable pack,
# packs/music/<collection-id>.json, per the Music module plan's phase 4.
#
# Usage:
#   python ingest-collection.py <collection-id> <scan.pdf> [--dpi 150]
#
# <collection-id> must already exist in music-index.json's "collections" list
# (built by build-music.js from the research spreadsheet) -- run build-music.js
# first if the collection isn't there yet.
#
# Song-to-page mapping: music-source/song-maps/<collection-id>.txt, one song per
# line, pipe-delimited: number|title|tune|startPage|endPage (PDF pages, 1-indexed,
# inclusive). If that file doesn't exist yet, this script writes a stub -- one
# "song" per page, title blank -- for you to fill in and re-run against.
#
# Output pages are embedded as base64 JPEG data-URIs directly in the pack JSON,
# the same house pattern used by the Temple Map (see loadPhoto/loadRendering in
# packs/map/build-temples.js) -- no separate binary asset files are shipped.
import sys
import os
import re
import json
import hashlib
import argparse
import unicodedata

try:
    import pymupdf as fitz
except ImportError:
    import fitz  # older pymupdf installs expose the old "fitz" import name

HERE = os.path.dirname(os.path.abspath(__file__))
MUSIC_DIR = os.path.dirname(HERE)
INDEX_PATH = os.path.join(MUSIC_DIR, 'music-index.json')
MANIFEST_PATH = os.path.join(MUSIC_DIR, '..', 'manifest.json')
SONG_MAPS_DIR = os.path.join(HERE, 'song-maps')


def load_collection(collection_id):
    with open(INDEX_PATH, encoding='utf-8') as f:
        index = json.load(f)
    for c in index['collections']:
        if c['id'] == collection_id:
            return c
    raise SystemExit(f'"{collection_id}" is not in music-index.json. Run build-music.js first, '
                      f'or check the id (see each collection\'s "id" field in music-index.json).')


def write_stub_song_map(path, page_count):
    with open(path, 'w', encoding='utf-8') as f:
        for i in range(1, page_count + 1):
            f.write(f'{i}||—|{i}|{i}\n')
    print(f'Wrote a stub song map to {path} ({page_count} rows, one per page).')
    print('Fill in each row\'s title (and tune, if noted) and its real page range, '
          'then re-run this script.')


def read_song_map(path):
    songs = []
    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            number, title, tune, start, end = line.split('|')
            songs.append({
                'number': number,
                'title': title,
                'tune': tune if tune and tune != '—' else None,
                'startPage': int(start),
                'endPage': int(end),
            })
    return songs


# Matches build-music.js's own slugify, so lyricsId/tuneId slugs are consistent with collection ids.
def slugify(s):
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    s = s.lower().replace("'", '').replace('’', '').replace('‘', '')
    s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')
    return s


def render_page(doc, page_num, dpi, jpg_quality):
    page = doc[page_num - 1]
    pix = page.get_pixmap(dpi=dpi)
    return pix.tobytes('jpg', jpg_quality=jpg_quality)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('collection_id')
    ap.add_argument('scan_pdf')
    ap.add_argument('--dpi', type=int, default=150)
    ap.add_argument('--quality', type=int, default=72, help='JPEG quality for rendered pages (pymupdf default is 95, which bloats pack size with little visible gain for scanned sheet music)')
    args = ap.parse_args()

    collection = load_collection(args.collection_id)
    doc = fitz.open(args.scan_pdf)
    page_count = doc.page_count
    print(f'{collection["title"]} ({args.collection_id}): {page_count} pages in {args.scan_pdf}')

    map_path = os.path.join(SONG_MAPS_DIR, args.collection_id + '.txt')
    if not os.path.exists(map_path):
        os.makedirs(SONG_MAPS_DIR, exist_ok=True)
        write_stub_song_map(map_path, page_count)
        return

    songs_in = read_song_map(map_path)
    print(f'Rendering {len(songs_in)} songs at {args.dpi} DPI...')
    songs_out = []
    page_cache = {}
    for s in songs_in:
        pages_b64 = []
        for p in range(s['startPage'], s['endPage'] + 1):
            if p not in page_cache:
                import base64
                page_cache[p] = base64.b64encode(render_page(doc, p, args.dpi, args.quality)).decode('ascii')
            pages_b64.append('data:image/jpeg;base64,' + page_cache[p])
        songs_out.append({
            # Cross-collection song index identifiers (see tools/music build-song-index.js):
            # id = this entry's own place in its book; lyricsId/tuneId = the song's identity,
            # shared with any other entry (in any collection) that turns out to be the same
            # words or the same tune. tuneId is left blank until song-maps record real tune
            # names -- none do yet, so matching for now falls back to lyricsId alone.
            'id': args.collection_id + '#' + s['number'],
            'lyricsId': 'lyr-' + slugify(s['title']),
            'tuneId': ('tune-' + slugify(s['tune'])) if s['tune'] else None,
            'number': s['number'],
            'title': s['title'],
            'tune': s['tune'],
            'pages': pages_b64,
        })

    pack = {
        'v': 1,
        'collection': {k: collection[k] for k in ('id', 'title', 'year', 'language', 'category', 'status', 'notes', 'source')},
        'songs': songs_out,
    }
    out_path = os.path.join(MUSIC_DIR, args.collection_id + '.json')
    out_json = json.dumps(pack)
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(out_json)
    out_bytes = len(out_json.encode('utf-8'))
    sha256 = hashlib.sha256(out_json.encode('utf-8')).hexdigest()
    print(f'Wrote {out_path}: {out_bytes} bytes, sha256 {sha256}')

    with open(MANIFEST_PATH, encoding='utf-8') as f:
        manifest = json.load(f)
    entry = {
        'id': args.collection_id,
        'kind': 'music-collection',
        'name': collection['title'],
        'year': collection.get('year') or '',
        'license': 'Scanned pages: user-supplied, from the collection’s own public-domain or otherwise cleared printing. Not redistributed under any other license.',
        'file': f'music/{args.collection_id}.json',
        'bytes': out_bytes,
        'sha256': sha256,
    }
    idx = next((i for i, p in enumerate(manifest['packs']) if p['id'] == args.collection_id), None)
    if idx is not None:
        manifest['packs'][idx] = entry
    else:
        manifest['packs'].append(entry)
    lines = ',\n'.join('  ' + json.dumps(p) for p in manifest['packs'])
    with open(MANIFEST_PATH, 'w', encoding='utf-8') as f:
        f.write('{\n"version": ' + str(manifest['version']) + ',\n"packs": [\n' + lines + '\n]\n}\n')
    print(f'manifest.json updated, {len(manifest["packs"])} total packs')
    print('Re-run build-music.js to mark this collection as having a pack in music-index.json.')


if __name__ == '__main__':
    main()
