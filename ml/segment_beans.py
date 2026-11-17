"""
Cuts single coffee beans out of photos and puts each one on a plain white
background. Two uses:

  --mode multi   photos with several LOOSE beans spread on a surface (and maybe a
                 bowl or pile that should be ignored). Every separate, bean-sized
                 blob becomes its own image.
  --mode single  photos with ONE bean on a plain background (phone-style photos).
                 The largest blob becomes the image.

Why white background: if every species is shown on the same background, the model
cannot use the background to guess the species.

Optional --labels DIR: YOLO .txt files (same names as the images). Any blob whose
centre lies inside a labelled box is skipped (use this to ignore the labelled
bowl/pile and keep only the loose beans around it).

Run from inside ml/ with the backend venv active (needs opencv + numpy):

    python segment_beans.py --src datasets/robusta_raw/train/images --out datasets/robusta_loose --mode multi --labels datasets/robusta_raw/train/labels
    python segment_beans.py --src datasets/extra_phone_test/Arabica --out datasets/extra_phone_seg/Arabica --mode single

Then look at the result with make_contact_sheets.py before using it.
"""
import argparse
import os

import cv2
import numpy as np

EXTS = (".jpg", ".jpeg", ".png")


def read_boxes(label_path, w, h):
    boxes = []
    if label_path and os.path.exists(label_path):
        for line in open(label_path):
            p = line.split()
            if len(p) >= 5:
                xc, yc, bw, bh = map(float, p[1:5])
                boxes.append(((xc - bw / 2) * w, (yc - bh / 2) * h, (xc + bw / 2) * w, (yc + bh / 2) * h))
    return boxes


def foreground_mask(img, mode, remove_shadow=True):
    h, w = img.shape[:2]
    lab = cv2.cvtColor(cv2.GaussianBlur(img, (5, 5), 0), cv2.COLOR_BGR2LAB).astype(np.float32)
    if mode == "single":
        # one big bean on a plain surface: the surface is the most common colour
        bg = np.median(lab.reshape(-1, 3), axis=0)
        d = lab - bg
        l_weight, cut = 0.5, 1.0
    else:
        # loose beans on a surface whose lighting changes across the photo:
        # estimate the surface locally with a large median filter
        sc = 4
        small = cv2.resize(lab, (max(w // sc, 1), max(h // sc, 1)), interpolation=cv2.INTER_AREA)
        k = int(0.25 * min(small.shape[:2])) | 1
        k = max(k, 15)
        bgs = np.stack(
            [cv2.medianBlur(np.clip(small[..., c], 0, 255).astype(np.uint8), k) for c in range(3)], -1
        ).astype(np.float32)
        bg = cv2.resize(bgs, (w, h), interpolation=cv2.INTER_LINEAR)
        d = lab - bg
        l_weight, cut = 0.8, 0.55
    dist = np.sqrt(d[..., 1] ** 2 + d[..., 2] ** 2 + (l_weight * d[..., 0]) ** 2)
    dist8 = cv2.normalize(dist, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    t, _ = cv2.threshold(dist8, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    mask = (dist8 > t * cut).astype(np.uint8) * 255
    if mode == "single" and remove_shadow:
        # a cast shadow is very dark AND colourless; a bean (even a dark spot on it) has colour.
        # Remove shadow pixels so the cut-out is the bean only.
        bgL = bg[0]
        dark = lab[..., 0] < 0.5 * bgL
        colourless = (np.abs(lab[..., 1] - 128) + np.abs(lab[..., 2] - 128)) < 14
        shadow = (dark & colourless).astype(np.uint8) * 255
        shadow = cv2.dilate(shadow, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
        mask[shadow > 0] = 0
        # keep only the biggest piece, then fill any holes inside it (dark creases)
        n, lbl, st, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
        if n > 1:
            big = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
            mask = (lbl == big).astype(np.uint8) * 255
            cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            mask = np.zeros_like(mask)
            cv2.drawContours(mask, cnts, -1, 255, cv2.FILLED)
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, ker)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, ker, iterations=2)
    return mask


def blobs(mask, mode, boxes, w, h):
    n, labels, stats, cents = cv2.connectedComponentsWithStats(mask, connectivity=8)
    area_img = w * h
    out = []
    for i in range(1, n):
        x, y, bw, bh, area = stats[i]
        frac = area / area_img
        cx, cy = cents[i]
        if mode == "single":
            if frac < 0.01:
                continue
            out.append((area, i, (x, y, bw, bh)))
            continue
        if frac < 0.0004 or frac > 0.02:
            continue
        if x <= 1 or y <= 1 or x + bw >= w - 1 or y + bh >= h - 1:
            continue  # cut by the image edge
        if any(b[0] <= cx <= b[2] and b[1] <= cy <= b[3] for b in boxes):
            continue
        comp = (labels[y:y + bh, x:x + bw] == i).astype(np.uint8)
        cnts, _ = cv2.findContours(comp, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        hull = cv2.contourArea(cv2.convexHull(max(cnts, key=cv2.contourArea)))
        if hull <= 0 or area / hull < 0.9:
            continue  # clumps and odd shapes are not a single bean
        ratio = min(bw, bh) / max(bw, bh)
        if ratio < 0.4:
            continue
        out.append((area, i, (x, y, bw, bh)))
    if mode == "single" and out:
        out = [max(out)]
    if mode == "multi" and len(out) >= 3:
        # touching beans merge into one blob about twice the size of a normal bean
        med = float(np.median([o[0] for o in out]))
        out = [o for o in out if 0.55 * med <= o[0] <= 1.5 * med]
    return out, labels


def cut_out(img, labels, i, rect, margin=0.12, size=320):
    x, y, bw, bh = rect
    m = (labels == i).astype(np.uint8) * 255
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    side = int(max(bw, bh) * (1 + 2 * margin))
    cx, cy = x + bw // 2, y + bh // 2
    x0, y0 = cx - side // 2, cy - side // 2
    canvas = np.full((side, side, 3), 255, np.uint8)
    h, w = img.shape[:2]
    sx0, sy0, sx1, sy1 = max(x0, 0), max(y0, 0), min(x0 + side, w), min(y0 + side, h)
    patch = img[sy0:sy1, sx0:sx1]
    pm = m[sy0:sy1, sx0:sx1] > 0
    dst = canvas[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0]
    dst[pm] = patch[pm]
    return cv2.resize(canvas, (size, size), interpolation=cv2.INTER_AREA)


def crop_keep_pixels(img, mask, margin=0.12, size=320):
    """Square crop around the bean that KEEPS the real photo pixels (no cut-out).
    The bean region is grown first, so a ragged or partly-missed mask still gives a box
    around the WHOLE bean instead of a sliver."""
    h, w = img.shape[:2]
    k = max(int(0.04 * min(h, w)) | 1, 9)
    grown = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    n, lbl, st, _ = cv2.connectedComponentsWithStats(grown, connectivity=8)
    if n <= 1:
        return None
    big = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    x, y, bw, bh = st[big, :4]
    if bw * bh < 0.01 * w * h:
        return None
    side = int(max(bw, bh) * (1 + 2 * margin))
    cx, cy = x + bw // 2, y + bh // 2
    x0, y0 = cx - side // 2, cy - side // 2
    # slide the square back inside the photo instead of padding with colour
    x0 = min(max(x0, 0), max(w - side, 0))
    y0 = min(max(y0, 0), max(h - side, 0))
    patch = img[y0:y0 + side, x0:x0 + side]
    return cv2.resize(patch, (size, size), interpolation=cv2.INTER_AREA)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--mode", choices=["multi", "single"], default="multi")
    ap.add_argument("--labels", default=None)
    ap.add_argument("--max-per-image", type=int, default=40)
    ap.add_argument("--crop", action="store_true",
                    help="single mode only: crop a square around the bean but keep the real photo pixels (no cut-out)")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    total = skipped = 0
    for name in sorted(os.listdir(args.src)):
        if not name.lower().endswith(EXTS):
            continue
        data = np.fromfile(os.path.join(args.src, name), np.uint8)
        img = cv2.imdecode(data, cv2.IMREAD_COLOR)
        if img is None:
            continue
        h, w = img.shape[:2]
        stem = os.path.splitext(name)[0]
        lp = os.path.join(args.labels, stem + ".txt") if args.labels else None
        if args.crop and args.mode == "single":
            m = foreground_mask(img, "single", remove_shadow=False)
            n_, lbl_, st_, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
            crop = crop_keep_pixels(img, m)
            if crop is None:
                skipped += 1
                print(f"  nothing usable: {name}")
                continue
            cv2.imencode(".jpg", crop, [cv2.IMWRITE_JPEG_QUALITY, 92])[1].tofile(
                os.path.join(args.out, f"{stem}_00.jpg"))
            total += 1
            continue
        found, labels = blobs(foreground_mask(img, args.mode), args.mode, read_boxes(lp, w, h), w, h)
        used_fallback = False
        if not found and args.mode == "single":
            # a very dark bean looks like a shadow (dark + colourless); try again without shadow removal
            found, labels = blobs(foreground_mask(img, args.mode, remove_shadow=False), args.mode,
                                  read_boxes(lp, w, h), w, h)
            used_fallback = bool(found)
        if not found:
            skipped += 1
            print(f"  nothing usable: {name}")
            continue
        if used_fallback:
            print(f"  dark bean, shadow not removed: {name}")
        for k, (_, i, rect) in enumerate(found[: args.max_per_image]):
            crop = cut_out(img, labels, i, rect)
            cv2.imencode(".jpg", crop, [cv2.IMWRITE_JPEG_QUALITY, 92])[1].tofile(
                os.path.join(args.out, f"{stem}_{k:02d}.jpg"))
            total += 1
    print(f"saved {total} bean images to {args.out}; {skipped} photos gave nothing usable")


if __name__ == "__main__":
    main()