# KapeCheck dataset

The team's own phone photos of single green coffee beans, split into train, validation and test sets exactly as used to train and evaluate the models.

```
dataset/
├── bean_type/     train/  val/  test/    classes: Arabica, Robusta
├── defect/        train/  val/  test/    classes: Normal, Broken, Discolored, Insect-Damaged
└── not_a_bean/                           negative examples for the "is this a bean?" check
```

The same 639 photos appear in both `bean_type/` and `defect/` (organized by a different label). In `defect/`, file names start with `ara_` (Arabica) or `rob_` (Robusta) so the species stays visible.

## Counts

| Set | Train | Val | Test |
|---|---|---|---|
| bean_type | 448 | 96 | 95 |
| defect | 450 | 99 | 90 |

Defect classes (train / val / test): Normal 270 / 60 / 60, Broken 66 / 12 / 12, Discolored 72 / 18 / 12, Insect-Damaged 42 / 9 / 6.

By species: Arabica 244 photos, Robusta 395 photos.

## How the split was made

Photos taken one after another are almost identical, so a random split would put near-copies in different sets and inflate the results. The split is therefore block-wise: consecutive photos are grouped in blocks of 6 and each block goes entirely to one split (70% train, 15% val, 15% test, seed 42, at least one block per split for every class). The 5-fold cross-validation (`ml/cv_blocks.py`) uses the same block rule.

Brightness equalization and paper-colour normalization are applied by the training and backend code, not stored in these folders.

## Known issue: exact duplicate files

The 639 files contain **23 exact duplicates** (all Arabica Normal), created by copying files in Windows (`name(1)_00.jpg` and `Copy of name_00.jpg`). The dataset therefore has **616 unique photos**.

- None of the duplicates are in a `test/` folder, so the reported test results are not affected.
- 5 bean-type validation images and 6 defect validation images have an identical copy in `train/`. This only affects the validation curve used for early stopping.
- The cross-validation can share at most 5 images between folds (the `Copy of` files), under 1% of the data.

The dataset is published as it was used for training so that the reported results can be reproduced.

## not_a_bean

35 photos of non-bean scenes (hands, objects, backgrounds), each processed into several views for training the gate. Some photos came from the web or social media and are included for academic use only.

## Originals

The full-size original photos are not included. They are available on request.