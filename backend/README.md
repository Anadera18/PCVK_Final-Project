# Batik Lens — FastAPI backend

REST API that classifies Indonesian batik motifs from an uploaded image.
It reuses the exact preprocessing + feature pipeline used by the training scripts.

## Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/` | API info |
| GET | `/health` | Model readiness health check |
| GET | `/motifs` | List supported motifs with descriptions, origins and references |
| GET | `/motifs/{slug}` | Retrieve details for one motif |
| POST | `/predict` | Upload an image and get the ranked predictions enriched with motif details |
| GET | `/docs` | Auto-generated interactive API docs (Swagger UI) |

## Setup

From the project root, activate the venv, then install backend deps:

```powershell
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
```

## Run

```powershell
cd backend
..\.venv\Scripts\uvicorn.exe main:app --reload --port 8000
```

Then open http://localhost:8000/docs to test the API from the browser.

## Example request

```powershell
curl.exe -X POST http://localhost:8000/predict -F "file=@..\frontend\src\assets\motifs\parang.jpg"
```

Example response:

```json
{
  "predictions": [
    {
      "label": "parang",
      "probability": 0.84,
      "motif": {
        "slug": "parang",
        "name": "Parang",
        "origin": "Yogyakarta, Java",
        "description": "A repeating diagonal design built from connected S-like forms...",
        "colours": "Varies by design",
        "pattern": "Repeating diagonal lines",
        "short": "Repeating diagonal lines",
        "clue": "The model compares the image's texture and colour with its learned examples.",
        "sources": [{"title": "...", "url": "..."}]
      }
    }
  ],
  "all_probabilities": {"megamendung": 0.03, "parang": 0.84, "celup": 0.04, "lasem": 0.05, "sidomukti": 0.04},
  "feature_length": 114,
  "images": {"input": "data:image/png;base64,...", "grayscale": "data:image/png;base64,..."}
}
```

## Files

- `main.py` — FastAPI app, endpoints, request validation, CORS and prediction enrichment.
- `classifier.py` — preprocessing + feature extraction + prediction (`BatikClassifier`).
- `motifs.py` — curated motif reference data returned by `/motifs` and `/predict`.
