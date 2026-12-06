# One-off patch: adds the cross-collection song-index identifiers (id, lyricsId, tuneId --
# see ingest-collection.py) to every already-built collection pack, without re-rendering any
# page images (those are untouched; only the song objects' own fields change).
#
# Usage: python add-song-identifiers.py
# Run once after upgrading ingest-collection.py so existing packs match newly-ingested ones;
# re-running is harmless (it just overwrites the same fields).
import os
import re
import json
import hashlib
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
MUSIC_DIR = os.path.dirname(HERE)
MANIFEST_PATH = os.path.join(MUSIC_DIR, '..', 'manifest.json')


def slugify(s):
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    s = s.lower().replace("'", '').replace('’', '').replace('‘', '')
    s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')
    return s


def main():
    with open(MANIFEST_PATH, encoding='utf-8') as f:
        manifest = json.load(f)
    collection_ids = [p['id'] for p in manifest['packs'] if p['kind'] == 'music-collection']

    for cid in collection_ids:
        path = os.path.join(MUSIC_DIR, cid + '.json')
        if not os.path.exists(path):
            print(f'skip {cid}: no {path}')
            continue
        with open(path, encoding='utf-8') as f:
            pack = json.load(f)
        for s in pack.get('songs', []):
            s['id'] = cid + '#' + s['number']
            s['lyricsId'] = 'lyr-' + slugify(s['title'])
            s['tuneId'] = ('tune-' + slugify(s['tune'])) if s.get('tune') else None
        out_json = json.dumps(pack)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(out_json)
        out_bytes = len(out_json.encode('utf-8'))
        sha256 = hashlib.sha256(out_json.encode('utf-8')).hexdigest()
        idx = next(i for i, p in enumerate(manifest['packs']) if p['id'] == cid and p['kind'] == 'music-collection')
        manifest['packs'][idx]['bytes'] = out_bytes
        manifest['packs'][idx]['sha256'] = sha256
        print(f'{cid}: {len(pack.get("songs", []))} songs tagged, {out_bytes} bytes, sha256 {sha256}')

    lines = ',\n'.join('  ' + json.dumps(p) for p in manifest['packs'])
    with open(MANIFEST_PATH, 'w', encoding='utf-8') as f:
        f.write('{\n"version": ' + str(manifest['version']) + ',\n"packs": [\n' + lines + '\n]\n}\n')
    print(f'manifest.json updated, {len(manifest["packs"])} total packs')


if __name__ == '__main__':
    main()
