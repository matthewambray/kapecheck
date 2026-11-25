"""
Backend preprocessing that reproduces, for an uploaded photo, the SAME steps the training
images went through:

    paper normalization  ->  bean crop (320x320, real pixels kept)  ->  [brightness equalization]
    -> resize 224 -> ImageNet normalization

The bean-type model (bean_type_v5) was trained on brightness-equalized crops; the defect models
were trained on crops WITHOUT equalization. So prepare_crop() is shared and to_tensor() takes a
flag.

The functions below are copies of ml/normalize_paper.py, ml/segment_beans.py (single mode,
--crop) and ml/equalize_brightness.py. If you change one of those scripts, change it here too.
"""
import cv2
import numpy as np
import torch

PAPER_TARGET = 200.0       # normalize_paper.TARGET
BRIGHTNESS_TARGET = 170.0  # equalize_brightness.TARGET
IMAGENET_MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
IMAGENET_STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)


def normalize_paper(img_bgr, border=0.06):
    h, w = img_bgr.shape[:2]
    b = max(int(border * min(h, w)), 4)
    edge = np.concatenate([img_bgr[:b].reshape(-1, 3), img_bgr[-b:].reshape(-1, 3),
                           img_bgr[:, :b].reshape(-1, 3), img_bgr[:, -b:].reshape(-1, 3)])
    paper = np.median(edge, axis=0).astype(np.float32)
    gain = PAPER_TARGET / np.maximum(paper, 1.0)
    out = img_bgr.astype(np.float32) * gain
    return np.clip(out, 0, 255).astype(np.uint8)


def _foreground_mask(img):
    """segment_beans.foreground_mask(img, 'single', remove_shadow=False)"""
    lab = cv2.cvtColor(cv2.GaussianBlur(img, (5, 5), 0), cv2.COLOR_BGR2LAB).astype(np.float32)
    bg = np.median(lab.reshape(-1, 3), axis=0)
    d = lab - bg
    l_weight, cut = 0.5, 1.0
    dist = np.sqrt(d[..., 1] ** 2 + d[..., 2] ** 2 + (l_weight * d[..., 0]) ** 2)
    dist8 = cv2.normalize(dist, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    t, _ = cv2.threshold(dist8, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    mask = (dist8 > t * cut).astype(np.uint8) * 255
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, ker)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, ker, iterations=2)
    return mask


def _crop_keep_pixels(img, mask, margin=0.12, size=320):
    """segment_beans.crop_keep_pixels"""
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
    side = min(side, h, w)
    cx, cy = x + bw // 2, y + bh // 2
    x0, y0 = cx - side // 2, cy - side // 2
    x0 = min(max(x0, 0), max(w - side, 0))
    y0 = min(max(y0, 0), max(h - side, 0))
    patch = img[y0:y0 + side, x0:x0 + side]
    return cv2.resize(patch, (size, size), interpolation=cv2.INTER_AREA)


def prepare_crop(img_bgr):
    """Uploaded photo (BGR) -> 320x320 bean crop (BGR), or None if no bean-sized object found."""
    img = normalize_paper(img_bgr)
    return _crop_keep_pixels(img, _foreground_mask(img))


def to_tensor(crop_bgr, equalize: bool) -> torch.Tensor:
    """320x320 crop -> model input. equalize=True for the bean-type model only."""
    rgb = cv2.cvtColor(crop_bgr, cv2.COLOR_BGR2RGB).astype(np.float32)
    if equalize:
        rgb = np.clip(rgb * (BRIGHTNESS_TARGET / max(float(rgb.mean()), 1.0)), 0, 255)
        rgb = np.round(rgb)
    rgb = cv2.resize(rgb.astype(np.uint8), (224, 224)).astype(np.float32) / 255.0
    rgb = (rgb - IMAGENET_MEAN) / IMAGENET_STD
    return torch.from_numpy(rgb).permute(2, 0, 1).unsqueeze(0).float()