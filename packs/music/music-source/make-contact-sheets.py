import os
import sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))

slug = sys.argv[1]
per_sheet = int(sys.argv[2]) if len(sys.argv) > 2 else 16
start = int(sys.argv[3]) if len(sys.argv) > 3 else 1
end = int(sys.argv[4]) if len(sys.argv) > 4 else None

src_dir = os.path.join(HERE, 'scans', slug)
out_dir = os.path.join(HERE, 'scans', slug + '-sheets')
os.makedirs(out_dir, exist_ok=True)

files = sorted(f for f in os.listdir(src_dir) if f.startswith('page-') and f.endswith('.jpg'))
if end is None:
    end = len(files)

CROP_FRAC = float(os.environ.get('CROP_FRAC', 0.26))  # top fraction of each page to keep
OUT_WIDTH = int(os.environ.get('OUT_WIDTH', 1400))
LABEL_H = 28

try:
    font = ImageFont.truetype("arial.ttf", 22)
except Exception:
    font = ImageFont.load_default()

nums = list(range(start, end + 1))
sheet_idx = 0
for i in range(0, len(nums), per_sheet):
    chunk = nums[i:i + per_sheet]
    crops = []
    for n in chunk:
        fname = f'page-{n:03d}.jpg'
        fpath = os.path.join(src_dir, fname)
        if not os.path.exists(fpath):
            continue
        img = Image.open(fpath)
        w, h = img.size
        crop_h = int(h * CROP_FRAC)
        crop = img.crop((0, 0, w, crop_h))
        scale = OUT_WIDTH / w
        crop = crop.resize((OUT_WIDTH, int(crop_h * scale)))
        crops.append((n, crop))

    total_h = sum(c.height + LABEL_H for _, c in crops)
    sheet = Image.new('RGB', (OUT_WIDTH, total_h), 'white')
    draw = ImageDraw.Draw(sheet)
    y = 0
    for n, crop in crops:
        draw.rectangle([0, y, OUT_WIDTH, y + LABEL_H], fill=(230, 230, 255))
        draw.text((5, y + 4), f'scan idx {n}', fill='black', font=font)
        y += LABEL_H
        sheet.paste(crop, (0, y))
        y += crop.height

    out_path = os.path.join(out_dir, f'sheet-{sheet_idx:03d}_{chunk[0]:03d}-{chunk[-1]:03d}.jpg')
    sheet.save(out_path, quality=85)
    print(out_path)
    sheet_idx += 1
