import os
import glob
import random
import shutil

# Run this script from inside the ml/ folder.
RAW_BEAN_TYPE_DIR = "datasets/bean_type_raw"
RAW_DEFECT_DIR = "datasets/defect_raw"

OUT_BEAN_TYPE_DIR = "datasets/bean_type"
OUT_DEFECT_DIR = "datasets/defect"

IMAGE_EXTENSIONS = ("*.jpg", "*.jpeg", "*.png", "*.JPG", "*.JPEG", "*.PNG")

# "Normal" has no source folder in the defect dataset (it's defect-only),
# so we sample this many images from the bean-type dataset instead, as a
# practical stand-in for ordinary, non-defective bean photos.
NORMAL_SAMPLE_COUNT = 350


def find_images_in_folder(folder_path):
    """Recursively find every image file under a folder, no matter how
    deeply nested it turns out to be."""
    images = []
    for ext in IMAGE_EXTENSIONS:
        images.extend(glob.glob(os.path.join(folder_path, "**", ext), recursive=True))
    return images


def find_class_folders(raw_dir, class_name):
    """Finds every folder anywhere under raw_dir whose name matches
    class_name (case-insensitive). Datasets like Roboflow's split data
    into train/valid/test, each containing its own copy of every class
    folder, so this deliberately finds ALL of them, not just one."""
    matches = []
    for root, dirs, _ in os.walk(raw_dir):
        for d in dirs:
            if d.lower() == class_name.lower():
                matches.append(os.path.join(root, d))
    return matches


def copy_images(image_paths, destination_folder):
    os.makedirs(destination_folder, exist_ok=True)
    for i, src_path in enumerate(image_paths):
        extension = os.path.splitext(src_path)[1]
        dest_path = os.path.join(destination_folder, f"{i:05d}{extension}")
        shutil.copyfile(src_path, dest_path)
    print(f"  -> Copied {len(image_paths)} images to {destination_folder}")


def build_bean_type_dataset():
    print("Building bean_type dataset...")
    bean_types = ["arabica", "liberica", "robusta"]
    all_images_pool = []

    for bean_type in bean_types:
        class_folders = find_class_folders(RAW_BEAN_TYPE_DIR, bean_type)
        class_images = []
        for folder in class_folders:
            class_images.extend(find_images_in_folder(folder))

        out_folder = os.path.join(OUT_BEAN_TYPE_DIR, bean_type.capitalize())
        copy_images(class_images, out_folder)
        all_images_pool.extend(class_images)

    return all_images_pool


def build_defect_dataset(bean_type_image_pool):
    print("Building defect dataset...")

    defect_mapping = {
        "Broken": ["Broken", "Cut"],
        "Discolored": ["Full Black", "Partial Black"],
        "Insect-Damaged": ["Severe Insect Damage", "Slight Insect Damage"],
    }

    for target_class, source_folder_names in defect_mapping.items():
        all_images = []
        for folder_name in source_folder_names:
            class_folders = find_class_folders(RAW_DEFECT_DIR, folder_name)
            for folder in class_folders:
                all_images.extend(find_images_in_folder(folder))

        out_folder = os.path.join(OUT_DEFECT_DIR, target_class)
        copy_images(all_images, out_folder)

    random.seed(42)
    sample_size = min(NORMAL_SAMPLE_COUNT, len(bean_type_image_pool))
    normal_sample = random.sample(bean_type_image_pool, sample_size)
    out_folder = os.path.join(OUT_DEFECT_DIR, "Normal")
    copy_images(normal_sample, out_folder)


if __name__ == "__main__":
    bean_type_image_pool = build_bean_type_dataset()
    build_defect_dataset(bean_type_image_pool)
    print("\nDone! Check ml/datasets/bean_type and ml/datasets/defect for the results.")
