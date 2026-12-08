# Batik Lens

A website that predicts the **batik motif** from a photo using classical machine
learning (no deep learning). Final project for the *Pengolahan Citra dan Visi
Komputer* (Image Processing and Computer Vision) course.

## How it works

```
photo → centre crop → preprocessing → features (GLCM + LBP + HSV) → Random Forest → predicted motif
```

- **Preprocessing:** centre crop to a square → resize 128×128 → grayscale + HSV →
  Gaussian blur (5×5) → histogram equalization.
- **Features:** GLCM texture + local LBP texture + HSV colour histogram (4×4×4),
  concatenated into **114 features** and scaled with `StandardScaler`.
- **Model:** Random Forest with **500 trees**, `class_weight="balanced"`,
  `max_features="sqrt"`, `random_state=42`.
- **Reported score:** **77.1% exploratory hold-out accuracy** (macro F1 0.771) on
  a fixed 48-image hold-out split.
- **Website:** **React** frontend + **FastAPI** backend — upload a photo and see
  the predicted motif with its details.

> The 77.1% figure is exploratory: the five-class group was selected after
> screening source labels. It is not an independent benchmark of a pre-registered
> class set.

## Classes (5)

`megamendung`, `parang`, `celup`, `lasem`, `sidomukti`.

## Project structure

```
Final_Project/
├── notebooks/
│   └── batik_lens_pipeline.ipynb         # full pipeline + executed 77.1% result
├── scripts/
│   ├── compare_candidate_classifiers.py  # reproduces the 77.1% hold-out result
│   ├── deploy_candidate_77_model.py      # fits the deployed model on all source images
│   └── features.py                       # shared preprocessing/feature helpers
├── backend/                  # REST API (FastAPI) for prediction
│   ├── main.py               # endpoints: / , /motifs , /motifs/{slug} , /predict , /docs
│   ├── classifier.py         # preprocessing + feature extraction + prediction
│   ├── motifs.py             # curated motif metadata
│   └── requirements.txt
├── frontend/                 # web app (React + Vite)
│   ├── src/App.jsx           # routes and prediction lifecycle
│   ├── src/api.js            # calls the backend
│   └── package.json
├── models/                   # deployed model, scaler, labels, feature settings
├── results/retraining/       # comparison and deployment records
├── docs/
│   └── laporan.md            # report draft
├── requirements.txt          # ML dependencies (notebook + scripts + backend)
└── README.md
```

The full pipeline lives in `notebooks/batik_lens_pipeline.ipynb`, including the
executed hold-out evaluation and the model-saving cells. The scripts in
`scripts/` reproduce the same result non-interactively and refit the deployment
model. Training reads the reviewed source dataset at `D:\BI\pcvkdataset`, which
is kept outside the repository.

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Reproducing the reported result

Open `notebooks/batik_lens_pipeline.ipynb` and **Run All**, or run the
non-interactive comparison:

```powershell
.\.venv\Scripts\python.exe scripts\compare_candidate_classifiers.py
```

The notebook also writes `results/retraining/current_model_evaluation.json`; the
script writes `results/retraining/candidate_group_classifier_comparison.json`.
Both report `rf_baseline_114` hold-out accuracy `0.7708`.

## Retraining / redeploying the app model

Run the final cell of the notebook, or:

```powershell
.\.venv\Scripts\python.exe scripts\deploy_candidate_77_model.py
```

Either path fits the same Random Forest configuration on every usable image in
the five selected source folders and writes `models/best_model.joblib`,
`models/scaler.joblib`, `models/labels.joblib`, `models/feature_settings.json`,
and the deployment record.

## Running the website (React + FastAPI)

**1. Backend (FastAPI):**

```powershell
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
cd backend
..\.venv\Scripts\python.exe -m uvicorn main:app --reload --port 8000
```

Open http://localhost:8000/docs to try the API.

**2. Frontend (React):**

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 (the backend must be running). The frontend proxies
`/api` to the backend on port 8000.

## Notes

- **Tesseract (OCR) is not used** — batik motifs contain no text, so OCR is not relevant.
- HOG and Gabor features were evaluated as a separate experiment but are not used
  by the deployed 114-feature backend.
- The model predicts the closest of the five supported motifs; it is not a
  general-purpose batik classifier.
