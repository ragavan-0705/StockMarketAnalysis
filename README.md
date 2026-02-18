Stock Market Analysis — NIFTY50 dataset

Overview
- Backend: FastAPI (Python) loads the CSV dataset and exposes JSON APIs for time series, moving averages, and basic indicators.
- Frontend: Static single-page app using Chart.js + Axios served from the backend's static folder.

Dataset
- Download the Kaggle dataset from: https://www.kaggle.com/datasets/rohanrao/nifty50-stock-market-data
- Place the CSV file in `backend/data/` and name it `nifty50_all.csv` (or adjust path in `backend/app/main.py`).

Quick start (Windows, PowerShell)
1. Create a virtualenv and install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
```

2. Run the backend:

```powershell
cd "c:\Users\santh\Documents\Project folders\StockMarketAnalysis"
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```

3. Open http://127.0.0.1:8000/ in your browser.

Notes
- The static frontend is minimal and intended as a starting point. You can replace it with React/Vite later.
- If the CSV has a different filename or column names, update `backend/app/analysis.py` accordingly.
