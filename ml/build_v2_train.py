"""
Builds datasets/bean_type_v2_train: a training set that mixes TWO sources for
every species (your Thesis Raw crops + the teammates' macro crops), so the model
cannot get away with learning one source's look.

Not used for training (kept for testing):
  - the 300/class already copied to datasets/extra_macro_test
  - the phone photos in datasets/extra_phone_test

Run from inside ml/:   py build_v2_train.py
"""
import os
import random
import shutil

CLASSES = ["Arabica", "Liberica", "Robusta"]
EXTS = (".jpg", ".jpeg", ".png")
PER_SOURCE = 2000
OUT = "datasets/bean_type_v2_train"

THESIS = "datasets/bean_type_train"
MACRO = {
    "Arabica": "datasets/extra_raw/datasets/ARABICA/arabica",
    "Liberica": "datasets/extra_raw/datasets/LIBRERICA/liberica",
    "Robusta": "datasets/extra_raw/datasets/ROBUSTA/robusta",
}
MACRO_TEST = "datasets/extra_macro_test"


def images(folder):
    return sorted(f for f in os.listdir(folder) if f.lower().endswith(EXTS))


if os.path.exists(OUT):
    raise SystemExit(f"{OUT} already exists. Delete it first.")

rng = random.Random(11)
for cls in CLASSES:
    dst = os.path.join(OUT, cls)
    os.makedirs(dst)

    t_src = os.path.join(THESIS, cls)
    t_pick = rng.sample(images(t_src), min(PER_SOURCE, len(images(t_src))))
    for f in t_pick:
        shutil.copy2(os.path.join(t_src, f), os.path.join(dst, "thesis_" + f))

    # drop the macro images that went into the test set (their names end with the original name)
    used = {f.split("_", 1)[1] for f in images(os.path.join(MACRO_TEST, cls))}
    m_src = MACRO[cls]
    m_pool = [f for f in images(m_src) if f not in used]
    m_pick = rng.sample(m_pool, min(PER_SOURCE, len(m_pool)))
    for f in m_pick:
        shutil.copy2(os.path.join(m_src, f), os.path.join(dst, "macro_" + f))

    print(f"{cls}: {len(t_pick)} thesis + {len(m_pick)} macro")
print("Done ->", OUT)