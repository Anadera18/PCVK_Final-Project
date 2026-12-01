# Batik Lens - React frontend

Mobile-first web UI for capturing a batik photo and viewing the predicted motif.

## Setup

Requires Node.js 20.19+ for the installed Vite 8 version.

```powershell
cd frontend
npm install
npm run dev
```

The dev server runs at http://localhost:5173 and proxies `/api/*` to the FastAPI
backend on http://localhost:8000 (see `vite.config.js`).

For local UI work without the backend, set `VITE_MOCK_PREDICTIONS=true` before
starting Vite. The mock response uses the same shape as `POST /predict`.

## Pages and source layout

```
src/
  main.jsx                 React entry point
  App.jsx                  Routes, scan state, upload and prediction lifecycle
  api.js                   FastAPI /predict client and optional mock response
  config.js                API path, accepted file types, size and confidence limits
  index.css                Design tokens, screen styles and responsive breakpoints
  pages/
    ScanPage.jsx           Camera/gallery selection and motif preview strip
    AnalysingPage.jsx      Four-step processing state
    ResultPage.jsx         Confident and low-confidence result variants
    MotifGalleryPage.jsx   Browse all recognized motifs
    MotifPage.jsx          Data-driven motif detail
    AboutPage.jsx          Project overview, method and limitations
  components/
    AppHeader.jsx          Back button and screen title
    BottomNav.jsx          Scan, Motifs and About navigation
    Icon.jsx               Shared decorative SVG icons
    MatchList.jsx          Top-three predictions and confidence bars
  data/
    motifs.js              Local swatch fallbacks when the API is unavailable
```

Motif descriptions, origins and reference links are served by the backend's
`/motifs` endpoint and included with each prediction. The app uses local motif
swatches only as a visual fallback when the API is unavailable.

The app is mobile-first at the 390 px reference width. Tablet layouts start at
768 px; desktop layouts start at 1100 px.

## Production build

```powershell
npm run build
npm run preview
```
