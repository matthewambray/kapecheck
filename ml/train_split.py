"""
Trains one MobileNetV2 classifier on a train/val/test split made by split_blocks.py and
reports accuracy, precision, recall and a confusion matrix on the TEST images.

Differences from train_model.py (which it imports build_model / compute_class_weights from):
  * augmentation really is applied to the training images only (separate datasets);
  * the best-validation weights are really saved (a copy is kept);
  * the test set is only used once, at the end.

Run from inside ml/ with the backend venv active:
    python train_split.py --data datasets/defect_split --output models/defect_robusta.pth
"""
import argparse
import copy
import json
import os

import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from torchvision import datasets, transforms
import matplotlib.pyplot as plt

from train_model import build_model, compute_class_weights

NORM = transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
TRAIN_TF = transforms.Compose([
    transforms.RandomResizedCrop(224, scale=(0.7, 1.0)),
    transforms.RandomHorizontalFlip(),
    transforms.RandomVerticalFlip(),
    transforms.RandomRotation(180),
    transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.1),
    transforms.ToTensor(),
    NORM,
])
EVAL_TF = transforms.Compose([transforms.Resize((224, 224)), transforms.ToTensor(), NORM])


def predict_all(model, loader, device):
    model.eval()
    preds, labels = [], []
    with torch.no_grad():
        for x, y in loader:
            preds += model(x.to(device)).argmax(1).cpu().tolist()
            labels += y.tolist()
    return preds, labels


def report(preds, labels, names, output_base=None):
    n = len(names)
    cm = [[0] * n for _ in range(n)]
    for p, t in zip(preds, labels):
        cm[t][p] += 1
    correct = sum(cm[i][i] for i in range(n))
    acc = correct / len(labels)
    print(f"\nTEST accuracy: {acc:.1%}  ({correct}/{len(labels)} images)")
    print(f"{'class':16s} {'precision':>9s} {'recall':>7s} {'F1':>6s} {'images':>7s}")
    precs = []
    class_stats = {}
    for i, name in enumerate(names):
        tp = cm[i][i]
        fp = sum(cm[r][i] for r in range(n)) - tp
        fn = sum(cm[i]) - tp
        p = tp / (tp + fp) if tp + fp else 0.0
        r = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * p * r / (p + r) if p + r else 0.0
        precs.append(p)
        print(f"{name:16s} {p:9.1%} {r:7.1%} {f1:6.1%} {sum(cm[i]):7d}")
        class_stats[name] = {"precision": p, "recall": r, "f1": f1, "count": sum(cm[i])}

    macro_p = sum(precs) / n
    print(f"macro-average precision: {macro_p:.1%}")
    print("\nconfusion matrix (rows = true class, columns = predicted):")
    print(" " * 16 + " ".join(f"{nm[:9]:>9s}" for nm in names))
    for i, name in enumerate(names):
        print(f"{name:16s}" + " ".join(f"{v:9d}" for v in cm[i]))

    if output_base:
        with open(f"{output_base}_test_stats.json", "w") as f:
            json.dump({
                "test_accuracy": acc,
                "macro_precision": macro_p,
                "class_stats": class_stats,
                "confusion_matrix": cm,
                "class_names": names
            }, f, indent=2)


def plot_curves(history, output_base):
    epochs = range(1, len(history["train_loss"]) + 1)

    plt.figure(figsize=(12, 5))

    # Loss plot
    plt.subplot(1, 2, 1)
    plt.plot(epochs, history["train_loss"], "b-", label="Training Loss")
    plt.plot(epochs, history["val_loss"], "r-", label="Validation Loss")
    plt.title("Training and Validation Loss")
    plt.xlabel("Epochs")
    plt.ylabel("Loss")
    plt.legend()
    plt.grid(True)

    # Accuracy plot
    plt.subplot(1, 2, 2)
    plt.plot(epochs, history["train_acc"], "b-", label="Training Acc")
    plt.plot(epochs, history["val_acc"], "r-", label="Validation Acc")
    plt.title("Training and Validation Accuracy")
    plt.xlabel("Epochs")
    plt.ylabel("Accuracy")
    plt.legend()
    plt.grid(True)

    plt.tight_layout()
    plt.savefig(f"{output_base}_curves.png")
    print(f"Learning curves saved to {output_base}_curves.png")
    plt.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--epochs", type=int, default=50)
    ap.add_argument("--patience", type=int, default=8, help="Early stopping patience")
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

    history = {"train_loss": [], "train_acc": [], "val_loss": [], "val_acc": []}
    best_acc, best_state = -1.0, None
    no_improve_epochs = 0

    output_base = os.path.splitext(a.output)[0]

    for ep in range(a.epochs):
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

        # Validation
        model.eval()
        val_loss_sum = val_seen = val_right = 0
        with torch.no_grad():
            for x, y in vl:
                x, y = x.to(device), y.to(device)
                out = model(x)
                val_loss = crit(out, y)
                val_loss_sum += val_loss.item() * len(y)
                val_seen += len(y)
                val_right += (out.argmax(1) == y).sum().item()

        tloss, tacc = loss_sum / seen, right / seen
        vloss, vacc = val_loss_sum / val_seen, val_right / val_seen

        history["train_loss"].append(tloss)
        history["train_acc"].append(tacc)
        history["val_loss"].append(vloss)
        history["val_acc"].append(vacc)

        print(f"epoch {ep + 1}/{a.epochs}  train_loss {tloss:.3f}  train_acc {tacc:.3f}  "
              f"val_loss {vloss:.3f}  val_acc {vacc:.3f}")

        if vacc > best_acc:
            best_acc, best_state = vacc, copy.deepcopy(model.state_dict())
            no_improve_epochs = 0
            # Save periodic checkpoint
            torch.save({"model_state_dict": best_state, "class_names": names}, a.output)
        else:
            no_improve_epochs += 1
            if no_improve_epochs >= a.patience:
                print(f"\nEarly stopping triggered after {ep + 1} epochs (no improvement in {a.patience} epochs)")
                break

    model.load_state_dict(best_state)
    print(f"\nbest validation accuracy: {best_acc:.1%} (weights from that epoch are used)")

    plot_curves(history, output_base)
    with open(f"{output_base}_history.json", "w") as f:
        json.dump(history, f, indent=2)

    preds, labels = predict_all(model, sl, device)
    report(preds, labels, names, output_base=output_base)

    os.makedirs(os.path.dirname(a.output) or ".", exist_ok=True)
    torch.save({"model_state_dict": best_state, "class_names": names}, a.output)
    print(f"\nsaved final model and plots to {os.path.dirname(a.output) or '.'}")


if __name__ == "__main__":
    main()