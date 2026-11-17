import os
import torch
import torch.nn as nn
from torchvision.models import mobilenet_v2

# The ml/models folder sits one level up from backend/, alongside it.
MODELS_DIR = os.path.join(os.path.dirname(__file__), "..", "ml", "models")


def _build_architecture(num_classes):
    """Must exactly match the architecture used in train_model.py, or
    PyTorch won't be able to load the saved weights correctly.
    weights=None here because we're about to load OUR OWN trained
    weights right after — no need to re-download ImageNet weights."""
    model = mobilenet_v2(weights=None)
    in_features = model.classifier[1].in_features
    model.classifier[1] = nn.Linear(in_features, num_classes)
    return model


def load_model(filename):
    path = os.path.join(MODELS_DIR, filename)
    checkpoint = torch.load(path, map_location="cpu")
    class_names = checkpoint["class_names"]

    model = _build_architecture(num_classes=len(class_names))
    model.load_state_dict(checkpoint["model_state_dict"])
    model.eval()  # inference mode, not training mode

    return model, class_names


# Loaded once, when this module is first imported — not on every request.
bean_type_model, bean_type_classes = load_model("bean_type_v3.pth")
defect_robusta_model, defect_robusta_classes = load_model("defect_robusta.pth")
defect_enhanced_model, defect_enhanced_classes = load_model("defect_model_enhanced.pth")

print(f"Loaded bean type model (v3). Classes: {bean_type_classes}")
print(f"Loaded defect model (robusta). Classes: {defect_robusta_classes}")
print(f"Loaded defect model (enhanced). Classes: {defect_enhanced_classes}")


def predict(model, class_names, image_tensor):
    with torch.no_grad():
        outputs = model(image_tensor)
        probabilities = torch.softmax(outputs, dim=1)[0]
        confidence, predicted_idx = torch.max(probabilities, dim=0)

    predicted_class = class_names[predicted_idx.item()]
    confidence_percentage = round(confidence.item() * 100, 2)
    return predicted_class, confidence_percentage