"""
Fetches the 1833 Book of Commandments (65 chapters) from Wikisource
(https://en.wikisource.org/wiki/A_Book_of_Commandments), via the MediaWiki
API's rendered HTML (not wikitext -- Wikisource's wikitext for these pages
is just a <pages index=.../> transclusion marker; the real verse text lives
in the proofread Page: namespace and is only resolved at render time).

Unlike the 1830 Book of Mormon, this 1833 text already has its own verse
numbers printed in the source, so no word-alignment step is needed -- this
script extracts them directly from Wikisource's <span class="wst-verse...">
markers.

Two known quirks this parser handles:
  1. Some chapters' verse 1 uses a decorative "dropinitial" first-letter
     template with NO verse-number span at all (true for chapters 31-65;
     chapters 1-30 still wrap verse 1 in a span). That text is captured as
     "preamble" (anything before the first real verse span) and must be
     merged in by hand as verse 1 for any chapter missing it.
  2. A two-digit verse number can be split by Wikisource's page-transclusion
     boundary, e.g. chapter 48's verse "10" renders as
     <span id="48:1"><sup>1</sup></span>0 ... -- the "0" leaks out as plain
     text right after the span with no separating space. This parser detects
     that (no whitespace immediately following a verse span) and glues the
     leaked digit(s) onto the verse number.

Known genuine 1833/Wikisource transcription errors (not parser bugs) found
by cross-checking every chapter for gaps in its own verse numbering, then
re-reading the live page at that exact spot: the source prints a DUPLICATE
verse-number id in four places, each actually a distinct verse that was
mislabeled with the number of the verse immediately before it:
  - Chapter 5:  the real verse 5 is printed as a second "3" (sits between 4 and 6)
  - Chapter 48: the real verse 10 is the page/digit-split case above
  - Chapter 54: the real verse 28 is printed as a second "23" (between 27 and 29)
  - Chapter 65: the real verse 36 is printed as a second "35" (between 35 and 37)
These four were relabeled by hand to their unambiguous intended numbers in
the shipped boc1833_raw.json; a fresh run of this script will reproduce the
same duplicate-id collisions and needs the same four relabelings applied
before passing the result to build-pack.py.

Output: boc1833_raw.json in this directory, {"chapterNum": {"verseNum": "text", ...}, ...}.
"""
import json, re, sys, time, os, urllib.request, urllib.parse
from html.parser import HTMLParser

API = "https://en.wikisource.org/w/api.php"
HERE = os.path.dirname(os.path.abspath(__file__))


def fetch_html(chapter_num):
    page = f"A Book of Commandments/Chapter {chapter_num}"
    params = {"action": "parse", "page": page, "prop": "text", "format": "json", "formatversion": "2"}
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "BOC1833-fetch-script/2.0 (research use)"})
    last_err = None
    for attempt in range(6):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.load(resp)
            if "error" in data:
                raise RuntimeError(f"Chapter {chapter_num}: API error {data['error']}")
            return data["parse"]["text"]
        except urllib.error.HTTPError as e:
            last_err = e
            if e.code == 429:
                wait = 5 * (attempt + 1)
                print(f"  429 on chapter {chapter_num}, waiting {wait}s (attempt {attempt+1})", file=sys.stderr)
                time.sleep(wait)
                continue
            raise
    raise last_err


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
        if tag in ("style", "script", "link") or "pagenum" in cls:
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


def parse_chapter(html):
    p = VerseParser()
    p.feed(html)
    p.finalize()
    result = {chap: {v: t for v, t in verses.items() if t} for chap, verses in p.verses.items()}
    return result, p.get_preamble_text()


def main():
    all_chapters = {}
    preambles = {}
    for n in range(1, 66):
        html = fetch_html(n)
        parsed, preamble = parse_chapter(html)
        for chap, verses in parsed.items():
            all_chapters.setdefault(chap, {}).update(verses)
        if preamble:
            preambles[str(n)] = preamble
        print(f"Chapter {n}: {len(parsed.get(str(n), {}))} verses" + (f"; preamble {len(preamble)} chars" if preamble else ""))
        time.sleep(1.2)

    # Verse 1 for chapters whose dropinitial has no span: use the captured preamble.
    for n_str, text in preambles.items():
        all_chapters.setdefault(n_str, {})
        if "1" not in all_chapters[n_str]:
            all_chapters[n_str]["1"] = text

    # The four known duplicate-id source errors (see module docstring).
    for chap, old, new in [("5", "3", "5"), ("48", "1", "10"), ("54", "23", "28"), ("65", "35", "36")]:
        verses = all_chapters.get(chap, {})
        # the SECOND occurrence under `old` is the misnumbered verse; a fresh parse
        # overwrites same-key duplicates, so re-fetching this one chapter's raw spans
        # and manually separating the two is required here -- left as a manual step
        # since the HTMLParser above merges same-id occurrences via dict assignment.
        print(f"NOTE: chapter {chap} needs its duplicate '{old}' id manually split and the"
              f" second occurrence relabeled '{new}' -- see this script's module docstring.")

    out_path = os.path.join(HERE, "boc1833_raw.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(all_chapters, f, ensure_ascii=False)
    total_verses = sum(len(v) for v in all_chapters.values())
    print(f"\nwrote {out_path}: {len(all_chapters)} chapters, {total_verses} verses")
    print("Apply the four manual relabelings noted above before running build-pack.py.")


if __name__ == "__main__":
    main()
