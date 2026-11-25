"""
"Is this a coffee bean at all?" check used by /api/classify (version 2).

Uses ml/models/bean_gate.pt, built by ml/build_bean_gate.py: generic ImageNet features of the
bean crop + a small logistic classifier (bean vs not-a-bean). If the file does not exist, the check
is skipped (every image passes) and a warning is printed, so the backend still starts.

Input: the PLAIN crop tensor, to_tensor(crop, equalize=False).
"""
import os

import torch
import torch.nn as nn
from torchvision.models import mobilenet_v2

GATE_PATH = os.path.join(os.path.dirname(__file__), "..", "ml", "models", "bean_gate.pt")

_gate = None
_backbone = None
if os.path.exists(GATE_PATH):
    _gate = torch.load(GATE_PATH, map_location="cpu")
    if "backbone_state" not in _gate:
        print("WARNING: bean_gate.pt is the OLD version 1 file, the not-a-bean check is OFF. "
              "Rebuild it with the new ml/build_bean_gate.py.")
        _gate = None
    else:
        _backbone = mobilenet_v2(weights=None).features
        _backbone.load_state_dict(_gate["backbone_state"])
        _backbone.eval()
        print(f"Loaded bean gate. Threshold: P(bean) >= {_gate['threshold']:.3f}")
else:
    print("WARNING: ml/models/bean_gate.pt not found, the not-a-bean check is OFF.")


def looks_like_bean(plain_tensor):
    """Returns (is_bean, p_bean, threshold)."""
    if _gate is None:
        return True, 1.0, 0.0
    with torch.no_grad():
        f = nn.functional.adaptive_avg_pool2d(_backbone(plain_tensor), 1).flatten(1)[0]
        z = (f - _gate["mean"]) / _gate["std"]
        p = float(torch.sigmoid(z @ _gate["w"] + _gate["b"]))
    return p >= _gate["threshold"], p, _gate["threshold"]