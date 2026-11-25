"""
Measures how well the CURRENT bean-type model does on an independent
dataset it has never seen (the new Roboflow arabica/robusta download).
This is the first honest generalization number we can get, since the
earlier 99%+ validation scores came from the same narrow source.

Run from inside the ml/ folder, with the backend's venv active:

    python eval_external.py datasets/extra_macro_test
    python eval_external.py datasets/extra_phone_test
    python eval_external.py datasets/bean_type_holdout models/bean_type_model.pth
"""

import os
import sys
import glob
from collections import defaultdict

import torch
import torch.nn as nn
from PIL import Image
from torchvision import transforms
from torchvision.models import mobilenet_v2

RAW_DIR = "datasets/bean_type_raw2"
MODEL_PATH = "models/bean_type_model.pth"
IMAGE_EXTENSIONS = ("*.jpg", "*.jpeg", "*.png")  # Windows matching is case-insensitive


def map_class(folder_name):
    name = folder_name.lower()
    if "arabica" in name or "arabika" in name:
        return "Arabica"
    if "robusta" in name:
        return "Robusta"
    if "liberica" in name or "liberika" in name:
        return "Liberica"
    return None


def load_model():
    checkpoint = torch.load(MODEL_PATH, map_location="cpu")
    class_names = checkpoint["class_names"]
    model = mobilenet_v2(weights=None)
    model.classifier[1] = nn.Linear(model.classifier[1].in_features, len(class_names))
    model.load_state_dict(checkpoint["model_state_dict"])
    model.eval()
    return model, class_names


def find_images(folder):
    images = []
    for ext in IMAGE_EXTENSIONS:
        images.extend(glob.glob(os.path.join(folder, "**", ext), recursive=True))
    return images


def main():
    global RAW_DIR, MODEL_PATH
    if len(sys.argv) > 1:
        RAW_DIR = sys.argv[1]
    if len(sys.argv) > 2:
        MODEL_PATH = sys.argv[2]
    print(f"Testing {RAW_DIR} with {MODEL_PATH}")
    model, class_names = load_model()
    print(f"Model classes: {class_names}")

    transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
    ])

    # true class -> predicted class -> count
    results = defaultdict(lambda: defaultdict(int))

    for root, dirs, _ in os.walk(RAW_DIR):
        for d in dirs:
            true_class = map_class(d)
            if true_class is None:
                continue
            for path in find_images(os.path.join(root, d)):
                image = Image.open(path).convert("RGB")
                tensor = transform(image).unsqueeze(0)
                with torch.no_grad():
                    pred_idx = model(tensor).argmax(dim=1).item()
                results[true_class][class_names[pred_idx]] += 1

    if not results:
        print(f"No images found under {RAW_DIR}. Check the folder name and layout.")
        return

    print("\nResults on the independent dataset (rows = true class):")
    for true_class, preds in results.items():
        total = sum(preds.values())
        correct = preds.get(true_class, 0)
        print(f"\n{true_class}: {correct}/{total} correct ({correct / total:.1%})")
        for pred_class, count in sorted(preds.items(), key=lambda x: -x[1]):
            print(f"    predicted {pred_class}: {count}")


if __name__ == "__main__":
    main()