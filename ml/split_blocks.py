"""
Splits a folder of per-class crops into train / val / test WITHOUT putting photos of the
same bean on both sides of the split.

Photos of one bean are taken one after another, so their file names (IMG<date><time>) are
consecutive. Each class is sorted by file name, cut into blocks of consecutive photos, and
whole blocks are assigned to train, val or test.

Run from inside ml/:
    python split_blocks.py datasets/robusta_defect_wb datasets/defect_split
"""
import os
import random
import shutil
import sys

src, dst = sys.argv[1], sys.argv[2]
BLOCK, SEED = 6, 42
RATIOS = {"train": 0.70, "val": 0.15, "test": 0.15}
EXTS = (".jpg", ".jpeg", ".png")

if os.path.exists(dst):
    sys.exit(f"{dst} already exists. Delete it first so old and new splits don't mix.")

rng = random.Random(SEED)
print(f"{'class':16s} {'train':>6s} {'val':>5s} {'test':>5s}")
for cls in sorted(os.listdir(src)):
    folder = os.path.join(src, cls)
    if not os.path.isdir(folder):
        continue
    files = sorted(f for f in os.listdir(folder) if f.lower().endswith(EXTS))
    blocks = [files[i:i + BLOCK] for i in range(0, len(files), BLOCK)]
    rng.shuffle(blocks)
    total = len(files)
    want = {k: v * total for k, v in RATIOS.items()}
    got = {k: 0 for k in RATIOS}
    assign = {k: [] for k in RATIOS}
    # give every split at least one block first, then fill toward the target ratios
    order = ["test", "val", "train"]
    for k, b in zip(order, blocks[:3]):
        assign[k].append(b)
        got[k] += len(b)
    for b in blocks[3:]:
        k = max(RATIOS, key=lambda s: want[s] - got[s])
        assign[k].append(b)
        got[k] += len(b)
    for k, bl in assign.items():
        os.makedirs(os.path.join(dst, k, cls), exist_ok=True)
        for b in bl:
            for f in b:
                shutil.copy2(os.path.join(folder, f), os.path.join(dst, k, cls, f))
    print(f"{cls:16s} {got['train']:6d} {got['val']:5d} {got['test']:5d}")