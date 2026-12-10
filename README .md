# Kuwaiti Cuisine Identifier

Classifies food images into six dishes and returns a predicted label and confidence.

## Dataset
[GCC-30 (SlowDeepFood)](https://www.kaggle.com/datasets/naumanullah/slowdeepfood/data): 900 public images, reduced to 892 after removing eight duplicates (624 train, 134 validation, 134 testing). `` testing/ `` folder: 50 images/class about total 300 images.See `DATA_CARD.md`.

## How to run
1. Obtain the GCC-30 ZIP and upload it to Google Colab as `/content/GCC-30.zip`.
2. Open the desired notebook; enable GPU for the deep models.
3. Run all cells in order, including dependency installation, to reproduce validation metrics.

## Validation results
| Notebook | Model | Accuracy | Macro-F1 |
|---|---|---:|---------:|
| `Trivial_baseline.ipynb` | HOG + HSV + SVM | 44.03% |   0.4362 |
| `Pretrained_baseline.ipynb` | CLIP + DINOv2 + LR | 98.51% |   0.9850 |
| `EfficientNet_B0.ipynb` | Fine-tuned EfficientNet-B0 | 94.03% |   0.9393 |

## Freeze test
Upload freeze_test_set.py, then run:
```!python freeze_test_set.py /content/GCC-30.zip --out /content```

Generate ```test_set_sha256.txt``` and ```test_set_files.txt```

