"""Contact sheets for review: sheet.py <items.json> <out dir>. items = [[image path, label], ...], 8 per sheet."""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

items = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
out = Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
for old in out.glob("sheet_*.jpg"):
    old.unlink()
W, H, BAR = 360, 640, 34
try:
    font = ImageFont.truetype("arial.ttf", 22)
except OSError:
    font = ImageFont.load_default()
for n in range(0, len(items), 8):
    part = items[n:n + 8]
    sheet = Image.new("RGB", (W * 4, (H + BAR) * ((len(part) + 3) // 4)), (18, 20, 26))
    draw = ImageDraw.Draw(sheet)
    for k, (path, label) in enumerate(part):
        x, y = k % 4 * W, k // 4 * (H + BAR)
        draw.text((x + 8, y + 5), label, fill=(255, 255, 255), font=font)
        im = Image.open(path).convert("RGB")
        im.thumbnail((W, H))
        sheet.paste(im, (x + (W - im.width) // 2, y + BAR))
    sheet.save(out / f"sheet_{n // 8 + 1:02d}.jpg", quality=85)
    print(f"sheet_{n // 8 + 1:02d}.jpg")
