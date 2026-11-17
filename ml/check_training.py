"""
Shows how a saved KapeCheck model was trained, by comparing it with the original
ImageNet MobileNetV2 it started from.

Run from inside ml/ with the backend venv active:

    python check_training.py models/bean_type_model.pth models/defect_model.pth

A feature block whose weights are IDENTICAL to ImageNet's was frozen during training.
A block whose weights CHANGED was fine-tuned (unfrozen).
(Epochs and learning rate are not stored in the file; check your training output or notes.)
"""
import os
import sys
import time

import torch
from torchvision.models import mobilenet_v2, MobileNet_V2_Weights

base = mobilenet_v2(weights=MobileNet_V2_Weights.DEFAULT)
base_params = dict(base.named_parameters())
n_blocks = len(base.features)

for path in sys.argv[1:]:
    ck = torch.load(path, map_location="cpu")
    sd = ck["model_state_dict"]
    changed = set()
    for name, p in base_params.items():
        if not name.startswith("features."):
            continue
        if name in sd and not torch.equal(sd[name].float(), p.detach().float()):
            changed.add(int(name.split(".")[1]))
    print(f"\n{path}")
    print(f"  saved: {time.strftime('%Y-%m-%d %H:%M', time.localtime(os.path.getmtime(path)))}")
    print(f"  classes: {ck['class_names']}")
    if not changed:
        print(f"  feature blocks fine-tuned: none (all {n_blocks} frozen, only the final layer was trained)")
    else:
        print(f"  feature blocks fine-tuned: {sorted(changed)} ({len(changed)} of {n_blocks})")