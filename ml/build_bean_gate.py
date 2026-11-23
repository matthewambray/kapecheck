"""
Builds the "is this a coffee bean at all?" check (models/bean_gate.pt), version 2.

Version 1 used the bean-type model's own features and could not tell beans from other things
(it rejected only 6% of not-a-bean photos). Version 2 uses the generic ImageNet features of
MobileNetV2 (what the network knew BEFORE it was taught about coffee) and trains a small
logistic classifier on top:  bean crops  vs  your not-a-bean photos.

Honest testing: 5-fold cross-validation in which all views of one not-a-bean photo stay in the
same fold, so the close-ups of a photo are never in both training and testing.

Folders needed (run from inside ml/ with the backend venv active):
    datasets/bean_type_split3/{train,val,test}/<class>/   (bean crops, already exist)
    datasets/not_a_bean/                                  (ordinary photos that are NOT beans)

    python build_bean_gate.py
"""
import hashlib
import os
import random
import sys

import cv2
import numpy as np
import torch
import torch.nn as nn
from torchvision.models import mobilenet_v2, MobileNet_V2_Weights

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "backend"))
from bean_prep import prepare_crop, to_tensor   # exactly what the API uses

OUT_PATH = "models/bean_gate.pt"
BEAN_SPLIT = "datasets/bean_type_split3"
NOT_BEAN_DIR = "datasets/not_a_bean"
EXTRA_BEANS_DIR = "datasets/gate_extra_beans"   # real phone photos of beans (optional, recommended)
EXTRA_WEIGHT = 5.0                              # each real phone photo counts as 5 dataset crops
DEFAULT_THRESHOLD = 0.5
EXTS = (".jpg", ".jpeg", ".png")
FOLDS = 5
L2 = 0.05            # regularisation strength (strong, because 1280 features vs ~850 images)


def list_images(folder):
    out = []
    for root, _, files in os.walk(folder):
        out += [os.path.join(root, f) for f in files if f.lower().endswith(EXTS)]
    return sorted(out)


def read_bgr(path):
    return cv2.imdecode(np.fromfile(path, np.uint8), cv2.IMREAD_COLOR)


def views(img, seed, n_extra=5):
    """The full photo plus a few random close-up crops of it (6 views in total)."""
    rng = random.Random(seed)
    h, w = img.shape[:2]
    out = [img]
    for _ in range(n_extra):
        f = rng.uniform(0.45, 0.8)
        ch, cw = int(h * f), int(w * f)
        y0, x0 = rng.randint(0, h - ch), rng.randint(0, w - cw)
        out.append(img[y0:y0 + ch, x0:x0 + cw])
    return out


def feats(backbone, tensor):
    with torch.no_grad():
        return nn.functional.adaptive_avg_pool2d(backbone(tensor), 1).flatten(1)[0].numpy()


def fit_lr(X, y, w_sample):
    X = torch.tensor(X, dtype=torch.float32)
    y = torch.tensor(y, dtype=torch.float32)
    sw = torch.tensor(w_sample, dtype=torch.float32)
    w = torch.zeros(X.shape[1], requires_grad=True)
    b = torch.zeros(1, requires_grad=True)
    opt = torch.optim.LBFGS([w, b], lr=1.0, max_iter=200, line_search_fn="strong_wolfe")

    def closure():
        opt.zero_grad()
        z = X @ w + b
        loss = (sw * nn.functional.binary_cross_entropy_with_logits(z, y, reduction="none")).sum() / sw.sum()
        loss = loss + 0.5 * L2 * (w ** 2).sum()
        loss.backward()
        return loss

    opt.step(closure)
    return w.detach().numpy(), float(b.detach())


def prob(X, w, b):
    return 1.0 / (1.0 + np.exp(-(X @ w + b)))


def balanced_weights(y, mult):
    n1, n0 = float(((y == 1) * mult).sum()), float((y == 0).sum())
    w = np.where(y == 1, 0.5 / n1, 0.5 / n0) * mult
    return w * len(y) / w.sum()


def main():
    backbone = mobilenet_v2(weights=MobileNet_V2_Weights.DEFAULT).features.eval()

    # --- beans: every bean crop we have (train + val + test), as plain crops ---
    bean_paths = list_images(BEAN_SPLIT)
    Xb = np.stack([feats(backbone, to_tensor(read_bgr(p), equalize=False)) for p in bean_paths])
    print(f"bean crops: {len(Xb)}")

    # real phone photos of beans: go through the same cropper as the API; duplicates are removed
    Xe, extra_ids, seen = [], [], set()
    extra = list_images(EXTRA_BEANS_DIR) if os.path.isdir(EXTRA_BEANS_DIR) else []
    for p in extra:
        h = hashlib.md5(open(p, "rb").read()).hexdigest()
        if h in seen:
            continue
        seen.add(h)
        img = read_bgr(p)
        crop = prepare_crop(img) if img is not None else None
        if crop is None:
            print("  cropper found no bean in extra photo:", os.path.basename(p))
            continue
        Xe.append(feats(backbone, to_tensor(crop, equalize=False)))
    Xe = np.stack(Xe) if Xe else np.zeros((0, Xb.shape[1]))
    print(f"real phone bean photos: {len(Xe)} (from {len(extra)} files, duplicates removed)")

    # --- not-a-bean: 6 views per photo, through the same cropper the API uses ---
    nb = list_images(NOT_BEAN_DIR) if os.path.isdir(NOT_BEAN_DIR) else []
    if len(nb) < 10:
        sys.exit(f"Only {len(nb)} photos in {NOT_BEAN_DIR}. Add at least 20 varied photos first.")
    Xn, grp, names, cropper_rejects, n_views = [], [], [], 0, 0
    for i, p in enumerate(nb):
        img = read_bgr(p)
        if img is None:
            continue
        for v in views(img, seed=i):
            n_views += 1
            crop = prepare_crop(v)
            if crop is None:
                cropper_rejects += 1
                continue
            Xn.append(feats(backbone, to_tensor(crop, equalize=False)))
            grp.append(i)
            names.append(os.path.basename(p))
    Xn, grp = np.stack(Xn), np.array(grp)
    print(f"not-a-bean: {len(nb)} photos, {n_views} views, {cropper_rejects} already refused by the cropper, "
          f"{len(Xn)} used for the gate")

    X = np.concatenate([Xb, Xe, Xn])
    y = np.concatenate([np.ones(len(Xb) + len(Xe)), np.zeros(len(Xn))])
    mult = np.concatenate([np.ones(len(Xb)), np.full(len(Xe), EXTRA_WEIGHT), np.ones(len(Xn))])
    mean, std = X.mean(axis=0), X.std(axis=0) + 1e-3
    Z = (X - mean) / std

    # --- cross-validation: whole photos stay together ---
    rng = np.random.RandomState(42)
    bean_fold = rng.permutation(len(Xb) + len(Xe)) % FOLDS
    photo_fold = {g: k % FOLDS for k, g in enumerate(rng.permutation(np.unique(grp)))}
    neg_fold = np.array([photo_fold[g] for g in grp])
    fold = np.concatenate([bean_fold, neg_fold])
    oof = np.zeros(len(y))
    for k in range(FOLDS):
        tr, te = fold != k, fold == k
        w, b = fit_lr(Z[tr], y[tr], balanced_weights(y[tr], mult[tr]))
        oof[te] = prob(Z[te], w, b)
    bean_p, neg_p = oof[y == 1], oof[y == 0]

    n_bean_total = len(Xb) + len(Xe)
    print("\ncross-validated result (photos the gate never trained on):")
    print("  threshold   real beans accepted   not-a-bean views rejected")
    for t in (0.2, 0.3, 0.5, 0.7, 0.9, 0.976):
        rj = cropper_rejects + int(np.sum(neg_p < t))
        print(f"   {t:5.3f}        {np.mean(bean_p >= t):6.1%}               {rj / n_views:6.1%}")
    thr = DEFAULT_THRESHOLD
    rej_views = cropper_rejects + int(np.sum(neg_p < thr))
    print(f"\nchosen threshold P(bean) >= {thr}:  beans accepted {np.mean(bean_p >= thr):.1%},  "
          f"not-a-bean views rejected {rej_views}/{n_views} = {rej_views / n_views:.1%}")
    if len(Xe):
        print(f"  of the {len(Xe)} real phone bean photos, {int(np.sum(bean_p[len(Xb):] >= thr))} accepted (cross-validated)")
    passed = {}
    for n, p_ in zip(names, neg_p):
        passed.setdefault(n, []).append(p_ >= thr)
    slipped = sorted(n for n, v in passed.items() if np.mean(v) >= 0.5)
    print(f"  distinct not-a-bean photos that mostly PASS: {len(slipped)}/{len(nb)}")
    for n in slipped:
        print("     ", n)
    verdict = rej_views / n_views
    print("\nverdict:", "USABLE" if verdict >= 0.7 else "WEAK (rejects less than 70%)")

    # --- final model on everything ---
    w, b = fit_lr(Z, y, balanced_weights(y, mult))
    torch.save({"backbone_state": backbone.state_dict(), "mean": torch.tensor(mean), "std": torch.tensor(std),
                "w": torch.tensor(w), "b": b, "threshold": thr}, OUT_PATH)
    print("saved", OUT_PATH)


if __name__ == "__main__":
    main()