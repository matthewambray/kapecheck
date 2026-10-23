"""
Builds two external test sets from datasets/extra_raw (the teammates' folder).
Nothing is deleted; images are copied.

  datasets/extra_macro_test   300 random images per class from the black-background
                              macro folders (arabica / liberica / robusta)
  datasets/extra_phone_test   phone photos on white background (Arabica + Liberica
                              only; there are no Robusta photos of this kind)

Skipped on purpose: ARABICA/test/Dark|Light|Medium (roasted) and the top-level
ARABICA folder (noisy, rotated copies that look augmented).

Run from inside ml/:   py prep_extra_tests.py
"""
import os
import random
import shutil

ROOT = "datasets/extra_raw/datasets"
EXTS = (".jpg", ".jpeg", ".png")
N_MACRO = 300

MACRO = {
    "Arabica": [f"{ROOT}/ARABICA/arabica"],
    "Liberica": [f"{ROOT}/LIBRERICA/liberica"],
    "Robusta": [f"{ROOT}/ROBUSTA/robusta"],
}
PHONE = {
    "Arabica": [f"{ROOT}/ARABICA/image", f"{ROOT}/ARABICA/test/Green"],
    "Liberica": [f"{ROOT}/LIBRERICA/image"],
}


def images(folder):
    return sorted(f for f in os.listdir(folder) if f.lower().endswith(EXTS))


def build(out, mapping, cap, rng):
    if os.path.exists(out):
        print(f"{out} already exists. Delete it first.")
        return
    for cls, folders in mapping.items():
        dst = os.path.join(out, cls)
        os.makedirs(dst)
        pool = [(d, f) for d in folders for f in images(d)]
        pick = rng.sample(pool, min(cap, len(pool))) if cap else pool
        for i, (d, f) in enumerate(pick):
            shutil.copy2(os.path.join(d, f), os.path.join(dst, f"{i:05d}_{f}"))
        print(f"{out}/{cls}: {len(pick)} images")


rng = random.Random(7)
build("datasets/extra_macro_test", MACRO, N_MACRO, rng)
build("datasets/extra_phone_test", PHONE, 0, rng)