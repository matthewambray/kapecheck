"""
Reusable training script for KapeCheck's two CNN models (bean type and
defect classification). Uses transfer learning: starts from a MobileNetV2
already trained on ImageNet, and fine-tunes it on our own dataset.

Version 2: unlike the first version (which froze the entire pretrained
network and only trained a new final layer), this version also unfreezes
the last few feature blocks so the model can adapt some of its deeper
visual features to real coffee beans, not just rely on generic ImageNet
features plus a single new layer. This is meant to fix poor generalization
to photos from outside the original training dataset's style/source.

Usage (run from inside the ml/ folder, with the backend's venv active):

    python train_model.py --data datasets/bean_type --output models/bean_type_model.pth --epochs 15
    python train_model.py --data datasets/defect --output models/defect_model.pth --epochs 15
"""

import argparse
import os

import torch
import torch.nn as nn
from torch.utils.data import DataLoader, random_split
from torchvision import datasets, transforms
from torchvision.models import mobilenet_v2, MobileNet_V2_Weights


def build_dataloaders(data_dir, batch_size=32, val_split=0.2):
    normalize = transforms.Normalize(
        mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]
    )

    train_transform = transforms.Compose([
        transforms.RandomResizedCrop(224, scale=(0.7, 1.0)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(20),
        transforms.ColorJitter(brightness=0.4, contrast=0.4, saturation=0.4, hue=0.05),
        transforms.RandomGrayscale(p=0.15),
        transforms.ToTensor(),
        normalize,
    ])

    val_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        normalize,
    ])

    full_dataset = datasets.ImageFolder(data_dir, transform=train_transform)
    class_names = full_dataset.classes

    val_size = int(len(full_dataset) * val_split)
    train_size = len(full_dataset) - val_size
    train_dataset, val_dataset = random_split(
        full_dataset, [train_size, val_size],
        generator=torch.Generator().manual_seed(42),
    )
    val_dataset.dataset.transform = val_transform

    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False)

    return train_loader, val_loader, class_names, full_dataset


def compute_class_weights(dataset, class_names):
    counts = [0] * len(class_names)
    for _, label in dataset.samples:
        counts[label] += 1

    total = sum(counts)
    weights = [total / (len(class_names) * count) for count in counts]

    print("Class counts and computed weights:")
    for name, count, weight in zip(class_names, counts, weights):
        print(f"  {name}: {count} images, weight={weight:.3f}")

    return torch.tensor(weights, dtype=torch.float32)


def build_model(num_classes, unfreeze_last_n_blocks=3):
    weights = MobileNet_V2_Weights.DEFAULT
    model = mobilenet_v2(weights=weights)

    # Freeze everything first...
    for param in model.features.parameters():
        param.requires_grad = False

    # ...then unfreeze just the last few feature blocks, so the network
    # can adapt some of its deeper, more specific visual features to real
    # coffee beans, instead of relying purely on generic ImageNet features
    # plus one new linear layer.
    feature_blocks = list(model.features.children())
    for block in feature_blocks[-unfreeze_last_n_blocks:]:
        for param in block.parameters():
            param.requires_grad = True

    in_features = model.classifier[1].in_features
    # Increased dropout (from MobileNetV2's default 0.2 to 0.5) — dropout
    # randomly "turns off" some neurons during training, which forces the
    # network to not over-rely on any single feature (like a specific
    # background color or lighting pattern it saw repeatedly).
    model.classifier[0] = nn.Dropout(p=0.5)
    model.classifier[1] = nn.Linear(in_features, num_classes)
    # The new classifier layer is always trainable.
    for param in model.classifier.parameters():
        param.requires_grad = True

    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    total = sum(p.numel() for p in model.parameters())
    print(f"Training {trainable:,} of {total:,} parameters ({trainable/total:.1%})")

    return model


def train(model, train_loader, val_loader, class_weights, epochs, device, lr):
    model = model.to(device)
    class_weights = class_weights.to(device)
    criterion = nn.CrossEntropyLoss(weight=class_weights)

    # Only parameters with requires_grad=True get trained — frozen layers
    # are automatically excluded here.
    trainable_params = filter(lambda p: p.requires_grad, model.parameters())
    # weight_decay adds a penalty for large weight values, discouraging
    # the model from fitting overly specific, narrow patterns — another
    # standard tool against overfitting on a small dataset.
    optimizer = torch.optim.Adam(trainable_params, lr=lr, weight_decay=1e-4)

    best_val_accuracy = 0.0
    best_state_dict = None

    for epoch in range(epochs):
        model.train()
        running_loss = 0.0
        correct = 0
        total = 0

        for images, labels in train_loader:
            images, labels = images.to(device), labels.to(device)

            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()

            running_loss += loss.item() * images.size(0)
            _, predicted = torch.max(outputs, 1)
            correct += (predicted == labels).sum().item()
            total += labels.size(0)

        train_loss = running_loss / total
        train_accuracy = correct / total
        val_accuracy = evaluate(model, val_loader, device)

        print(
            f"Epoch {epoch + 1}/{epochs} — "
            f"train_loss: {train_loss:.4f}, train_acc: {train_accuracy:.3f}, "
            f"val_acc: {val_accuracy:.3f}"
        )

        if val_accuracy > best_val_accuracy:
            best_val_accuracy = val_accuracy
            best_state_dict = model.state_dict()

    print(f"\nBest validation accuracy: {best_val_accuracy:.3f}")
    return best_state_dict


def evaluate(model, val_loader, device):
    model.eval()
    correct = 0
    total = 0
    with torch.no_grad():
        for images, labels in val_loader:
            images, labels = images.to(device), labels.to(device)
            outputs = model(images)
            _, predicted = torch.max(outputs, 1)
            correct += (predicted == labels).sum().item()
            total += labels.size(0)
    return correct / total


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--epochs", type=int, default=15)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--lr", type=float, default=0.0003,
                         help="Lower than before (was 0.001) since we're now "
                              "fine-tuning pretrained weights, not just training "
                              "a fresh layer — a high LR could damage them.")
    parser.add_argument("--unfreeze-blocks", type=int, default=1,
                         help="How many of MobileNetV2's last feature blocks to "
                              "unfreeze and fine-tune.")
    args = parser.parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")

    train_loader, val_loader, class_names, full_dataset = build_dataloaders(
        args.data, batch_size=args.batch_size
    )
    print(f"Classes found: {class_names}")

    class_weights = compute_class_weights(full_dataset, class_names)
    model = build_model(num_classes=len(class_names), unfreeze_last_n_blocks=args.unfreeze_blocks)

    best_state_dict = train(model, train_loader, val_loader, class_weights, args.epochs, device, args.lr)

    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    torch.save({
        "model_state_dict": best_state_dict,
        "class_names": class_names,
    }, args.output)
    print(f"\nSaved trained model to {args.output}")


if __name__ == "__main__":
    main()