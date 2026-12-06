# Builds a real (non-stub) song map for the 1835 "Collection of Sacred Hymns"
# from its own printed index ("INDEX / To find a Hymn by the first line"),
# scraped into scans/1835-hymns/pages.json by scrape-1835-hymns.js. The index
# gives each hymn's first line and its PRINTED page number; this script
# converts printed page numbers to this scan's own page sequence (idx) via
# each page's editorialPageNumber, then infers each hymn's end page as the
# page before the next hymn's start (last hymn runs to the last body page).
import json
import re
import html

HERE = __file__.rsplit('\\', 1)[0] if '\\' in __file__ else '.'
pages = json.load(open(HERE + r'\scans\1835-hymns\pages.json', encoding='utf-8'))

# 1. printed page number (as a plain string, e.g. "42", "iii") -> scan idx
printed_to_idx = {}
for p in pages:
    pn = p['editorialPageNumber']
    if pn is None:
        continue
    pn = str(pn).strip('[]')
    if pn and pn not in printed_to_idx:
        printed_to_idx[pn] = p['idx']

# 2. collect index entries from the five INDEX pages (labels [i], ii, iii, iv, v)
index_pages = [p for p in pages if str(p.get('editorialPageNumber')).strip('[]') in ('i', 'ii', 'iii', 'iv', 'v')
               and p['idx'] > 100]
entries = []  # (title, printed_page_int)
line_re = re.compile(r'^(.*\S)\s*$')
for p in index_pages:
    lines = [l.strip() for l in p['text'].split('\n') if l.strip()]
    i = 0
    while i < len(lines) - 1:
        line = lines[i]
        nxt = lines[i + 1]
        # a letter-section header or stray artifacts: skip single uppercase letters, "Page", "."
        if len(line) <= 1 or line in ('Page', '.', 'INDEX', 'Index',
                                       'To find a Hymn by the first line.', '&nbsp;'):
            i += 1
            continue
        m = re.match(r'^(\d+)(?:\s*\[\d+\])?$', nxt)
        if m:
            title = html.unescape(line).replace('&c.', 'etc.')
            entries.append((title, int(m.group(1))))
            i += 2
        else:
            i += 1

# de-dup (a few titles appear twice across pages due to overlap in scraping)
seen = set()
uniq = []
for title, pg in entries:
    key = (title, pg)
    if key not in seen:
        seen.add(key)
        uniq.append((title, pg))

uniq.sort(key=lambda x: x[1])

# 3. body page range: body runs from the first hymn's page to the page before
# the printed index itself starts (we already know the index starts at idx 125)
body_end_idx = min(p['idx'] for p in index_pages) - 1

rows = []
for n, (title, start_pg) in enumerate(uniq):
    start_idx = printed_to_idx.get(str(start_pg))
    if start_idx is None:
        continue
    if n + 1 < len(uniq):
        next_start_pg = uniq[n + 1][1]
        next_idx = printed_to_idx.get(str(next_start_pg))
        end_idx = (next_idx - 1) if next_idx else start_idx
        if end_idx < start_idx:
            end_idx = start_idx
    else:
        end_idx = body_end_idx
    rows.append((n + 1, title, start_idx, end_idx))

out_path = HERE + r'\song-maps\001-a-collection-of-sacred-hymns-for-the-church-of-the-latter-da.txt'
with open(out_path, 'w', encoding='utf-8') as f:
    for number, title, start_idx, end_idx in rows:
        title_clean = title.replace('|', '/')
        f.write(f'{number}|{title_clean}|—|{start_idx}|{end_idx}\n')

print(f'Wrote {len(rows)} hymns to {out_path}')
for r in rows[:5]:
    print(r)
print('...')
for r in rows[-5:]:
    print(r)
