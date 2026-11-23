"""
Stratified, block-wise k-fold cross-validation.

Why: with ~640 images a single train/val/test split gives one number that depends on which few
images landed in the test set. Here EVERY image is tested exactly once, by a model that never
saw it (or its neighbouring photos), and we report the mean and spread over the folds.

  * Stratified: every class is cut into blocks of 6 consecutive photos (same as split_blocks.py),
    the blocks of each class are dealt out evenly over the folds.
  * Grouped: whole blocks stay together, so near-identical photos of one bean never sit on both
    sides of a split.
  * For fold k: test = fold k, validation (early stopping only) = fold k+1, train = the rest.
  * Same model and settings as train_early.py. This is an EVALUATION: nothing is deployed from it.

Run from inside ml/ with the backend venv active (takes a while on CPU, ~5 trainings):
    python cv_blocks.py --data datasets/combined_defect_raw --out models/cv_defect
    python cv_blocks.py --data datasets/bean_type_raw3 --equalize --out models/cv_bean_type
"""
import argparse
import copy
import csv
import os
import random

BLOCK = 6
EXTS = (".jpg", ".jpeg", ".png")


def make_folds(data_dir, folds, seed=42):
    """-> (class_names, items) where items = [(path, label, fold)]; blocks dealt round-robin per class."""
    names = sorted(d for d in os.listdir(data_dir) if os.path.isdir(os.path.join(data_dir, d)))
    rng = random.Random(seed)
    items = []
    for label, cls in enumerate(names):
        folder = os.path.join(data_dir, cls)
        files = sorted(f for f in os.listdir(folder) if f.lower().endswith(EXTS))
        blocks = [files[i:i + BLOCK] for i in range(0, len(files), BLOCK)]
        rng.shuffle(blocks)
        for i, b in enumerate(blocks):
            for f in b:
                items.append((os.path.join(folder, f), label, i % folds))
    return names, items


def main():
    import numpy as np
    import torch
    import torch.nn as nn
    from PIL import Image
    from torch.utils.data import DataLoader, Dataset

    from train_model import build_model
    from train_split import TRAIN_TF, EVAL_TF
    from equalize_brightness import equalize_brightness

    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, help="folder with one sub-folder per class (all images)")
    ap.add_argument("--out", required=True, help="output prefix, e.g. models/cv_defect")
    ap.add_argument("--folds", type=int, default=5)
    ap.add_argument("--epochs", type=int, default=40)
    ap.add_argument("--patience", type=int, default=8)
    ap.add_argument("--batch-size", type=int, default=16)
    ap.add_argument("--lr", type=float, default=0.0003)
    ap.add_argument("--unfreeze-blocks", type=int, default=2)
    ap.add_argument("--equalize", action="store_true",
                    help="equalize every image's brightness first (use for the bean-type model)")
    a = ap.parse_args()

    names, items = make_folds(a.data, a.folds)
    print(f"classes {names}; {len(items)} images; {a.folds} folds")
    for k in range(a.folds):
        print(f"  fold {k}: " + ", ".join(
            f"{n} {sum(1 for _, l, f in items if f == k and l == i)}" for i, n in enumerate(names)))

    class DS(Dataset):
        def __init__(self, rows, tf):
            self.rows, self.tf = rows, tf

        def __len__(self):
            return len(self.rows)

        def __getitem__(self, i):
            p, y, _ = self.rows[i]
            img = Image.open(p).convert("RGB")
            if a.equalize:
                img = equalize_brightness(img)
            return self.tf(img), y

    def run_epoch_eval(model, loader, crit):
        model.eval()
        loss_sum = seen = 0
        preds = []
        with torch.no_grad():
            for x, y in loader:
                out = model(x)
                loss_sum += crit(out, y).item() * len(y)
                seen += len(y)
                preds += out.argmax(1).tolist()
        return loss_sum / seen, preds

    oof = {}       # path -> predicted label
    fold_acc = []
    for k in range(a.folds):
        torch.manual_seed(42 + k)
        te = [r for r in items if r[2] == k]
        va = [r for r in items if r[2] == (k + 1) % a.folds]
        tr = [r for r in items if r[2] not in (k, (k + 1) % a.folds)]
        counts = [sum(1 for r in tr if r[1] == i) for i in range(len(names))]
        w = torch.tensor([len(tr) / (len(names) * max(c, 1)) for c in counts], dtype=torch.float32)
        model = build_model(len(names), unfreeze_last_n_blocks=a.unfreeze_blocks)
        crit = nn.CrossEntropyLoss(weight=w)
        opt = torch.optim.Adam([p for p in model.parameters() if p.requires_grad], lr=a.lr, weight_decay=1e-4)
        sched = torch.optim.lr_scheduler.ReduceLROnPlateau(opt, mode="min", factor=0.5, patience=3)
        tl = DataLoader(DS(tr, TRAIN_TF), batch_size=a.batch_size, shuffle=True)
        vl = DataLoader(DS(va, EVAL_TF), batch_size=a.batch_size)
        sl = DataLoader(DS(te, EVAL_TF), batch_size=a.batch_size)

        best, best_ep, best_state, bad = float("inf"), 0, None, 0
        for ep in range(1, a.epochs + 1):
            model.train()
            for x, y in tl:
                opt.zero_grad()
                crit(model(x), y).backward()
                opt.step()
            vloss, _ = run_epoch_eval(model, vl, crit)
            sched.step(vloss)
            if vloss < best - 0.001:
                best, best_ep, bad = vloss, ep, 0
                best_state = copy.deepcopy(model.state_dict())
            else:
                bad += 1
                if bad >= a.patience:
                    break
        model.load_state_dict(best_state)
        _, preds = run_epoch_eval(model, sl, crit)
        right = sum(int(p == r[1]) for p, r in zip(preds, te))
        for p, r in zip(preds, te):
            oof[r[0]] = p
        fold_acc.append(right / len(te))
        print(f"fold {k}: train {len(tr)}, val {len(va)}, test {len(te)} | best epoch {best_ep} "
              f"(stopped at {ep}) | test accuracy {right}/{len(te)} = {right / len(te):.1%}", flush=True)

    # ---------- summary over all images (each tested once, by a model that never saw it) ----------
    y_true = [l for _, l, _ in items]
    y_pred = [oof[p] for p, _, _ in items]
    acc = np.mean([t == p for t, p in zip(y_true, y_pred)])
    print("\n=========== cross-validation summary ===========")
    print(f"fold accuracies: {', '.join(f'{x:.1%}' for x in fold_acc)}")
    print(f"mean {np.mean(fold_acc):.1%}  +/- {np.std(fold_acc):.1%} (std over folds)   "
          f"min {min(fold_acc):.1%}  max {max(fold_acc):.1%}")
    print(f"pooled accuracy over all {len(items)} images: {acc:.1%}")
    cm = np.zeros((len(names), len(names)), int)
    for t, p in zip(y_true, y_pred):
        cm[t, p] += 1
    print("\nper-class recall / precision:")
    for i, n in enumerate(names):
        rec = cm[i, i] / max(cm[i].sum(), 1)
        prec = cm[i, i] / max(cm[:, i].sum(), 1)
        print(f"  {n:16s} recall {rec:6.1%} ({cm[i, i]}/{cm[i].sum()})   precision {prec:6.1%}")
    print("\nconfusion matrix (rows = true, columns = predicted):")
    print("                 " + " ".join(f"{n[:9]:>9s}" for n in names))
    for i, n in enumerate(names):
        print(f"  {n[:14]:14s} " + " ".join(f"{v:9d}" for v in cm[i]))
    species = {}
    for (p, l, _), pr in zip(items, y_pred):
        b = os.path.basename(p)
        sp = "Arabica" if b.startswith("ara_") else "Robusta" if b.startswith("rob_") else None
        if sp:
            s = species.setdefault(sp, [0, 0])
            s[0] += 1
            s[1] += int(l == pr)
    for sp, (n, r) in species.items():
        print(f"{sp}: {r}/{n} = {r / n:.1%}")

    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    with open(a.out + "_oof.csv", "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["image", "true", "predicted", "fold"])
        for (p, l, fo), pr in zip(items, y_pred):
            wr.writerow([p, names[l], names[pr], fo])
    print(f"\nsaved {a.out}_oof.csv (every image's out-of-fold prediction)")


if __name__ == "__main__":
    main()