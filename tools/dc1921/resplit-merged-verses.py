"""
Fixes the 31 sections where the 1921 D&C cross-check (built from two OCR scans)
collapsed 2+ verses into one dict entry because neither scan's OCR rendered a
detectable verse-number marker at that exact spot. Since 1921's wording matches
the modern D&C's wording essentially word-for-word in every non-pseudonym
section (confirmed during the original build), this re-splits each affected
section's full word stream using the MODERN text's verse boundaries as a guide
-- the same word-alignment technique used to map the 1830 Book of Mormon's
unversed chapters onto today's verse numbers (difflib.SequenceMatcher), just
applied here to recover a few missed internal boundaries rather than to build
an entire verse structure from scratch.

Sections 104 and 107 (pseudonym "United Order" sections, pre-1981 code names)
are included too: the alignment only ever uses the MODERN text to find verse
BOUNDARIES (word positions), never to supply content, so a code name simply
shows up as a 'replace' block like any other wording difference and the 1921
scan's own words are still what end up in the output.
"""
import json, re, difflib, io, sys, os

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
SCRATCH = r'C:\Users\david\AppData\Local\Temp\claude\b225e56ef44ab573\2c237d6b-e41e-4a65-8ab1-f77fd4459e51\scratchpad\dc1921'
ALETHEIA = r'C:\Users\david\AndroidStudioProjects\Aletheia'

SKIP_SECTIONS = set()

with open(os.path.join(SCRATCH, 'dc1921_verses.json'), encoding='utf-8') as f:
    dc1921 = json.load(f)
with open(os.path.join(ALETHEIA, 'tools', 'db', 'source', 'dc.json'), encoding='utf-8') as f:
    modern = json.load(f)

WORD_RE = re.compile(r'\S+')
def words(text):
    return WORD_RE.findall(text)

def modern_section_verses(sec):
    out = {}
    vn = 1
    while f'sec{sec}:{vn}' in modern:
        out[str(vn)] = modern[f'sec{sec}:{vn}']
        vn += 1
    return out

fixed_sections = {}
for sec, verses_1921 in dc1921.items():
    mverses = modern_section_verses(sec)
    if not mverses or len(verses_1921) == len(mverses) or sec in SKIP_SECTIONS:
        continue  # nothing to fix, or no modern reference, or handled by hand

    vns_1921 = sorted(verses_1921.keys(), key=int)
    old_words = []
    for vn in vns_1921:
        old_words.extend(words(verses_1921[vn]))

    mvns = sorted(mverses.keys(), key=int)
    modern_words = []
    modern_spans = []  # (vn, start, end)
    for vn in mvns:
        start = len(modern_words)
        modern_words.extend(words(mverses[vn]))
        modern_spans.append((vn, start, len(modern_words)))

    sm = difflib.SequenceMatcher(None, modern_words, old_words, autojunk=False)
    opcodes = sm.get_opcodes()

    old_bucket_for_modern = [None] * len(modern_words)
    for tag, i1, i2, j1, j2 in opcodes:
        if tag == 'equal':
            for off in range(i2 - i1):
                old_bucket_for_modern[i1 + off] = (j1 + off, j1 + off)
        elif tag == 'replace':
            n_i, n_j = i2 - i1, j1 and (j2 - j1) or (j2 - j1)
            n_j = j2 - j1
            for off in range(n_i):
                b_lo = j1 + (off * n_j) // n_i
                b_hi = j1 + ((off + 1) * n_j) // n_i - 1
                if b_hi < b_lo:
                    b_hi = b_lo
                old_bucket_for_modern[i1 + off] = (b_lo, b_hi)
        # delete/insert: leave as None

    bounds = []
    for vn, start, end in modern_spans:
        buckets = [old_bucket_for_modern[i] for i in range(start, end) if old_bucket_for_modern[i] is not None]
        bounds.append([min(b[0] for b in buckets), max(b[1] for b in buckets)] if buckets else [None, None])
    for k in range(len(bounds) - 1):
        lo, hi = bounds[k]
        nlo, nhi = bounds[k + 1]
        if hi is not None and nlo is not None and hi >= nlo:
            bounds[k + 1][0] = hi + 1

    new_verses = {}
    for (vn, _, _), (lo, hi) in zip(modern_spans, bounds):
        if lo is None or hi is None or lo > hi:
            new_verses[vn] = ''
        else:
            new_verses[vn] = ' '.join(old_words[lo:hi + 1]).strip()

    empties = [vn for vn, t in new_verses.items() if not t]
    fixed_sections[sec] = {'verses': new_verses, 'empties': empties, 'old_count': len(verses_1921), 'new_count': len(new_verses)}

print(f'Sections processed: {len(fixed_sections)}')
for sec, info in sorted(fixed_sections.items(), key=lambda kv: int(kv[0])):
    flag = f" EMPTIES={info['empties']}" if info['empties'] else ''
    print(f"  sec {sec}: {info['old_count']} -> {info['new_count']} verses{flag}")

# apply fixes
for sec, info in fixed_sections.items():
    if not info['empties']:
        dc1921[sec] = info['verses']
    else:
        print(f'NOT APPLIED (has empties, needs manual check): section {sec}')

with open(os.path.join(SCRATCH, 'dc1921_verses_fixed.json'), 'w', encoding='utf-8') as f:
    json.dump(dc1921, f, ensure_ascii=False)
print('\nwrote dc1921_verses_fixed.json')
