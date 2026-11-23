"""
Scales every image so its average brightness is the same (170), removing the overall-brightness
difference between species (Arabica crops are ~10-25 grey levels brighter than Robusta).

Copies a whole split folder (train/val/test/<class>/...) to a new folder:
    python equalize_brightness.py datasets/bean_type_split3 datasets/bean_type_split3_eq

The function equalize_brightness() must ALSO be applied to every uploaded photo in the backend
(after the bean crop), otherwise the model sees a different kind of image than it was trained on.
"""
import os
import sys

import numpy as np
from PIL import Image

TARGET = 170.0
EXT = (".jpg", ".jpeg", ".png")


def equalize_brightness(img_rgb: Image.Image) -> Image.Image:
    a = np.asarray(img_rgb.convert("RGB"), dtype=np.float32)
    mean = float(a.mean())
    gain = TARGET / max(mean, 1.0)
    return Image.fromarray(np.clip(a * gain, 0, 255).astype(np.uint8))


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src, dst = sys.argv[1], sys.argv[2]
    if os.path.exists(dst):
        sys.exit(f"{dst} already exists; use a new folder name.")
    n = 0
    for root, _dirs, files in os.walk(src):
        out_dir = os.path.join(dst, os.path.relpath(root, src))
        os.makedirs(out_dir, exist_ok=True)
        for f in files:
            if f.lower().endswith(EXT):
                equalize_brightness(Image.open(os.path.join(root, f))).save(
                    os.path.join(out_dir, f), quality=95)
                n += 1
    print(f"wrote {n} images to {dst}")


if __name__ == "__main__":
    main()