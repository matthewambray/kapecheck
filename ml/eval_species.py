"""
Per-species test report for the combined defect model.

Test files made by make_defect_combined.py start with ara_ (Arabica) or rob_ (Robusta), so we
can split the test result by species and list every wrong image.

Run from inside ml/ with the backend venv active:
    python eval_species.py models/defect_v4.pth datasets/combined_defect_split/test
"""
import os
import sys

import torch
import torch.nn as nn
from PIL import Image
from torchvision import transforms
from torchvision.models import mobilenet_v2

ckpt_path, test_dir = sys.argv[1], sys.argv[2]
ck = torch.load(ckpt_path, map_location="cpu")
names = ck["class_names"]
model = mobilenet_v2(weights=None)
model.classifier[1] = nn.Linear(model.classifier[1].in_features, len(names))
model.load_state_dict(ck["model_state_dict"])
model.eval()

tf = transforms.Compose([transforms.Resize((224, 224)), transforms.ToTensor(),
                         transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])])

stats = {}      # species -> [total, right]
conf = {}       # species -> {(true, pred): n}
wrong = []
for true in names:
    d = os.path.join(test_dir, true)
    for f in sorted(os.listdir(d)):
        if not f.lower().endswith((".jpg", ".jpeg", ".png")):
            continue
        sp = "Arabica" if f.startswith("ara_") else "Robusta" if f.startswith("rob_") else "Other"
        x = tf(Image.open(os.path.join(d, f)).convert("RGB")).unsqueeze(0)
        with torch.no_grad():
            p = torch.softmax(model(x), 1)[0]
        pred = names[int(p.argmax())]
        s = stats.setdefault(sp, [0, 0])
        s[0] += 1
        s[1] += pred == true
        conf.setdefault(sp, {})
        conf[sp][(true, pred)] = conf[sp].get((true, pred), 0) + 1
        if pred != true:
            wrong.append((sp, true, pred, float(p.max()) * 100, f))

print(f"model: {ckpt_path}   test folder: {test_dir}\n")
for sp, (n, r) in sorted(stats.items()):
    print(f"{sp}: {r}/{n} correct = {r / n:.1%}")
    per = {}
    for (t, pr), c in conf[sp].items():
        a = per.setdefault(t, [0, 0])
        a[0] += c
        a[1] += c if pr == t else 0
    for t in names:
        if t in per:
            print(f"    {t:15s} {per[t][1]}/{per[t][0]}")
print("\nwrong predictions:")
for sp, t, pr, c, f in wrong:
    print(f"  [{sp}] true {t:15s} -> predicted {pr:15s} ({c:.0f}% confident)  {f}")