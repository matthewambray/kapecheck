"""
Replaces the defect dataset's "Normal" class (which was sampled from
roasted, brown beans) with random images from the green Arabica dataset.
The old Normal folder is MOVED, not deleted, to datasets/_old_roasted_normal.
That folder sits outside datasets/defect so the training script ignores it.

Run from inside the ml/ folder:

    python rebuild_normal.py
"""

import os
import glob
import random
import shutil

SOURCE_DIR = "datasets/bean_type_raw2"
NORMAL_DIR = "datasets/defect/Normal"
BACKUP_DIR = "datasets/_old_roasted_normal"
SAMPLE_COUNT = 300
IMAGE_EXTENSIONS = ("*.jpg", "*.jpeg", "*.png")


def find_arabica_images():
    images = []
    for root, dirs, _ in os.walk(SOURCE_DIR):
        for d in dirs:
            if d.lower() == "arabica":
                for ext in IMAGE_EXTENSIONS:
                    images.extend(
                        glob.glob(os.path.join(root, d, "**", ext), recursive=True)
                    )
    # de-duplicate and sort so the sample is reproducible
    return sorted(set(images))


def main():
    images = find_arabica_images()
    if not images:
        print(f"No Arabica images found under {SOURCE_DIR}.")
        return

    if os.path.exists(BACKUP_DIR):
        print(f"{BACKUP_DIR} already exists. Move or rename it first, then rerun.")
        return

    if os.path.isdir(NORMAL_DIR):
        shutil.move(NORMAL_DIR, BACKUP_DIR)
        print(f"Moved old Normal folder to {BACKUP_DIR}")

    os.makedirs(NORMAL_DIR)
    random.seed(42)
    sample = random.sample(images, min(SAMPLE_COUNT, len(images)))

    for i, src in enumerate(sample):
        extension = os.path.splitext(src)[1]
        shutil.copyfile(src, os.path.join(NORMAL_DIR, f"green_{i:05d}{extension}"))

    print(f"Created new Normal class with {len(sample)} green images.")


if __name__ == "__main__":
    main()