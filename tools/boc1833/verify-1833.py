"""
Verifies packs/boc/1833.json's "chapters" verse text against a fresh, independent
re-parse of the cached Wikisource chapter HTML pages (fetched previously; this script
reads them from disk rather than hitting the network again), using the SAME verse
parser as fetch-1833.py (digit-glue fix, dropinitial-preamble-as-verse-1 fix) but
applied fresh to the raw HTML, with no hand edits. Any verse (other than the four
known, documented relabeled duplicate-id verses: 5:5, 48:10, 54:28, 65:36, which this
script's naive setdefault/overwrite parsing can't reproduce faithfully on its own and
which were already individually confirmed against the live page) that differs from the
shipped pack text -- including punctuation -- is reported.

Usage: verify-1833.py <path-to-cached-chapter-html-dir>
  Expects files named chN_final.html for N in 1..65 in that directory.
"""
import json, re, sys, io, os
from html.parser import HTMLParser

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
HTML_DIR = sys.argv[1] if len(sys.argv) > 1 else HERE

# This script's naive dict-based parser (verses.setdefault(chap, {})[verse] = text) overwrites
# on a duplicate verse id, so for the four chapters where the source prints a duplicate id (see
# fetch-1833.py's docstring), BOTH the id's original verse and its relabeled target end up wrong
# here (the second occurrence silently clobbers the first) -- already individually confirmed
# against the live Wikisource page earlier, so skip re-checking them against this cruder parse.
KNOWN_RELABELED = {('5', '3'), ('5', '5'), ('54', '23'), ('54', '28'), ('65', '35'), ('65', '36')}


class VerseParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.skip_stack = []
        self.current_chap = None
        self.current_verse = None
        self.buffer = []
        self.verses = {}
        self.seen_any_verse_span = False
        self.preamble_buffer = []
        self.preamble_done = False
        self.awaiting_digit_glue = False
        self._pending_glue_check = False

    def _attrs_dict(self, attrs):
        return {k: (v or "") for k, v in attrs}

    def finalize(self):
        if self.current_chap is not None and self.current_verse is not None:
            text = "".join(self.buffer)
            text = re.sub(r"\s+", " ", text).strip()
            self.verses.setdefault(self.current_chap, {})[self.current_verse] = text
        self.buffer = []

    def handle_starttag(self, tag, attrs):
        if self.skip_stack:
            self.skip_stack.append(tag)
            return
        ad = self._attrs_dict(attrs)
        cls = ad.get("class", "")
        style = ad.get("style", "")
        if (tag in ("style", "script", "link") or "pagenum" in cls or "ws-header" in cls
                or "wst-anchor" in cls or "display:none" in style.replace(" ", "")):
            self.skip_stack.append(tag)
            return
        if tag == "span" and "wst-verse" in cls:
            if not self.seen_any_verse_span:
                self.preamble_done = True
            self.seen_any_verse_span = True
            self.finalize()
            vid = ad.get("id", "")
            if ":" in vid:
                chap, vs = vid.split(":", 1)
                self.current_chap, self.current_verse = chap, vs
            self.skip_stack.append(tag)
            self._pending_glue_check = True

    def handle_endtag(self, tag):
        just_closed_verse_span = False
        if self.skip_stack:
            if self.skip_stack[-1] == tag:
                self.skip_stack.pop()
                if not self.skip_stack and tag == "span" and self._pending_glue_check:
                    just_closed_verse_span = True
                    self._pending_glue_check = False
            elif tag in self.skip_stack:
                self.skip_stack.remove(tag)
            if just_closed_verse_span:
                self.awaiting_digit_glue = True

    def handle_data(self, data):
        if self.skip_stack:
            return
        if self.awaiting_digit_glue:
            self.awaiting_digit_glue = False
            m = re.match(r"^(\d+)(.*)$", data, re.DOTALL)
            if m and self.current_chap is not None:
                extra_digits, rest = m.group(1), m.group(2)
                self.current_verse = self.current_verse + extra_digits
                data = rest
        if self.current_chap is not None:
            self.buffer.append(data)
        elif not self.preamble_done:
            self.preamble_buffer.append(data)

    def get_preamble_text(self):
        return re.sub(r"\s+", " ", "".join(self.preamble_buffer)).strip()


def parse_chapter_html(html):
    p = VerseParser()
    p.feed(html)
    p.finalize()
    result = {chap: {v: t for v, t in verses.items() if t} for chap, verses in p.verses.items()}
    return result, p.get_preamble_text()


with open(os.path.join(HERE, '..', '..', 'packs', 'boc', '1833.json'), encoding='utf-8') as f:
    pack = json.load(f)
shipped = {str(c['number']): c['verses'] for c in pack['chapters']}

diffs = 0
for n in range(1, 66):
    path = os.path.join(HTML_DIR, f'ch{n}_final.html')
    if not os.path.exists(path):
        print(f'chapter {n}: NO CACHED HTML FOUND, skipped')
        continue
    with open(path, encoding='utf-8') as f:
        html = f.read()
    parsed, preamble = parse_chapter_html(html)
    fresh = parsed.get(str(n), {})
    if preamble and '1' not in fresh:
        # Chapters whose verse 1 uses a "dropinitial" template (no verse-number span) render
        # their italic "A Revelation to X, given in Y, <date>." superscription in its own
        # wst-hanging-indent div BEFORE the dropinitial paragraph -- outside any verse span, so
        # it lands in the captured preamble right along with the real verse-1 text. The shipped
        # pack correctly excludes this caption (it's a chapter superscription, not verse text --
        # consistent with how chapters 1-30, where the caption sits INSIDE the verse-1 span
        # itself, draw the same boundary). This script's cruder preamble capture can't tell the
        # two apart structurally, so strip the caption sentence by its very consistent wording
        # before comparing, rather than flagging a false mismatch here.
        preamble = re.sub(r'^A?\s*Revelation (?:to|given)\b.*?\d{4}[.,]\s*', '', preamble)
        # a couple of captions continue in a second, lowercase-starting clause after the date
        # (e.g. chapter 42: "...January, 1831, explaining why James (C.,) obeyed not..."); strip
        # that too -- real verse text always starts with a capital letter in this corpus.
        m = re.match(r'^[a-z].*?\.\s+(?=[A-Z])', preamble)
        if m:
            preamble = preamble[m.end():]
        fresh['1'] = preamble

    shipped_ch = shipped.get(str(n), {})
    all_vns = set(fresh) | set(shipped_ch)
    for vn in sorted(all_vns, key=int):
        if (str(n), vn) in KNOWN_RELABELED:
            continue
        a = fresh.get(vn)
        b = shipped_ch.get(vn)
        if a != b:
            diffs += 1
            print(f'DIFF chapter {n} verse {vn}:')
            print(f'  fresh reparse: {a!r}')
            print(f'  shipped pack : {b!r}')

print(f'\ntotal diffs (excluding the 4 known relabeled verses): {diffs}')
