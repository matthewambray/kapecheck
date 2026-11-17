"""
Grad-CAM (Gradient-weighted Class Activation Mapping) for MobileNetV2.
Generates visual heatmaps explaining which image regions (bean surface, crease, defect spots, or background)
drove the model's classification decision.

Usage:
    python ml/gradcam.py --model ml/models/bean_type_v3.pth --image ml/datasets/bean_type_split3/test/Arabica/some_bean.jpg --output heatmap.png
    python ml/gradcam.py --model ml/models/defect_robusta.pth --dir ml/datasets/defect_split/test --output-dir ml/gradcam_results
"""

import argparse
import os
import glob
import cv2
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from torchvision import transforms

from train_model import build_model

NORM_MEAN = [0.485, 0.456, 0.406]
NORM_STD = [0.229, 0.224, 0.225]

EVAL_TRANSFORM = transforms.Compose([
    transforms.ToPILImage(),
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=NORM_MEAN, std=NORM_STD)
])


class GradCAM:
    def __init__(self, model, target_layer):
        self.model = model
        self.target_layer = target_layer
        self.gradients = None
        self.activations = None

        self.target_layer.register_forward_hook(self._save_activation)
        self.target_layer.register_full_backward_hook(self._save_gradient)

    def _save_activation(self, module, input, output):
        self.activations = output.detach()

    def _save_gradient(self, module, grad_input, grad_output):
        self.gradients = grad_output[0].detach()

    def generate(self, input_tensor, target_class=None):
        self.model.eval()
        output = self.model(input_tensor)

        if target_class is None:
            target_class = output.argmax(dim=1).item()

        score = output[0, target_class]
        self.model.zero_grad()
        score.backward()

        weights = self.gradients.mean(dim=(2, 3), keepdim=True)
        cam = (weights * self.activations).sum(dim=1, keepdim=True)
        cam = F.relu(cam)

        cam = cam.squeeze().cpu().numpy()
        cam = cv2.resize(cam, (224, 224))
        cam = cam - np.min(cam)
        cam = cam / (np.max(cam) + 1e-8)
        return cam, target_class, F.softmax(output, dim=1)[0, target_class].item()


def overlay_heatmap(image_bgr, heatmap, alpha=0.5):
    heatmap_colored = cv2.applyColorMap(np.uint8(255 * heatmap), cv2.COLORMAP_JET)
    overlay = cv2.addWeighted(image_bgr, 1 - alpha, heatmap_colored, alpha, 0)
    return overlay


def process_image(image_path, model, gradcam, class_names, device):
    img_bgr = cv2.imread(image_path)
    if img_bgr is None:
        return None
    img_bgr = cv2.resize(img_bgr, (224, 224))
    img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)

    tensor = EVAL_TRANSFORM(img_rgb).unsqueeze(0).to(device)
    tensor.requires_grad = True

    heatmap, pred_class_idx, confidence = gradcam.generate(tensor)
    pred_class = class_names[pred_class_idx]

    overlay = overlay_heatmap(img_bgr, heatmap)

    # Side-by-side layout: [ Original | Heatmap Overlay ]
    combined = np.hstack([img_bgr, overlay])

    # Add text annotation
    label_text = f"Pred: {pred_class} ({confidence:.1%})"
    cv2.putText(combined, label_text, (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

    return combined, pred_class, confidence


def load_checkpoint(model_path, device):
    checkpoint = torch.load(model_path, map_location=device)
    class_names = checkpoint["class_names"]
    model = build_model(len(class_names))
    model.load_state_dict(checkpoint["model_state_dict"])
    model.to(device)
    model.eval()
    return model, class_names


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True, help="Path to trained model .pth file")
    parser.add_argument("--image", help="Single image file path")
    parser.add_argument("--dir", help="Directory containing sample images or class subfolders")
    parser.add_argument("--output", help="Output file path for single image mode")
    parser.add_argument("--output-dir", default="gradcam_outputs", help="Output directory for batch mode")
    args = parser.parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model, class_names = load_checkpoint(args.model, device)

    # Target last feature layer of MobileNetV2
    target_layer = model.features[-1]
    gradcam = GradCAM(model, target_layer)

    if args.image:
        result, pred_class, conf = process_image(args.image, model, gradcam, class_names, device)
        out_path = args.output or "gradcam_output.png"
        cv2.imwrite(out_path, result)
        print(f"Saved Grad-CAM heatmap to {out_path} (Predicted: {pred_class}, Conf: {conf:.1%})")

    elif args.dir:
        os.makedirs(args.output_dir, exist_ok=True)
        img_paths = glob.glob(os.path.join(args.dir, "**", "*.jpg"), recursive=True) + \
                    glob.glob(os.path.join(args.dir, "**", "*.png"), recursive=True)

        print(f"Processing {len(img_paths)} images from {args.dir}...")
        for p in img_paths:
            res = process_image(p, model, gradcam, class_names, device)
            if res is None:
                continue
            combined, pred_class, conf = res
            rel_dir = os.path.relpath(os.path.dirname(p), args.dir)
            out_sub = os.path.join(args.output_dir, rel_dir)
            os.makedirs(out_sub, exist_ok=True)
            fname = f"{os.path.splitext(os.path.basename(p))[0]}_gradcam_{pred_class}.png"
            cv2.imwrite(os.path.join(out_sub, fname), combined)

        print(f"Saved all Grad-CAM heatmaps to {args.output_dir}/")
    else:
        print("Please specify --image or --dir")


if __name__ == "__main__":
    main()
