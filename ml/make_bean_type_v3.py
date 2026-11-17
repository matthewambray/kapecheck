"""
Builds the bean-type dataset (Arabica vs Robusta) from the two cut-out folders.

Every defect class of a species goes into ONE species folder, because bean type does not
depend on the defect. File names are kept unchanged so photos of the same bean stay next to
each other when split_blocks.py sorts them.

Run from inside ml/ with the backend venv active:
    python make_bean_type_v3.py datasets/arabica_cut datasets/robusta_defect_wb datasets/bean_type_raw
"""
import os
import shutil
import sys

arabica, robusta, out = sys.argv[1], sys.argv[2], sys.argv[3]
EXTS = (".jpg", ".jpeg", ".png")

if os.path.exists(out):
    sys.exit(f"{out} already exists. Delete it first so old and new files don't mix.")

for species, src in (("Arabica", arabica), ("Robusta", robusta)):
    dst = os.path.join(out, species)
    os.makedirs(dst)
    seen = {}
    for cls in sorted(os.listdir(src)):
        folder = os.path.join(src, cls)
        if not os.path.isdir(folder):
            continue
        n = 0
        for f in sorted(os.listdir(folder)):
            if not f.lower().endswith(EXTS):
                continue
            if f in seen:
                sys.exit(f"Duplicate file name {f} in {species} ({seen[f]} and {cls}). Tell Claude.")
            seen[f] = cls
            shutil.copy2(os.path.join(folder, f), os.path.join(dst, f))
            n += 1
        print(f"{species:8s} {cls:16s} {n:5d}")
    print(f"{species:8s} {'TOTAL':16s} {len(seen):5d}\n")