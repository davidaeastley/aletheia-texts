# Converts the user's "LDS Hymnbook and Songbook History Running List.xlsx" (English,
# Guide languages, Other languages, Open items sheets) into pipe-delimited .txt source
# files, matching the house convention build scripts read elsewhere in this project
# (e.g. packs/map/temples-source's dedicated.txt/undedicated.txt). Facts only -- these
# rows are the user's own compiled research, not copied prose from any site.
# Run: python xlsx-to-txt.py
import openpyxl
import os

SRC_XLSX = r"C:\Users\david\Downloads\LDS Hymnbook and Songbook History Running List.xlsx"
OUT_DIR = os.path.dirname(os.path.abspath(__file__))

SHEET_TO_FILE = {
    "English": "english.txt",
    "Guide languages": "guide-languages.txt",
    "Other languages": "other-languages.txt",
}

def clean(v):
    if v is None:
        return ""
    s = str(v).strip()
    if s.startswith("'"):   # the sheet stores years like '1835 as text to avoid being read as a number
        s = s[1:]
    return s.replace("|", "/")   # the pipe is our own column delimiter

wb = openpyxl.load_workbook(SRC_XLSX, data_only=True)

for sheet_name, out_name in SHEET_TO_FILE.items():
    ws = wb[sheet_name]
    rows = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if not row[0]:
            continue
        category, year, title, lang, status, notes, source = (row + (None,) * 7)[:7]
        rows.append("|".join(clean(x) for x in [category, year, title, lang, status, notes, source]))
    out_path = os.path.join(OUT_DIR, out_name)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(rows) + "\n")
    print(f"Wrote {out_path}: {len(rows)} rows")

# Open items: kept as its own file for reference, not consumed by build-music.js
ws = wb["Open items"]
rows = []
for row in ws.iter_rows(min_row=2, values_only=True):
    if not row[0]:
        continue
    item, why = (row + (None, None))[:2]
    rows.append("|".join(clean(x) for x in [item, why]))
out_path = os.path.join(OUT_DIR, "open-items.txt")
with open(out_path, "w", encoding="utf-8") as f:
    f.write("\n".join(rows) + "\n")
print(f"Wrote {out_path}: {len(rows)} rows")
