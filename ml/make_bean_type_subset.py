"""
Builds two folders from the green bean-type crops:

  datasets/bean_type_train    capped, class-balanced images for training
  datasets/bean_type_holdout  a separate test set the model never trains on

Why not just a random split? The crops are numbered in the order they were
cut out of the original photos, so neighbouring files come from the same
photo (or its augmented copies). We sort the files, give the FIRST 85% of
each class to training and the LAST 15% to the holdout. That keeps a
photo's crops on one side only, so the holdout score is much more honest
than a random split. It is still not a fully independent source, and the
documentation should say so.

Run from inside the ml/ folder:

    python make_bean_type_subset.py
    python make_bean_type_subset.py --src datasets/bean_type_green --cap 5000
"""

import argparse
import os
import random
import shutil

CLASSES = ["Arabica", "Liberica", "Robusta"]
EXTS = (".jpg", ".jpeg", ".png")


def list_images(folder):
    return sorted(
        f for f in os.listdir(folder) if f.lower().endswith(EXTS)
    )


def copy_files(names, src_folder, dst_folder):
    os.makedirs(dst_folder, exist_ok=True)
    for name in names:
        shutil.copy2(os.path.join(src_folder, name), os.path.join(dst_folder, name))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", default="datasets/bean_type")
    parser.add_argument("--train-out", default="datasets/bean_type_train")
    parser.add_argument("--holdout-out", default="datasets/bean_type_holdout")
    parser.add_argument("--cap", type=int, default=5000,
                        help="max training images per class")
    parser.add_argument("--holdout-cap", type=int, default=600,
                        help="max holdout images per class")
    parser.add_argument("--holdout-fraction", type=float, default=0.15)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    for out in (args.train_out, args.holdout_out):
        if os.path.exists(out):
            print(f"{out} already exists. Delete or rename it first, "
                  f"so old and new files don't get mixed.")
            return

    rng = random.Random(args.seed)

    for cls in CLASSES:
        src_folder = os.path.join(args.src, cls)
        if not os.path.isdir(src_folder):
            print(f"Missing folder: {src_folder}")
            return

        names = list_images(src_folder)
        cut = int(len(names) * (1 - args.holdout_fraction))
        train_pool, holdout_pool = names[:cut], names[cut:]

        train_pick = rng.sample(train_pool, min(args.cap, len(train_pool)))
        holdout_pick = rng.sample(holdout_pool, min(args.holdout_cap, len(holdout_pool)))

        copy_files(train_pick, src_folder, os.path.join(args.train_out, cls))
        copy_files(holdout_pick, src_folder, os.path.join(args.holdout_out, cls))
        print(f"{cls}: {len(train_pick)} train, {len(holdout_pick)} holdout "
              f"(from {len(names)} total)")

    print("\nDone.")


if __name__ == "__main__":
    main()