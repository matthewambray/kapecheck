"""
Checks whether a trained model is looking at the BEAN or only at the background/lighting.

It takes the test images, paints over the middle of each one (where the bean is) with plain
grey, and asks the model to classify what is left. If the model is really using the bean,
it should now be lost: accuracy should drop to about the "always guess the biggest class"
level. If accuracy stays high, the model is using the paper, shadow or lighting.

Run from inside ml/ with the backend venv active:
    python shortcut_check.py models/defect_robusta.pth datasets/defect_split/test
"""
import os
import sys
from collections import Counter

import torch
from PIL import Image, ImageDraw
from torchvision import transforms
from torchvision.models import mobilenet_v2
import torch.nn as nn

ckpt_path, test_dir = sys.argv[1], sys.argv[2]
ck = torch.load(ckpt_path, map_location="cpu")
names = ck["class_names"]
model = mobilenet_v2(weights=None)
model.classifier[1] = nn.Linear(model.classifier[1].in_features, len(names))
model.load_state_dict(ck["model_state_dict"])
model.eval()

tf = transforms.Compose([transforms.Resize((224, 224)), transforms.ToTensor(),
                         transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])])


def mask_centre(img, frac=0.70):
    w, h = img.size
    mw, mh = int(w * frac), int(h * frac)
    x0, y0 = (w - mw) // 2, (h - mh) // 2
    out = img.copy()
    ImageDraw.Draw(out).rectangle([x0, y0, x0 + mw, y0 + mh], fill=(200, 200, 200))
    return out


tot = right_plain = right_masked = 0
sizes = Counter()
per = {n: Counter() for n in names}
for cls in names:
    folder = os.path.join(test_dir, cls)
    for f in sorted(os.listdir(folder)):
        img = Image.open(os.path.join(folder, f)).convert("RGB")
        with torch.no_grad():
            p_plain = names[model(tf(img).unsqueeze(0)).argmax(1).item()]
            p_mask = names[model(tf(mask_centre(img)).unsqueeze(0)).argmax(1).item()]
        tot += 1
        sizes[cls] += 1
        right_plain += p_plain == cls
        right_masked += p_mask == cls
        per[cls][p_mask] += 1

base = max(sizes.values()) / tot
print(f"\nimages: {tot}")
print(f"accuracy with the bean visible : {right_plain / tot:.1%}")
print(f"accuracy with the bean covered : {right_masked / tot:.1%}")
print(f"'always guess the biggest class': {base:.1%}")
print("\nwhat the model says when the bean is covered (rows = true class):")
for cls in names:
    print(f"  {cls:16s} " + ", ".join(f"{k}: {v}" for k, v in per[cls].items()))
print("\nIf 'bean covered' is close to the biggest-class level, the model depends on the bean.")
print("If it is much higher, the model is using the paper, shadow or lighting.")