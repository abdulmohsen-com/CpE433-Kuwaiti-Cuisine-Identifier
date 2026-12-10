# Data Card: Kuwaiti Cuisine Identifier v1.0 (December 10, 2026)

# 1. Summary
The dataset is six food classes. It contains 892 cleaned images and 300 test images. 

## 2. Motivation and Task
Classify a food image into one of six dishes and return a label and confidence.

## 3. Sources and Licenses
900 images from [GCC-30 (SlowDeepFood)](https://www.kaggle.com/datasets/naumanullah/slowdeepfood/data).

## 4. Collection Process
150 public images per class.

## 5. Composition
| Class | Public (before cleaning) | test |
|---|---|-----:| 
| Mutabbaq Samaq | 150 |   50 |
| Mumawwash | 150 |   50 |
| Gers Ogaily | 150 |   50 |
| Luqaimat | 150 |   50 |
| Balaleet | 150 |   50 |
| Margoog | 150 |   50 |
| **Total** | **900** |  300 |



## 6. Preprocessing and Cleaning
Eight exact public duplicates removed using SHA-256. Images resized according to model requirements.

## 7. Splits and Leakage Control
Split by dish: 105 for training, 23 for validation, 22 for testing.

## 8. Known Gaps and Biases
Possible differences in lighting, backgrounds and plating.

## 9. Privacy and Ethics
Confirm licenses and permissions.

## 10. Intended Use and Limits
Educational dish recognition.

## 11. Access and Versioning
Public data available from GCC-30.
