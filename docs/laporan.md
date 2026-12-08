# BATIK MOTIF RECOGNITION USING CLASSICAL IMAGE PROCESSING AND MACHINE LEARNING

## PROJECT REPORT

**SEMESTER 5 | ACADEMIC YEAR 2026/2027**

---

### COMPILED BY

**JOSEPH ATEM DENG ARUEI**, NIM: 244107020242
**ANDHIKA DAFFA ATHAAILLAH**, NIM: 244107020223

**TI-3I**

BACHELORS OF APPLIED SCIENCE IN INFORMATICS ENGINEERING
DEPARTMENT OF INFORMATION TECHNOLOGY
STATE POLYTECHNIC OF MALANG

---

**Course:** Pengolahan Citra dan Visi Komputer
**Project:** Batik Lens — a web app that predicts the motif of a batik photo

---

## Table of Contents

1. Introduction
2. Dataset
   2.1 Selected classes
   2.2 Why resizing is necessary
3. Method
   3.1 Preprocessing
   3.2 Feature extraction
   3.3 Python libraries
   3.4 Model and training
   3.5 Evaluation
4. Results
   4.1 Model comparison
   4.2 Per-class results
   4.3 Confusion matrix
   4.4 Sample predictions
5. Discussion
6. Website framework
7. Risks and limitations
8. Conclusion
References

---

## 1. Introduction

Batik is one of Indonesia's most recognisable cultural heritages, and every motif
has its own name, history and meaning. Recognising the motif from a photo is a
natural image-classification problem that fits a computer-vision course.

This project builds **Batik Lens**: a website where a user uploads a batik photo
and the system predicts which of five supported motifs it most resembles.
Following the lecturer's guidance, the project is deliberately kept simple:

- only **five motif classes**, not the full twenty;
- **classical machine learning only — no deep learning**.

The system uses hand-crafted texture and colour features with a **Random Forest**
classifier, and the model is deployed as a web app with a **React** frontend and
a **FastAPI** backend.

> **Important scope note.** The five classes were selected after screening the
> source dataset, and the reported score is measured on a fixed hold-out split
> from that same source data. The score is therefore **exploratory**, not an
> independent pre-registered benchmark.

---

## 2. Dataset

| Item | Detail |
|---|---|
| Source | *Indonesian Batik Motifs* dataset (Kaggle, `dionisiusdh`) |
| Total classes available | 20 motif classes, ~50 images each |
| Classes used | **5** |
| Usable images | **240** (3 unreadable files were skipped) |
| Train / test split | **80% / 20%**, stratified by class (192 / 48 images) |
| Final model training data | all 240 usable images plus augmentation (960 vectors) |

### 2.1 Selected classes

| Class | Visual character | Usable images | Hold-out images |
|---|---|---|---|
| `megamendung` | Layered, flowing cloud bands | 46 | 9 |
| `parang` | Repeating diagonal S-like forms | 49 | 10 |
| `celup` | Dye-resist colour fields and rings | 49 | 10 |
| `lasem` | Detailed coastal floral/decorative compositions | 50 | 10 |
| `sidomukti` | Symmetrical geometric ornamental panels | 46 | 9 |
| **Total** | | **240** | **48** |

The three skipped files are `batik-megamendung/49.jpg`, `batik-parang/47.jpg`
and `batik-celup/19.jpg`, which OpenCV could not decode.

**Figure 1.** One source image per supported class.

![Figure 1. Sample images of the five batik classes.](../results/current_model_dataset_samples.png)

### 2.2 Why resizing is necessary

Original images vary widely in resolution. Every image is centre-cropped to a
square and resized to a fixed **128×128** before feature extraction. This makes
all feature vectors the same length and removes resolution and aspect ratio as
nuisance factors.

---

## 3. Method

```
photo → centre crop → preprocessing → features (GLCM + LBP + HSV) → Random Forest → predicted motif
```

### 3.1 Preprocessing

Each image goes through the same steps as the backend:

1. **Centre crop** to a square, so non-square photos are not distorted.
2. **Resize** to **128×128** with `INTER_AREA` interpolation.
3. **Colour conversion** to **grayscale** (for texture) and **HSV** (for colour).
4. **Gaussian blur** (5×5 kernel) on the grayscale image to reduce noise.
5. **Histogram equalization** on the grayscale image to normalise contrast.

**Figure 2.** Preprocessing steps applied to a sample batik image.

![Figure 2. Preprocessing steps applied to a sample batik image.](../results/current_model_preprocessing_steps.png)

### 3.2 Feature extraction

Three complementary feature families are concatenated into **one 114-dimensional
vector**, which is then standardised.

**(a) GLCM — texture (global).** The **Gray-Level Co-occurrence Matrix** captures
how often pairs of grey levels occur next to each other, describing the texture
regularity of the motif.

- Distances: **{1, 2}**, angles: **{0°, 45°, 90°, 135°}**, 32 grey levels.
- Properties: **contrast, dissimilarity, homogeneity, energy, correlation**.
- Size: 5 properties × 2 distances × 4 angles = **40 features**.

**(b) LBP — local texture.** The **Local Binary Pattern** histogram (P = 8, R = 1,
uniform) describes local micro-texture, complementing the global GLCM statistics.
It contributes **10 features**.

**(c) HSV colour histogram — colour.** A joint **4×4×4 = 64-bin histogram** over
the H, S and V channels describes the colour distribution.

Total: **40 + 10 + 64 = 114 features**, exactly the vector computed by the
FastAPI backend.

### 3.3 Python libraries

| Library | Role |
|---|---|
| **scikit-learn** | Random Forest, scaling, split, metrics |
| **scikit-image** | GLCM (`graycomatrix`, `graycoprops`) and LBP (`local_binary_pattern`) |
| **OpenCV** (`opencv-python`) | Image I/O, centre crop, resize, colour conversion, blur, equalization, HSV histogram |
| **NumPy** | Numerical arrays and feature vectors |
| **joblib** | Save and load the trained model |
| **matplotlib** | Figures (samples, preprocessing, confusion matrix, predictions) |
| **React + FastAPI** | Website frontend and backend |

### 3.4 Model and training

The deployed classifier is a **Random Forest** with:

- **500 trees**;
- `class_weight="balanced"` to compensate for the unequal class counts;
- `max_features="sqrt"`;
- `random_state=42`.

Features are standardised with `StandardScaler` fitted on the training data. The
pipeline is therefore `StandardScaler → RandomForestClassifier`.

To reduce overfitting on the small dataset, each **training** image is expanded
into four variants: the original, a horizontal flip, a 10° rotation, and a
brighter copy. The hold-out images are **never** augmented. This gives 768
training vectors from 192 images. The final app model is then refitted on all 240
images with the same augmentation, giving 960 vectors.

### 3.5 Evaluation

Evaluation uses:

- **accuracy** and **macro F1** on the fixed 48-image hold-out set;
- per-class **precision / recall / F1**;
- a **confusion matrix**.

The notebook `notebooks/batik_lens_pipeline.ipynb` performs the split, training,
evaluation and saving, and `results/retraining/current_model_evaluation.json`
stores the exact numbers. The non-interactive comparison in
`scripts/compare_candidate_classifiers.py` also compares Random Forest with SVM
variants under the same split.

---

## 4. Results

### 4.1 Model comparison

| Model (114 features) | Hold-out accuracy | Hold-out macro F1 |
|---|---|---|
| **Random Forest (deployed)** | **0.7708** | **0.7707** |
| SVM, RBF kernel | 0.7292 | 0.7270 |
| SVM, linear kernel | 0.6250 | 0.6284 |
| SVM, RBF with HOG + Gabor (not deployed) | 0.7292 | 0.7318 |

The Random Forest is the best backend-compatible model and is the one deployed.
The HOG + Gabor variant needs 1,894 features and is therefore not compatible with
the existing 114-feature API, so it is reported only as an experiment.

### 4.2 Per-class results

| Class | Precision | Recall | F1-score | Support |
|---|---|---|---|---|
| `celup` | 0.643 | 0.900 | 0.750 | 10 |
| `lasem` | 0.857 | 0.600 | 0.706 | 10 |
| `megamendung` | 0.778 | 0.778 | 0.778 | 9 |
| `parang` | 0.875 | 0.700 | 0.778 | 10 |
| `sidomukti` | 0.800 | 0.889 | 0.842 | 9 |
| **Macro average** | **0.791** | **0.773** | **0.771** | **48** |
| **Accuracy** | | | **0.7708** | **48** |

### 4.3 Confusion matrix

**Figure 3.** Confusion matrix for the deployed Random Forest on the hold-out set.

![Figure 3. Confusion matrix for the Random Forest classifier on the hold-out test set.](../results/current_model_confusion_matrix.png)

Reading the matrix (rows are actual classes, columns are predictions):

- `megamendung`: 7/9 correct; 2 predicted as `celup`.
- `parang`: 7/10 correct; 2 `celup`, 1 `lasem`.
- `celup`: 9/10 correct; 1 `sidomukti`.
- `lasem`: 6/10 correct; 2 `megamendung`, 1 `celup`, 1 `sidomukti`.
- `sidomukti`: 8/9 correct; 1 `parang`.

### 4.4 Sample predictions

**Figure 4.** One hold-out example per class, predicted by the final deployed model.

![Figure 4. Sample predictions on hold-out test images.](../results/current_model_sample_predictions.png)

---

## 5. Discussion

- **What works well.** `celup` has the highest recall (0.90) and `sidomukti` the
  highest F1 (0.842). Their colour fields and ornamental structure are relatively
  distinctive for the colour and texture features.
- **Where it struggles.** `lasem` has the lowest recall (0.60); two of its images
  are predicted as `megamendung`, which suggests overlap in the colour/texture
  statistics of some floral and cloud-like patterns. `parang` is sometimes
  predicted as `celup` or `lasem`.
- **Precision vs recall.** `celup` has high recall but low precision (0.643),
  meaning it captures most `celup` images but also attracts images from other
  classes. Its broad dye-resist colour patterns overlap with several motifs.
- **Feature-design insight.** Combining global texture (GLCM), local texture
  (LBP) and colour (HSV) is more informative than any single family, but it still
  does not encode the spatial arrangement that separates some batik motifs.
- **Effect of augmentation.** Training-only flips, rotation and brightness
  variants improve robustness without leaking augmented copies into the hold-out
  evaluation.
- **Possible improvements.** More and more carefully reviewed images per class,
  stronger visual cleaning, feature selection, or structural descriptors — all
  while staying within classical machine learning.

---

## 6. Website framework

**Frontend: React.** Handles image selection (gallery or camera capture through a
file input), shows the four-step analysis state, displays the predicted motif with
its description, and lets the user browse all supported motifs.

**Backend: FastAPI (Python).** Reasons for choosing it:

- The feature extraction and model code is Python (OpenCV, scikit-image,
  scikit-learn), so the API imports it directly without rewriting.
- It has built-in file-upload support and generates interactive documentation at
  `/docs`.
- It is lightweight and loads the model once at startup.
- Django is heavier than needed because the project has no accounts or admin site.

**How the parts connect:**

1. The user selects an image in **React**.
2. React sends it to **POST /predict** as multipart form data.
3. FastAPI validates the file (type and size), runs the preprocessing and feature
   extraction, scales the features, and calls the trained classifier.
4. The API returns **JSON** with the ranked motifs, probabilities, and the
   intermediate input/grayscale images as base64 data URLs.
5. React displays the result and the matching motif information.

**API endpoints:**

| Method | Path | Purpose |
|---|---|---|
| GET | `/` | Health check / API info |
| GET | `/motifs` | List supported motifs with descriptions and references |
| GET | `/motifs/{slug}` | Retrieve one motif |
| POST | `/predict` | Upload an image and receive ranked predictions |
| GET | `/docs` | Swagger UI |

---

## 7. Risks and limitations

**Data limitations**

- **Small dataset.** Only 240 usable images, with a 48-image hold-out set. A
  single split is noisy, so the result should not be read as a precise estimate.
- **Exploratory class selection.** The five motifs were chosen after looking at
  source-label performance. This makes the reported 77.1% optimistic compared
  with a truly independent benchmark.
- **Human-degraded source.** The source images were scraped and vary in lighting,
  crop, angle, resolution and quality; some contain watermarks, folds, or
  non-fabric content. Three files were unreadable and skipped.
- **Unreviewed source images.** The deployed model uses the source folders
  directly; it does not apply the earlier experimental visual-cleaning pass.

**Method limitations**

- **Hand-crafted features are lossy.** GLCM and LBP capture how regular a texture
  is, not its specific spatial arrangement, which is the main cause of remaining
  confusion between motifs.
- **No deep learning (assignment constraint).** A CNN would likely score higher
  but is out of scope.
- **Single-image, whole-image prediction.** A photo dominated by background, a
  person, or a logo can mislead the model.
- **No motif localisation.** A cloth with several motifs is inherently ambiguous.

**Deployment and usage risks**

- **Over-confidence.** Model probabilities are not guarantees; a wrong prediction
  can still have a high score.
- **Closed-set classifier.** The model only knows the five trained motifs. Any
  other input is still forced into one of them; there is no "unknown" class.
- **Not a cultural authority.** Motif names and descriptions are approximate and
  should not be treated as a definitive cultural reference.
- **Security and robustness.** The API validates upload type and size (max 5 MB)
  but has no authentication, rate limiting, or malware scanning. It is a
  coursework prototype, not production-hardened.
- **Reproducibility.** Results depend on the fixed seed, file ordering, and
  library versions; a different environment may give slightly different numbers.

---

## 8. Conclusion

An end-to-end classical computer-vision system was built that classifies five
Indonesian batik motifs from photos. It uses centre cropping, resizing,
grayscale/HSV conversion, Gaussian blur and histogram equalization, followed by
hand-crafted features (**GLCM + LBP + HSV histogram**, 114 dimensions) and a
**Random Forest** classifier with training-only augmentation. The deployed model
achieves **77.1% exploratory hold-out accuracy** (macro F1 0.771) on a fixed
48-image split. The model is served through a **React** frontend and a
**FastAPI** backend, and the complete pipeline — including the executed
evaluation — is available in `notebooks/batik_lens_pipeline.ipynb`.

**Future work:** enlarge and visually clean the dataset, add stronger structural
or shape features, and evaluate on a genuinely independent test set.

---

## References

[1] D. D. Hermansyah, "Indonesian Batik Motifs," Kaggle, 2020. [Online]. Available: https://www.kaggle.com/datasets/dionisiusdh/indonesian-batik-motifs. License: CC0 Public Domain. (Accessed: 25 Nov 2026)

[2] UNESCO, "Indonesian Batik," UNESCO Intangible Cultural Heritage, 2009. [Online]. Available: https://ich.unesco.org/en/RL/indonesian-batik-00170

[3] R. M. Haralick, K. Shanmugam, and I. Dinstein, "Textural Features for Image Classification," *IEEE Transactions on Systems, Man, and Cybernetics*, vol. SMC-3, no. 6, pp. 610–621, 1973.

[4] T. Ojala, M. Pietikäinen, and D. Harwood, "A Comparative Study of Texture Measures with Classification Based on Feature Distributions," *Pattern Recognition*, vol. 29, no. 1, pp. 51–59, 1996.

[5] F. Pedregosa et al., "Scikit-learn: Machine Learning in Python," *Journal of Machine Learning Research*, vol. 12, pp. 2825–2830, 2011.

[6] S. van der Walt et al., "scikit-image: Image Processing in Python," *PeerJ*, vol. 2, e453, 2014.

[7] G. Bradski, "The OpenCV Library," *Dr. Dobb's Journal of Software Tools*, 2000.

[8] C. R. Harris et al., "Array Programming with NumPy," *Nature*, vol. 585, pp. 357–362, 2020.

[9] J. D. Hunter, "Matplotlib: A 2D Graphics Environment," *Computing in Science & Engineering*, vol. 9, no. 3, pp. 90–95, 2007.

[10] C. Cortes and V. Vapnik, "Support-Vector Networks," *Machine Learning*, vol. 20, no. 3, pp. 273–297, 1995.

[11] L. Breiman, "Random Forests," *Machine Learning*, vol. 45, no. 1, pp. 5–32, 2001.

[12] S. Ramírez, "FastAPI," 2018. [Online]. Available: https://fastapi.tiangolo.com

[13] Meta Open Source, "React," [Online]. Available: https://react.dev
