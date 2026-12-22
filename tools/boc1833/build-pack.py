"""
Builds packs/boc/1833.json from boc1833_raw.json (fetched by fetch-1833.py):
{bookId ignored; a flat chapters array}, each chapter its own original verse
numbers -- {meta, chapters: [{number, verses: {vn: text}}]}, 65 entries.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, 'boc1833_raw.json')
PACK = os.path.join(HERE, '..', '..', 'packs', 'boc', '1833.json')

with open(RAW, encoding='utf-8') as f:
    raw = json.load(f)

chapters = []
for n in range(1, 66):
    verses = raw.get(str(n), {})
    chapters.append({'number': n, 'verses': verses})

meta = {
    'id': '1833',
    'kind': 'boc',
    'name': '1833 Book of Commandments',
    'year': '1833',
    'license': 'Public-domain 1833 first edition; the transcription is from Wikisource (CC BY-SA 4.0) and this file is shared under CC BY-SA 4.0. Chapter 65 is incomplete in the original (the press was destroyed by a mob mid-printing).',
}

os.makedirs(os.path.dirname(PACK), exist_ok=True)
with open(PACK, 'w', encoding='utf-8') as f:
    json.dump({'meta': meta, 'chapters': chapters}, f, ensure_ascii=False, separators=(',', ': '))

total_verses = sum(len(c['verses']) for c in chapters)
print(f'wrote {PACK}: {len(chapters)} chapters, {total_verses} verses, {os.path.getsize(PACK)} bytes')
