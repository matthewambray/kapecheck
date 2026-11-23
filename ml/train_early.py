"""
Like train_split.py, but with EARLY STOPPING and learning curves, so you can show whether
the model is under-fitting, over-fitting, or fitting well.

What it does
  * trains for up to --epochs (default 50) and stops when the VALIDATION LOSS has not
    improved for --patience epochs (default 8);
  * keeps the weights from the epoch with the lowest validation loss;
  * lowers the learning rate when validation loss stalls (ReduceLROnPlateau);
  * saves a CSV of every epoch and a PNG of the loss / accuracy curves next to the model;
  * prints a plain-language diagnosis (under-fit / over-fit / good fit);
  * evaluates on the TEST set once, at the end (same report as train_split.py).

Run from inside ml/ with the backend venv active:
    python train_early.py --data datasets/bean_type_split3 --output models/bean_type_v4.pth
    python train_early.py --data datasets/defect_split    --output models/defect_v4.pth

(for the PNG:  pip install matplotlib   - training still works without it)
"""
import argparse
import copy
import csv
import os

import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from torchvision import datasets

from train_model import build_model, compute_class_weights
from train_split import TRAIN_TF, EVAL_TF, predict_all, report


def evaluate(model, loader, crit, device):
    """Returns (loss, accuracy) on a loader."""
    model.eval()
    loss_sum = seen = right = 0
    with torch.no_grad():
        for x, y in loader:
            x, y = x.to(device), y.to(device)
            out = model(x)
            loss_sum += crit(out, y).item() * len(y)
            seen += len(y)
            right += (out.argmax(1) == y).sum().item()
    return loss_sum / seen, right / seen


def diagnose(history, best_epoch):
    h = history[best_epoch - 1]
    gap = h["train_acc"] - h["val_acc"]
    print("\n--- fit diagnosis (at the best epoch) ---")
    print(f"best epoch {best_epoch}: train loss {h['train_loss']:.3f}, val loss {h['val_loss']:.3f}, "
          f"train acc {h['train_acc']:.1%}, val acc {h['val_acc']:.1%} (gap {gap:+.1%})")
    if h["val_acc"] < 0.80 and h["train_acc"] < 0.85:
        print("UNDER-FITTING: both training and validation accuracy are low. The model has not "
              "learned the task well: more data, more unfrozen blocks, or more epochs may help.")
    elif gap > 0.10:
        print("OVER-FITTING: training accuracy is much higher than validation accuracy. The model "
              "is memorising the training images: more data, stronger augmentation or more "
              "dropout may help.")
    else:
        print("GOOD FIT: training and validation accuracy are high and close together.")
    last = history[-1]
    if last["val_loss"] > h["val_loss"] * 1.2:
        print("Validation loss rose after the best epoch, which is the sign of over-fitting that "
              "early stopping prevented.")


def save_curves(history, best_epoch, path):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not installed, skipping the PNG (pip install matplotlib to get it).")
        return
    ep = [h["epoch"] for h in history]
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    ax[0].plot(ep, [h["train_loss"] for h in history], label="training loss")
    ax[0].plot(ep, [h["val_loss"] for h in history], label="validation loss")
    ax[1].plot(ep, [h["train_acc"] for h in history], label="training accuracy")
    ax[1].plot(ep, [h["val_acc"] for h in history], label="validation accuracy")
    for a, t in zip(ax, ("Loss", "Accuracy")):
        a.axvline(best_epoch, color="grey", linestyle="--", label=f"best epoch ({best_epoch})")
        a.set_xlabel("epoch")
        a.set_title(t)
        a.legend()
        a.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"saved curves to {path}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--epochs", type=int, default=50, help="maximum number of epochs")
    ap.add_argument("--patience", type=int, default=8, help="stop after this many epochs without a better validation loss")
    ap.add_argument("--min-delta", type=float, default=0.001, help="smallest validation-loss drop that counts as better")
    ap.add_argument("--batch-size", type=int, default=16)
    ap.add_argument("--lr", type=float, default=0.0003)
    ap.add_argument("--unfreeze-blocks", type=int, default=2)
    a = ap.parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    tr = datasets.ImageFolder(os.path.join(a.data, "train"), TRAIN_TF)
    va = datasets.ImageFolder(os.path.join(a.data, "val"), EVAL_TF)
    te = datasets.ImageFolder(os.path.join(a.data, "test"), EVAL_TF)
    assert tr.classes == va.classes == te.classes, "train/val/test have different class folders"
    names = tr.classes
    print(f"classes: {names}; train {len(tr)}, val {len(va)}, test {len(te)} images")

    tl = DataLoader(tr, batch_size=a.batch_size, shuffle=True)
    vl = DataLoader(va, batch_size=a.batch_size)
    sl = DataLoader(te, batch_size=a.batch_size)

    weights = compute_class_weights(tr, names).to(device)
    model = build_model(len(names), unfreeze_last_n_blocks=a.unfreeze_blocks).to(device)
    crit = nn.CrossEntropyLoss(weight=weights)
    opt = torch.optim.Adam([p for p in model.parameters() if p.requires_grad],
                           lr=a.lr, weight_decay=1e-4)
    sched = torch.optim.lr_scheduler.ReduceLROnPlateau(opt, mode="min", factor=0.5, patience=3)

    history = []
    best_loss, best_epoch, best_state, bad = float("inf"), 0, None, 0
    for ep in range(1, a.epochs + 1):
        model.train()
        loss_sum = seen = right = 0
        for x, y in tl:
            x, y = x.to(device), y.to(device)
            opt.zero_grad()
            out = model(x)
            loss = crit(out, y)
            loss.backward()
            opt.step()
            loss_sum += loss.item() * len(y)
            seen += len(y)
            right += (out.argmax(1) == y).sum().item()
        vloss, vacc = evaluate(model, vl, crit, device)
        sched.step(vloss)
        row = {"epoch": ep, "train_loss": loss_sum / seen, "train_acc": right / seen,
               "val_loss": vloss, "val_acc": vacc, "lr": opt.param_groups[0]["lr"]}
        history.append(row)
        mark = ""
        if vloss < best_loss - a.min_delta:
            best_loss, best_epoch, bad = vloss, ep, 0
            best_state = copy.deepcopy(model.state_dict())
            mark = "  <- best"
        else:
            bad += 1
        print(f"epoch {ep}/{a.epochs}  train_loss {row['train_loss']:.3f}  train_acc {row['train_acc']:.3f}  "
              f"val_loss {vloss:.3f}  val_acc {vacc:.3f}{mark}")
        if bad >= a.patience:
            print(f"\nEARLY STOPPING at epoch {ep}: no validation-loss improvement for {a.patience} epochs.")
            break
    else:
        print(f"\nReached the maximum of {a.epochs} epochs without early stopping "
              "(validation loss was still improving: consider a higher --epochs).")

    model.load_state_dict(best_state)
    diagnose(history, best_epoch)

    out_dir = os.path.dirname(a.output) or "."
    os.makedirs(out_dir, exist_ok=True)
    base = os.path.splitext(a.output)[0]
    with open(base + "_history.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(history[0].keys()))
        w.writeheader()
        w.writerows(history)
    save_curves(history, best_epoch, base + "_curves.png")

    preds, labels = predict_all(model, sl, device)
    report(preds, labels, names)

    torch.save({"model_state_dict": best_state, "class_names": names,
                "best_epoch": best_epoch, "epochs_run": len(history)}, a.output)
    print(f"\nsaved {a.output}, {base}_history.csv")


if __name__ == "__main__":
    main()