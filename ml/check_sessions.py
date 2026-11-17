"""
Checks whether the photos of different classes were taken under different lighting.
If the paper looks different per class, the model can learn the lighting instead of the defect.

Run from inside ml/ with the backend venv active:
    python check_sessions.py datasets/my_photos/Robusta
It reads the paper colour from the edges of every original photo and prints, per class,
the average brightness and how blue the paper is (higher = bluer / cooler light).
"""
import os
import sys

import cv2
import numpy as np

root = sys.argv[1] if len(sys.argv) > 1 else "datasets/my_photos/Robusta"
EXTS = (".jpg", ".jpeg", ".png")
print(f"{'class':16s} {'photos':>6s} {'brightness':>11s} {'+/-':>5s} {'blueness':>9s} {'+/-':>5s}")
for cls in sorted(os.listdir(root)):
    d = os.path.join(root, cls)
    if not os.path.isdir(d):
        continue
    bright, blue = [], []
    for f in os.listdir(d):
        if not f.lower().endswith(EXTS):
            continue
        img = cv2.imdecode(np.fromfile(os.path.join(d, f), np.uint8), cv2.IMREAD_COLOR)
        if img is None:
            continue
        h, w = img.shape[:2]
        b = max(int(0.06 * min(h, w)), 4)
        edge = np.concatenate([img[:b].reshape(-1, 3), img[-b:].reshape(-1, 3),
                               img[:, :b].reshape(-1, 3), img[:, -b:].reshape(-1, 3)])
        B, G, R = np.median(edge, axis=0)
        bright.append((R + G + B) / 3)
        blue.append(B - R)
    if bright:
        print(f"{cls:16s} {len(bright):6d} {np.mean(bright):11.1f} {np.std(bright):5.1f} "
              f"{np.mean(blue):9.1f} {np.std(blue):5.1f}")