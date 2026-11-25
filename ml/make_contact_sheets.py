"""
Makes one preview sheet (12 random images) per folder so you can see what
each folder contains without opening hundreds of files.

Run from inside ml/:
    py make_contact_sheets.py
    py make_contact_sheets.py --root datasets/extra_raw --out datasets/extra_raw_sheets

Then look at the .jpg files in the output folder (or attach them to the chat).
"""
import argparse
import os
import random
from PIL import Image, ImageDraw

EXTS = (".jpg", ".jpeg", ".png")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="datasets/extra_raw")
    ap.add_argument("--out", default="datasets/extra_raw_sheets")
    ap.add_argument("--n", type=int, default=12)
    ap.add_argument("--thumb", type=int, default=200)
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    rng = random.Random(1)
    cols, t = 4, args.thumb

    for folder, _, files in os.walk(args.root):
        imgs = sorted(f for f in files if f.lower().endswith(EXTS))
        if not imgs:
            continue
        pick = rng.sample(imgs, min(args.n, len(imgs)))
        rows = (len(pick) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * t, rows * t + 24), "white")
        sizes = []
        for i, name in enumerate(pick):
            try:
                im = Image.open(os.path.join(folder, name)).convert("RGB")
            except Exception:
                continue
            sizes.append(im.size)
            im.thumbnail((t, t))
            sheet.paste(im, ((i % cols) * t, (i // cols) * t + 24))
        label = os.path.relpath(folder, args.root).replace(os.sep, "/")
        avg = ""
        if sizes:
            avg = f" | avg {sum(s[0] for s in sizes)//len(sizes)}x{sum(s[1] for s in sizes)//len(sizes)}px"
        ImageDraw.Draw(sheet).text((4, 4), f"{label} ({len(imgs)} images{avg})", fill="black")
        out_name = label.replace("/", "__") + ".jpg"
        sheet.save(os.path.join(args.out, out_name), quality=85)
        print("saved", out_name)


if __name__ == "__main__":
    main()