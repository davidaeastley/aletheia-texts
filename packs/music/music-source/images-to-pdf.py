# Assembles a scans/<slug>/page-NNN.jpg sequence into a single PDF so
# ingest-collection.py (which expects a PDF) can process it. One-off glue
# between the catalog page-image downloader and the existing ingestion
# pipeline -- the catalog's own delivery API serves JPEGs, not a bulk PDF.
#
# Usage: python images-to-pdf.py <slug>
# Reads scans/<slug>/page-*.jpg, writes scans/<slug>.pdf
import sys
import os
import glob

try:
    import pymupdf as fitz
except ImportError:
    import fitz

HERE = os.path.dirname(os.path.abspath(__file__))

slug = sys.argv[1]
img_dir = os.path.join(HERE, 'scans', slug)
pages = sorted(glob.glob(os.path.join(img_dir, 'page-*.jpg')))
if not pages:
    raise SystemExit(f'no page-*.jpg files found in {img_dir}')

# Source scans are ~400 DPI; using their pixel size directly as PDF points
# (72 points/inch) would make each page many times page-size, so later
# get_pixmap(dpi=N) calls would massively upscale. Scale to real physical
# size (in points) assuming a 400 DPI scan instead.
SOURCE_DPI = 400

out_path = os.path.join(HERE, 'scans', slug + '.pdf')
doc = fitz.open()
for p in pages:
    img = fitz.open(p)
    px_rect = img[0].rect
    width_pt = px_rect.width / SOURCE_DPI * 72
    height_pt = px_rect.height / SOURCE_DPI * 72
    page = doc.new_page(width=width_pt, height=height_pt)
    page.insert_image(fitz.Rect(0, 0, width_pt, height_pt), filename=p)
    img.close()
doc.save(out_path)
print(f'{slug}: wrote {out_path} ({len(pages)} pages)')
