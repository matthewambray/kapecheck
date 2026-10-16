"""
Crops individual coffee beans out of a YOLO-format object-detection
dataset (full photos with bounding boxes around each bean) and saves
each crop as its own small image, merged into our existing per-class
folders (datasets/bean_type/Arabica, Liberica, Robusta).

Run from inside the ml/ folder, with the backend's venv active:

    python crop_detection_dataset.py
"""

import os
import glob
import yaml
from PIL import Image

INPUT_DIR = "datasets/bean_type_detection_raw"
OUTPUT_DIR = "datasets/bean_type"
FILENAME_PREFIX = "thesisraw"


def read_class_names(data_yaml_path):
    with open(data_yaml_path, "r") as f:
        data = yaml.safe_load(f)

    names = data.get("names")
    if isinstance(names, dict):
        # Handles the {0: 'arabica-raw', 1: 'liberica-raw', ...} format
        names = [names[i] for i in sorted(names.keys())]
    return names


def map_class_name(raw_name):
    """Matches the detection dataset's class names (e.g. 'arabica-raw')
    to our own folder names, tolerant of naming variations."""
    raw_name_lower = raw_name.lower()
    if "arabica" in raw_name_lower:
        return "Arabica"
    if "liberica" in raw_name_lower:
        return "Liberica"
    if "robusta" in raw_name_lower:
        return "Robusta"
    return None


def find_split_folders(base_dir):
    splits = []
    for split_name in ("train", "valid", "test"):
        images_dir = os.path.join(base_dir, split_name, "images")
        labels_dir = os.path.join(base_dir, split_name, "labels")
        if os.path.isdir(images_dir) and os.path.isdir(labels_dir):
            splits.append((images_dir, labels_dir))
    return splits


def crop_boxes_from_split(images_dir, labels_dir, class_names, counters):
    label_files = glob.glob(os.path.join(labels_dir, "*.txt"))

    for label_path in label_files:
        base_name = os.path.splitext(os.path.basename(label_path))[0]

        image_path = None
        for ext in (".jpg", ".jpeg", ".png"):
            candidate = os.path.join(images_dir, base_name + ext)
            if os.path.exists(candidate):
                image_path = candidate
                break

        if image_path is None:
            continue

        image = Image.open(image_path).convert("RGB")
        img_w, img_h = image.size

        with open(label_path, "r") as f:
            lines = f.readlines()

        for line in lines:
            parts = line.strip().split()
            if len(parts) < 5:
                continue

            class_id = int(parts[0])
            x_center, y_center, box_w, box_h = map(float, parts[1:5])

            if class_id >= len(class_names):
                continue

            output_class = map_class_name(class_names[class_id])
            if output_class is None:
                continue

            # YOLO coordinates are normalized (0-1) relative to image size.
            x_center_px = x_center * img_w
            y_center_px = y_center * img_h
            box_w_px = box_w * img_w
            box_h_px = box_h * img_h

            left = max(0, int(x_center_px - box_w_px / 2))
            top = max(0, int(y_center_px - box_h_px / 2))
            right = min(img_w, int(x_center_px + box_w_px / 2))
            bottom = min(img_h, int(y_center_px + box_h_px / 2))

            if right <= left or bottom <= top:
                continue

            cropped = image.crop((left, top, right, bottom))

            output_folder = os.path.join(OUTPUT_DIR, output_class)
            os.makedirs(output_folder, exist_ok=True)

            counters[output_class] = counters.get(output_class, 0) + 1
            output_filename = f"{FILENAME_PREFIX}_{counters[output_class]:05d}.jpg"
            cropped.save(os.path.join(output_folder, output_filename))


def main():
    data_yaml_path = os.path.join(INPUT_DIR, "data.yaml")
    if not os.path.exists(data_yaml_path):
        print(f"Could not find {data_yaml_path}.")
        print(f"Make sure the dataset was extracted into {INPUT_DIR} "
              f"and includes a data.yaml file.")
        return

    class_names = read_class_names(data_yaml_path)
    print(f"Class names from data.yaml: {class_names}")

    splits = find_split_folders(INPUT_DIR)
    if not splits:
        print(f"No train/valid/test images+labels folders found under {INPUT_DIR}.")
        return

    counters = {}
    for images_dir, labels_dir in splits:
        print(f"Processing {images_dir} ...")
        crop_boxes_from_split(images_dir, labels_dir, class_names, counters)

    print("\nDone. New crops added (on top of what was already there):")
    for class_name, count in counters.items():
        print(f"  {class_name}: {count} new images")


if __name__ == "__main__":
    main()