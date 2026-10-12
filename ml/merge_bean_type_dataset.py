"""
Copies images from the new Roboflow classification download into the
existing datasets/bean_type/<Class> folders, alongside what is already
there. New files get an "ext2_" prefix so nothing is overwritten.

Run from inside the ml/ folder:

    python merge_bean_type_dataset.py
"""

import os
import glob
import shutil

RAW_DIR = "datasets/bean_type_raw2"
OUT_DIR = "datasets/bean_type"
PREFIX = "ext2"
IMAGE_EXTENSIONS = ("*.jpg", "*.jpeg", "*.png", "*.JPG", "*.JPEG", "*.PNG")


def map_class(folder_name):
    name = folder_name.lower()
    if "arabica" in name or "arabika" in name:
        return "Arabica"
    if "robusta" in name:
        return "Robusta"
    if "liberica" in name or "liberika" in name:
        return "Liberica"
    return None


def find_images(folder):
    images = []
    for ext in IMAGE_EXTENSIONS:
        images.extend(glob.glob(os.path.join(folder, "**", ext), recursive=True))
    return images


def main():
    counters = {}

    for root, dirs, _ in os.walk(RAW_DIR):
        for d in dirs:
            target_class = map_class(d)
            if target_class is None:
                continue

            out_folder = os.path.join(OUT_DIR, target_class)
            os.makedirs(out_folder, exist_ok=True)

            for src_path in find_images(os.path.join(root, d)):
                counters[target_class] = counters.get(target_class, 0) + 1
                extension = os.path.splitext(src_path)[1]
                dest_name = f"{PREFIX}_{counters[target_class]:05d}{extension}"
                shutil.copyfile(src_path, os.path.join(out_folder, dest_name))

    if not counters:
        print(f"No matching class folders found under {RAW_DIR}.")
        return

    print("New images added:")
    for class_name, count in counters.items():
        print(f"  {class_name}: {count}")


if __name__ == "__main__":
    main()