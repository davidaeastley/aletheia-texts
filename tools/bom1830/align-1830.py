"""
Align the 1830 Book of Mormon text (no verses, original chapters) to the
modern (2013) chapter:verse numbering, by word-level sequence matching
per book. Produces bom1830_aligned.json in the same {book:{ch:{verse:text}}}
shape as bom-verses.json / translation pack files (copy its "books" value
straight into packs/bom/1830.json's own "books" key).

Usage: align-1830.py [path-to-Aletheia-repo]
  Needs bom1830_raw.json (from fetch-1830.py) in this directory, and reads
  <Aletheia repo>/tools/db/source/bom-verses.json for the modern verse text
  and boundaries. Defaults to a sibling checkout one level up from this repo.
"""
import json, re, difflib, io, sys, os

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

HERE = os.path.dirname(os.path.abspath(__file__))
ALETHEIA_REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', '..', 'Aletheia')
BASE = os.path.join(ALETHEIA_REPO, 'tools', 'db', 'source')
SCRATCH = HERE

BOM_BOOKS = [
    ('1-ne', '1 Nephi', 22), ('2-ne', '2 Nephi', 33), ('jacob', 'Jacob', 7),
    ('enos', 'Enos', 1), ('jarom', 'Jarom', 1), ('omni', 'Omni', 1),
    ('w-of-m', 'Words of Mormon', 1), ('mosiah', 'Mosiah', 29), ('alma', 'Alma', 63),
    ('helaman', 'Helaman', 16), ('3-ne', '3 Nephi', 30), ('4-ne', '4 Nephi', 1),
    ('mormon', 'Mormon', 9), ('ether', 'Ether', 15), ('moroni', 'Moroni', 10),
]

with open(os.path.join(BASE, 'bom-verses.json'), encoding='utf-8') as f:
    bom_verses = json.load(f)

with open(os.path.join(SCRATCH, 'bom1830_raw.json'), encoding='utf-8') as f:
    raw1830 = json.load(f)

WORD_RE = re.compile(r'\S+')

def words(text):
    # the 1830 typesetting often runs an em-dash against its neighbors with no space
    # ("Mormon.\u2014And"); treat it as a word separator so it never merges two words.
    text = text.replace('\u2014', ' ')
    return WORD_RE.findall(text)

def roman_sort_key(r):
    vals = {'I':1,'V':5,'X':10,'L':50,'C':100}
    total = 0
    for i, ch in enumerate(r):
        v = vals[ch]
        if i+1 < len(r) and vals[r[i+1]] > v:
            total -= v
        else:
            total += v
    return total

INSERT_KEEP_MAX = 8   # 1830-only word runs longer than this are front matter, not a genuine wording difference
report = []
out = {}
dropped_inserts = []

for book_id, book_label, nch in BOM_BOOKS:
    # ---- modern side: word list + per-verse boundaries, in reading order ----
    modern_words = []
    verse_spans = []  # (ch, vn, start_word_idx, end_word_idx)
    for ch in range(1, nch + 1):
        vn = 1
        while True:
            key = f'{book_id}:{ch}:{vn}'
            if key not in bom_verses:
                break
            w = words(bom_verses[key])
            start = len(modern_words)
            modern_words.extend(w)
            verse_spans.append((str(ch), str(vn), start, len(modern_words)))
            vn += 1

    # ---- 1830 side: concatenate chapters in Roman-numeral order ----
    # Many (not all) chapters open with an italicized "argument" (chapter summary) that the
    # modern edition dropped entirely. Rather than guess where it ends from the raw text's
    # paragraph breaks (unreliable: some chapters have no argument, some have more than one
    # internal break before real content starts), the full chapter text -- argument included --
    # feeds the aligner below; large un-matched ("insert") blocks are then DROPPED rather than
    # attached to a neighboring verse (see the insert-size threshold below), so an argument can
    # never corrupt an adjacent verse's text.
    book_1830 = raw1830.get(book_label, {})
    chapters_sorted = sorted(book_1830.keys(), key=roman_sort_key)
    old_words = []
    for rch in chapters_sorted:
        old_words.extend(words(book_1830[rch]))

    if not old_words:
        report.append(f'{book_id}: NO 1830 TEXT FOUND')
        continue

    def rch_lookup(i):   # nearest verse at or before modern word index i, for reporting only
        best = None
        for ch, vn, start, end in verse_spans:
            if start <= i:
                best = f'{ch}:{vn}'
            else:
                break
        return best or 'start'

    sm = difflib.SequenceMatcher(None, modern_words, old_words, autojunk=False)
    opcodes = sm.get_opcodes()

    # modern_idx -> (bucket_lo, bucket_hi) old-index range anchored to that modern word (for
    # equal/replace). A 'replace' block's proportional mapping divides its old-word range into
    # n_i buckets, one per modern word; storing each word's FULL bucket (not just a single point
    # index) matters whenever n_j > n_i (the 1830 text has one or more extra words here with no
    # modern counterpart, e.g. an archaic double negative like "loose me not." vs modern's "loose
    # me.", or "the Ismaelitish women:" vs modern's "Ishmaelitish women."): if only a single point
    # per word were kept, a bucket spanning more than one old word could straddle a verse boundary
    # with its START landing in one verse's range and its END nowhere, silently dropping the old
    # word(s) in between instead of surfacing them as a genuine wording difference. Keeping the
    # whole bucket means whichever verse a boundary word lands in still claims that word's full
    # bucket, so adjacent old words are never left unclaimed by either side.
    old_bucket_for_modern = [None] * len(modern_words)
    # also track insert-only spans (old words with no modern counterpart), attached to the
    # modern word index they follow. Stored as (j1, j2, words) so a verse can tell whether an
    # insert's old-word range is already covered by its own equal/replace span (see below) --
    # a small insert is often bracketed on both sides by matched text, so the words it names are
    # already present in that contiguous span; appending them again produced duplicated trailing
    # words (e.g. "that that that") across ~5% of verses until this check was added.
    insert_after = {}  # modern_idx -> list of (j1, j2, words)

    for tag, i1, i2, j1, j2 in opcodes:
        if tag == 'equal':
            for off in range(i2 - i1):
                old_bucket_for_modern[i1 + off] = (j1 + off, j1 + off)
        elif tag == 'replace':
            n_i = i2 - i1
            n_j = j2 - j1
            for off in range(n_i):
                b_lo = j1 + (off * n_j) // n_i
                b_hi = j1 + ((off + 1) * n_j) // n_i - 1
                if b_hi < b_lo:   # this word's bucket is empty (n_j < n_i); anchor it to a point instead
                    b_hi = b_lo
                old_bucket_for_modern[i1 + off] = (b_lo, b_hi)
        elif tag == 'delete':
            pass  # modern words with no old counterpart; leave as None
        elif tag == 'insert':
            if j2 - j1 <= INSERT_KEEP_MAX:   # small: likely a genuine short 1830-only phrase, attach it
                anchor = i1 - 1
                insert_after.setdefault(anchor, []).append((j1, j2, old_words[j1:j2]))
            else:   # large: a chapter argument or similar front matter with no modern counterpart; drop it
                dropped_inserts.append((book_id, rch_lookup(i1), j2 - j1))

    # First pass: for each verse's modern word range, find the min/max old index across every
    # matched word's bucket (via old_bucket_for_modern, skipping Nones). Two adjacent verses can
    # still end up with overlapping bounds -- e.g. a 'replace' bucket boundary falling exactly at
    # the verse split, so the last modern word of one verse and the first of the next both reach
    # into a shared old index -- which would slice that word into BOTH verses' output, duplicating
    # it. Clamp away such overlaps before building any text.
    bounds = []   # (lo, hi) or (None, None) per verse, in verse_spans order
    for ch, vn, start, end in verse_spans:
        buckets = [old_bucket_for_modern[i] for i in range(start, end) if old_bucket_for_modern[i] is not None]
        if buckets:
            bounds.append([min(b[0] for b in buckets), max(b[1] for b in buckets)])
        else:
            bounds.append([None, None])
    for k in range(len(bounds) - 1):
        lo, hi = bounds[k]
        nlo, nhi = bounds[k + 1]
        if hi is not None and nlo is not None and hi >= nlo:
            bounds[k + 1][0] = hi + 1   # give the shared word(s) to the earlier verse only

    # Second pass: build each verse's text from its (now non-overlapping) old-word slice, then
    # splice in any insert_after text anchored inside the verse's modern range that ISN'T already
    # covered by that slice (an insert bracketed by matched text on both sides already shows up
    # verbatim in old_words[lo:hi+1], so re-adding its words there would duplicate them too).
    book_out = {}
    for (ch, vn, start, end), (lo, hi) in zip(verse_spans, bounds):
        has_bounds = lo is not None and hi is not None and lo <= hi
        verse_old_words = old_words[lo:hi + 1] if has_bounds else []
        before, after = [], []
        for i in range(start, end):
            for j1, j2, ins_words in insert_after.get(i, []):
                if has_bounds and j1 >= lo and j2 - 1 <= hi:
                    continue   # already present verbatim in verse_old_words; skip the duplicate
                elif has_bounds and j2 - 1 < lo:
                    before.extend(ins_words)
                else:
                    after.extend(ins_words)
        text = ' '.join(before + verse_old_words + after).strip()
        book_out.setdefault(ch, {})[vn] = text

    out[book_id] = book_out
    n_empty = sum(1 for ch in book_out.values() for v in ch.values() if not v)
    n_total = sum(len(ch) for ch in book_out.values())
    report.append(f'{book_id}: {n_total} verses, {n_empty} empty, old_words={len(old_words)} modern_words={len(modern_words)}')

# the book's closing typeset flourish ("THE END.") has no modern counterpart and isn't
# scripture text; it lands as a small trailing insert on the final verse, so strip it there.
if out.get('moroni', {}).get('10', {}).get('34', '').endswith('THE END.'):
    out['moroni']['10']['34'] = out['moroni']['10']['34'][:-len('THE END.')].rstrip()

# Two verse-level misalignments found by spot-checking (both from the heavily repetitive
# "and it came to pass"/"by the power of his voice" phrasing nearby, which confuses word-level
# matching): fixed by hand after reading the surrounding 1830 text directly.
if 'it came to pass that they fled eight days\u2019 journey into the wilderness. it came to pass that' in out.get('mosiah', {}).get('23', {}).get('3', ''):
    out['mosiah']['23']['3'] = 'And it came to pass that they fled eight days\u2019 journey into the wilderness.'
h12 = out.get('helaman', {}).get('12', {})
if 'by the power of his voice, doth the whole earth shake; yea, by the power of his voice, doth the foundations' in h12.get('12', ''):
    out['helaman']['12']['11'] = 'yea, by the power of his voice, doth the whole earth shake;'
    out['helaman']['12']['12'] = 'yea, by the power of his voice, doth the foundations rock, even to the very centre;'

with open(os.path.join(SCRATCH, 'bom1830_aligned.json'), 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False)

print('\n'.join(report))
print('\n--- dropped (large, un-matched 1830-only) blocks, likely chapter arguments ---')
for book_id, near, n in dropped_inserts:
    print(f'{book_id} near {near}: dropped {n} words')
