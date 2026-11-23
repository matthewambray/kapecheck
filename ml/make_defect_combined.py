"""
Merge Arabica + Robusta cut-out defect photos into ONE raw folder for the block-wise split.

    python make_defect_combined.py <arabica_cut> <robusta_cut> <out>
    e.g. python make_defect_combined.py datasets\arabica_cut datasets\robusta_cut datasets\combined_defect_raw

Files are renamed ara_<name> / rob_<name> so that, when split_blocks.py sorts by name, every
species stays together and blocks of 6 consecutive photos never mix species or straddle species.
"""
import os
import shutil
import sys

CLASSES = ["Broken", "Discolored", "Insect-Damaged", "Normal"]
EXT = (".jpg", ".jpeg", ".png")


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    ara, rob, out = sys.argv[1:]
    if os.path.exists(out):
        sys.exit(f"{out} already exists; use a new folder name.")
    for c in CLASSES:
        os.makedirs(os.path.join(out, c))
    total = {}
    for tag, src in (("ara", ara), ("rob", rob)):
        for c in CLASSES:
            d = os.path.join(src, c)
            if not os.path.isdir(d):
                sys.exit(f"missing folder: {d}")
            names = sorted(n for n in os.listdir(d) if n.lower().endswith(EXT))
            for n in names:
                shutil.copy2(os.path.join(d, n), os.path.join(out, c, f"{tag}_{n}"))
            total[(tag, c)] = len(names)
    print("copied:")
    for c in CLASSES:
        print(f"  {c:15s} Arabica {total[('ara', c)]:4d}   Robusta {total[('rob', c)]:4d}")
    print(f"\nnext: python split_blocks.py {out} <split_folder>")


if __name__ == "__main__":
    main()