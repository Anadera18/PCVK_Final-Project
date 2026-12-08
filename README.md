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
│   └── batik_lens_pipeline.ipynb         # full pipeline and 77.1% evaluation code
├── scripts/
│   ├── compare_candidate_classifiers.py  # reproduces the 77.1% hold-out result
│   ├── deploy_candidate_77_model.py      # fits the deployed model on all source images
│   └── features.py                       # shared preprocessing/feature helpers
├── backend/                  # REST API (FastAPI) for prediction
│   ├── main.py               # endpoints: /health , /motifs , /motifs/{slug} , /predict , /docs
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

The full pipeline code lives in `notebooks/batik_lens_pipeline.ipynb`, including
the hold-out evaluation and model-saving cells. Saved cell outputs are cleared to
keep the notebook small; use **Run All** to reproduce the figures and results. The scripts in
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

## Free deployment

The frontend is prepared for Cloudflare Pages; the FastAPI model API is prepared for a Render free web service. These steps assume this project is already pushed to a GitHub repository. The model artifact is about 9.3 MiB. The API accepts JPEG, PNG, BMP, and WEBP uploads up to 5 MiB. Render's free service has 512 MB RAM and 0.1 CPU, sleeps after 15 minutes idle, and may take about a minute to wake. The local model process used about 196 MiB after one prediction; Render's lower CPU can make requests slower.

### Deploy the API on Render

1. Sign in to Render and choose **New > Web Service**. Connect the GitHub repository containing this project.
2. Leave **Root Directory** blank, select **Docker**, set **Dockerfile Path** to `./Dockerfile`, and choose the **Free** instance type, then set **Health Check Path** to `/health` under **Advanced**.
3. Add `FRONTEND_ORIGIN` with `http://localhost:5173,http://localhost:4173` for the first deploy. Choose **Create Web Service** and wait for it to become live; copy its `https://...onrender.com` URL.

### Deploy the frontend on Cloudflare Pages

1. In Cloudflare, open **Workers & Pages > Create > Pages > Connect to Git** and select the same repository.
2. Set **Root directory** to `frontend`, **Build command** to `npm run build`, and **Build output directory** to `dist`.
3. Add the production environment variable `VITE_API_BASE_URL` using the Render URL copied above, then choose **Save and Deploy**. The included `_redirects` file sends deep links to the React app.
4. Copy the deployed `https://...pages.dev` origin. In Render, open the service's **Environment** settings, replace `FRONTEND_ORIGIN` with that exact origin, then save and redeploy.

No account, repository push, or deployment was performed as part of this preparation. Render sleeps after idle periods and may be rate-limited under its free allowance; Cloudflare Pages remains a static site with free-plan build and asset limits.