"""
Removes the colour cast and brightness difference between photos by making the paper
the same neutral light grey in every image. This stops the model from using the
lighting (warm room light vs cool daylight) to tell classes apart.

Run from inside ml/ with the backend venv active:
    python normalize_paper.py datasets/robusta_defect datasets/robusta_defect_wb

The same function (normalize_paper) must also be applied to every uploaded photo in the
backend, otherwise the model sees a different kind of image than it was trained on.
"""
import os
import sys

import cv2
import numpy as np

EXTS = (".jpg", ".jpeg", ".png")
TARGET = 200.0  # the paper becomes this grey in every channel


def normalize_paper(img_bgr, border=0.06):
    h, w = img_bgr.shape[:2]
    b = max(int(border * min(h, w)), 4)
    edge = np.concatenate([img_bgr[:b].reshape(-1, 3), img_bgr[-b:].reshape(-1, 3),
                           img_bgr[:, :b].reshape(-1, 3), img_bgr[:, -b:].reshape(-1, 3)])
    paper = np.median(edge, axis=0).astype(np.float32)          # B, G, R of the paper
    gain = TARGET / np.maximum(paper, 1.0)
    out = img_bgr.astype(np.float32) * gain
    return np.clip(out, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    n = 0
    for folder, _, files in os.walk(src):
        rel = os.path.relpath(folder, src)
        for f in files:
            if not f.lower().endswith(EXTS):
                continue
            img = cv2.imdecode(np.fromfile(os.path.join(folder, f), np.uint8), cv2.IMREAD_COLOR)
            if img is None:
                continue
            os.makedirs(os.path.join(dst, rel), exist_ok=True)
            cv2.imencode(".jpg", normalize_paper(img), [cv2.IMWRITE_JPEG_QUALITY, 95])[1].tofile(
                os.path.join(dst, rel, os.path.splitext(f)[0] + ".jpg"))
            n += 1
    print(f"normalized {n} images into {dst}")