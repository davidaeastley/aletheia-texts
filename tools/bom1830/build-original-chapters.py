"""
Adds the 1830 Book of Mormon's own original chapter/paragraph text (no verse
numbers) to packs/bom/1830.json, as a "chapters" key alongside align-1830.py's
verse-mapped "books" key: {bookId: [{roman, paragraphs: [...]}]}, one entry per
original chapter in reading order. Needs bom1830_raw.json (from fetch-1830.py)
in this directory.
"""
import json, re, os

HERE = os.path.dirname(os.path.abspath(__file__))
SCRATCH = HERE
PACKS = os.path.join(HERE, '..', '..', 'packs', 'bom', '1830.json')

BOOK_ID = {
    '1 Nephi': '1-ne', '2 Nephi': '2-ne', 'Jacob': 'jacob', 'Enos': 'enos', 'Jarom': 'jarom',
    'Omni': 'omni', 'Words of Mormon': 'w-of-m', 'Mosiah': 'mosiah', 'Alma': 'alma',
    'Helaman': 'helaman', '3 Nephi': '3-ne', '4 Nephi': '4-ne', 'Mormon': 'mormon',
    'Ether': 'ether', 'Moroni': 'moroni',
}

def roman_sort_key(r):
    vals = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100}
    total = 0
    for i, ch in enumerate(r):
        v = vals[ch]
        if i + 1 < len(r) and vals[r[i + 1]] > v:
            total -= v
        else:
            total += v
    return total

with open(os.path.join(SCRATCH, 'bom1830_raw.json'), encoding='utf-8') as f:
    raw = json.load(f)

chapters = {}
for label, chs in raw.items():
    book_id = BOOK_ID[label]
    ordered = sorted(chs.keys(), key=roman_sort_key)
    out = []
    for roman in ordered:
        text = chs[roman]
        paras = [re.sub(r'\s+', ' ', p).strip() for p in text.split('\n\n')]
        paras = [p for p in paras if p]
        out.append({'roman': roman, 'paragraphs': paras})
    chapters[book_id] = out

with open(PACKS, encoding='utf-8') as f:
    pack = json.load(f)
pack['chapters'] = chapters
with open(PACKS, 'w', encoding='utf-8') as f:
    json.dump(pack, f, ensure_ascii=False, separators=(',', ': '))

import os
print('wrote', os.path.getsize(PACKS), 'bytes')
print('books:', list(chapters.keys()))
print('1-ne chapters:', len(chapters['1-ne']))
