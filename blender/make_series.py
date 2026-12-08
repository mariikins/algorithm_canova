"""Render the whole series (one sculpture per algorithm, same input, same camera)
and composite each onto a gallery background with a caption.
    python make_series.py ../traces random24_s7
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
from build_sculpture import build
from PIL import Image, ImageDraw, ImageFont

tr_dir, tag = sys.argv[1], sys.argv[2]
samples = int(sys.argv[3]) if len(sys.argv) > 3 else 48
out = os.path.join(os.path.dirname(__file__), "..", "renders"); os.makedirs(out, exist_ok=True)
font_dir = "/usr/share/fonts/truetype/dejavu/"
def font(sz, bold=False):
    try: return ImageFont.truetype(font_dir + ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"), sz)
    except Exception: return ImageFont.load_default()

for algo in (sys.argv[4].split(",") if len(sys.argv) > 4 else ["bubble", "insertion", "quick", "merge", "heap", "radix"]):
    tp = os.path.join(tr_dir, f"{algo}_{tag}.json")
    raw = os.path.join(out, f"_raw_{algo}.png")
    build(tp, raw, samples)
    t = json.load(open(tp))
    fg = Image.open(raw).convert("RGBA")
    W, H = fg.size
    bg = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(bg)
    for y in range(H):  # soft vertical gradient
        k = y / H
        c = int(26 - 12 * k)
        d.line([(0, y), (W, y)], fill=(c, c, c + 2, 255))
    bg.alpha_composite(fg)
    d = ImageDraw.Draw(bg)
    d.text((64, 64), t["name"].upper(), font=font(46, True), fill=(245, 245, 245))
    c = t["counts"]
    d.text((64, 124), f"{len(t['frames'])-1} steps  ·  {c['compare']} comparisons  ·  {c['swap']} swaps  ·  {c['write']} writes",
           font=font(24), fill=(190, 190, 195))
    d.text((64, H - 90), "ALGORITHMS CANOVA", font=font(22, True), fill=(255, 255, 255))
    d.text((64, H - 58), "time → height   swap → twist   compare → spike   write → cut", font=font(20), fill=(150, 150, 155))
    bg.convert("RGB").save(os.path.join(out, f"{algo}_{tag}.png"), quality=95)
    os.remove(raw)
    print("done", algo)
