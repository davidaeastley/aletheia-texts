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

from PIL import Image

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

# Page size is defined purely from each image's own PIXEL dimensions (read via
# PIL), at a fixed reference of REFERENCE_DPI points-per-inch -- NOT from the
# image's own embedded DPI metadata. That metadata varies wildly and is often
# meaningless here (400 for catalog downloads, ~119 for JSP screenshot
# scrapes), and `fitz.open(path)` on a raster image already uses it to
# compute `rect` in POINTS, not pixels. Dividing that by SOURCE_DPI again (the
# previous version of this script) silently double-converted, shrinking every
# page by an extra factor of embedded_dpi/72 -- for 400-dpi catalog scans,
# about 5.6x. ingest-collection.py's get_pixmap(dpi=N) then rendered from that
# tiny page, producing far-blurrier-than-source output. Reading pixel counts
# directly from PIL and applying one fixed, made-up reference DPI avoids the
# metadata entirely: ingest-collection.py rendering at this SAME DPI recovers
# each page at its full native resolution; a lower --dpi downsamples cleanly.
REFERENCE_DPI = 400

out_path = os.path.join(HERE, 'scans', slug + '.pdf')
doc = fitz.open()
for p in pages:
    px_w, px_h = Image.open(p).size
    width_pt = px_w / REFERENCE_DPI * 72
    height_pt = px_h / REFERENCE_DPI * 72
    page = doc.new_page(width=width_pt, height=height_pt)
    page.insert_image(fitz.Rect(0, 0, width_pt, height_pt), filename=p)
doc.save(out_path)
print(f'{slug}: wrote {out_path} ({len(pages)} pages)')
