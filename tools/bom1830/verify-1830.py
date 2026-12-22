"""
Mechanically verifies packs/bom/1830.json's verse-mapped "books" text against the raw
fetched 1830 source (bom1830_raw.json): for each book, concatenate all verses in
chapter-then-verse order and diff that word sequence against the full raw chapter text
(also concatenated in chapter order), word-for-word including punctuation. Reports any
mismatch not explained by a known, deliberate exclusion (a dropped chapter "argument",
the trailing "THE END." colophon, or one of align-1830.py's three hand-fixed verses).

This catches duplicated, dropped, or altered (including punctuation-altered) words across
the WHOLE text without needing to re-fetch anything -- the raw fetch already IS the
Wikisource source text, word for word.
"""
import json, re, difflib, io, sys, os

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))

BOM_BOOKS = [
    ('1-ne', '1 Nephi', 22), ('2-ne', '2 Nephi', 33), ('jacob', 'Jacob', 7),
    ('enos', 'Enos', 1), ('jarom', 'Jarom', 1), ('omni', 'Omni', 1),
    ('w-of-m', 'Words of Mormon', 1), ('mosiah', 'Mosiah', 29), ('alma', 'Alma', 63),
    ('helaman', 'Helaman', 16), ('3-ne', '3 Nephi', 30), ('4-ne', '4 Nephi', 1),
    ('mormon', 'Mormon', 9), ('ether', 'Ether', 15), ('moroni', 'Moroni', 10),
]

WORD_RE = re.compile(r'\S+')

def words(text):
    text = text.replace('\u2014', ' ')
    return WORD_RE.findall(text)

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

with open(os.path.join(HERE, 'bom1830_raw.json'), encoding='utf-8') as f:
    raw1830 = json.load(f)

with open(os.path.join(HERE, '..', '..', 'packs', 'bom', '1830.json'), encoding='utf-8') as f:
    pack = json.load(f)

for book_id, book_label, nch in BOM_BOOKS:
    book_1830 = raw1830.get(book_label, {})
    chapters_sorted = sorted(book_1830.keys(), key=roman_sort_key)
    old_words = []
    for rch in chapters_sorted:
        old_words.extend(words(book_1830[rch]))

    verses = pack['books'].get(book_id, {})
    chs_sorted = sorted(verses.keys(), key=int)
    aligned_words = []
    for ch in chs_sorted:
        vns = sorted(verses[ch].keys(), key=int)
        for vn in vns:
            aligned_words.extend(words(verses[ch][vn]))

    sm = difflib.SequenceMatcher(None, aligned_words, old_words, autojunk=False)
    opcodes = sm.get_opcodes()
    report = []
    for tag, i1, i2, j1, j2 in opcodes:
        if tag == 'equal':
            continue
        a_span = ' '.join(aligned_words[i1:i2])
        b_span = ' '.join(old_words[j1:j2])
        report.append((tag, i1, i2, j1, j2, a_span[:100], b_span[:100]))

    if report:
        print(f'=== {book_id} ({book_label}): {len(report)} diff blocks ===')
        for tag, i1, i2, j1, j2, a_span, b_span in report:
            print(f'  [{tag}] aligned[{i1}:{i2}]={a_span!r}  vs  raw[{j1}:{j2}]={b_span!r}')
        print()
