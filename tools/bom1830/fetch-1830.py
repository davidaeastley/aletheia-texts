import json, re, sys, time, urllib.request, urllib.parse, os

OUT_DIR = os.path.dirname(os.path.abspath(__file__))

BOOKS = {
    "1 Nephi": 7,
    "2 Nephi": 15,
    "Jacob": 5,
    "Enos": 1,
    "Jarom": 1,
    "Omni": 1,
    "Words of Mormon": 1,
    "Mosiah": 13,
    "Alma": 30,
    "Helaman": 5,
    "3 Nephi": 14,
    "4 Nephi": 1,
    "Mormon": 4,
    "Ether": 6,
    "Moroni": 10,
}

ROMAN = ["", "I","II","III","IV","V","VI","VII","VIII","IX","X",
         "XI","XII","XIII","XIV","XV","XVI","XVII","XVIII","XIX","XX",
         "XXI","XXII","XXIII","XXIV","XXV","XXVI","XXVII","XXVIII","XXIX","XXX"]

def fetch_page_html(title):
    url = "https://en.wikisource.org/w/api.php?" + urllib.parse.urlencode({
        "action": "parse",
        "page": title,
        "prop": "text",
        "format": "json",
    })
    req = urllib.request.Request(url, headers={"User-Agent": "scripture-app-text-fetch/1.0"})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.load(resp)
            if "error" in data:
                raise RuntimeError(data["error"])
            return data["parse"]["text"]["*"]
        except Exception as e:
            print(f"  retry {attempt} for {title}: {e}", file=sys.stderr)
            time.sleep(2 + attempt * 2)
    raise RuntimeError(f"Failed to fetch {title}")

TAG_RE = re.compile(r"<[^>]+>")
WS_RE = re.compile(r"[ \t]+")
NL_RE = re.compile(r"\n{3,}")

def html_to_text(html):
    # Isolate the actual proofread body content; discard the header/nav block entirely.
    m = re.search(r'<div class="prp-pages-output"[^>]*>', html)
    if m:
        html = html[m.end():]
    html = re.sub(r"<style[\s\S]*?</style>", "", html)
    html = re.sub(r"<script[\s\S]*?</script>", "", html)
    html = re.sub(r"<link[^>]*/?>", "", html)
    # Remove page-number marker spans (proofread-extension page-break markers; contain only a
    # zero-width space, and sometimes land mid-word, so drop them with no replacement text).
    html = re.sub(r'<span[^>]*class="pagenum[^"]*"[\s\S]*?</span>\s*</span>', "", html)
    # Drop the "CHAPTER N." heading div - chapter identity is carried by the JSON structure.
    html = re.sub(r'<div[^>]*class="wst-heading chapter"[\s\S]*?</div>', "", html)
    # Mark paragraph/break/div boundaries with placeholders (source line-wrap newlines inside the
    # HTML are not real paragraph breaks and must be collapsed to spaces, not kept as line breaks).
    html = re.sub(r"</p>", "\x00PARA\x00", html)
    html = re.sub(r"<br\s*/?>", "\x00BR\x00", html)
    html = re.sub(r"</div>", "\x00PARA\x00", html)
    text = TAG_RE.sub("", html)
    import html as html_mod
    text = html_mod.unescape(text)
    text = text.replace("\u200b", "")  # zero-width space left over from page markers
    text = text.replace("\n", " ")  # source line-wrap, not a real paragraph break
    text = text.replace("\x00PARA\x00", "\n\n").replace("\x00BR\x00", "\n")
    text = WS_RE.sub(" ", text)
    lines = [ln.strip() for ln in text.split("\n")]
    text = "\n".join(lines)
    text = NL_RE.sub("\n\n", text).strip()
    return text

def main():
    result = {}
    missing = []
    for book, count in BOOKS.items():
        result[book] = {}
        for n in range(1, count + 1):
            title = f"Book of Mormon (1830)/{book}/Chapter {n}"
            roman = ROMAN[n]
            print(f"Fetching {title} ...", file=sys.stderr)
            try:
                html = fetch_page_html(title)
                text = html_to_text(html)
                if len(text) < 50:
                    print(f"  WARNING: suspiciously short text for {title} ({len(text)} chars)", file=sys.stderr)
                    missing.append(title)
                result[book][roman] = text
            except Exception as e:
                print(f"  FAILED {title}: {e}", file=sys.stderr)
                missing.append(title)
                result[book][roman] = None
            time.sleep(0.5)

    out_path = os.path.join(OUT_DIR, "bom1830_raw.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    total_chars = sum(len(v) for book in result.values() for v in book.values() if v)
    print(f"\nDone. Wrote {out_path}", file=sys.stderr)
    print(f"Total chars: {total_chars}", file=sys.stderr)
    print(f"Missing/failed: {missing}", file=sys.stderr)

if __name__ == "__main__":
    main()
