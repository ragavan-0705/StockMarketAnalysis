import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from .analysis import StockData

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, '..', 'data', 'nifty50_all.csv')
SAMPLE_DATA_PATH = os.path.join(BASE_DIR, '..', 'data', 'sample_nifty.csv')
DATA_LOADED_PATH = None

app = FastAPI(title='Stock Market Analysis API')
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# mount static under /static and serve index at root to avoid shadowing /api routes
static_dir = os.path.join(BASE_DIR, 'static')
app.mount('/static', StaticFiles(directory=static_dir), name='static')


@app.get('/')
def root():
    return FileResponse(os.path.join(static_dir, 'index.html'))

stock_data = None


@app.on_event('startup')
def startup_event():
    global stock_data
    global DATA_LOADED_PATH
    if os.path.exists(DATA_PATH):
        stock_data = StockData(DATA_PATH)
        DATA_LOADED_PATH = DATA_PATH
    elif os.path.exists(SAMPLE_DATA_PATH):
        # fall back to a tiny sample dataset for quick testing
        stock_data = StockData(SAMPLE_DATA_PATH)
        DATA_LOADED_PATH = SAMPLE_DATA_PATH
    else:
        # keep None and allow endpoints to return helpful error
        stock_data = None
        DATA_LOADED_PATH = None
    # debug: print loaded data path and routes
    print(f"DATA_LOADED_PATH={DATA_LOADED_PATH}")
    print("Registered routes:")
    for r in app.routes:
        try:
            print(' -', r.path)
        except Exception:
            pass


@app.get('/api/status')
def status():
    """Returns which dataset (if any) was loaded and number of companies."""
    if stock_data is None:
        return {'data_loaded': False, 'data_file': DATA_LOADED_PATH, 'companies': []}
    try:
        comps = stock_data.companies()
    except Exception:
        comps = []
    return {'data_loaded': True, 'data_file': DATA_LOADED_PATH, 'companies': comps}


@app.get('/api/companies')
def companies():
    if stock_data is None:
        raise HTTPException(status_code=500, detail='Dataset not found. Place CSV at backend/data/nifty50_all.csv')
    return {'companies': stock_data.companies()}


@app.get('/api/data/{symbol}')
def data_for_symbol(symbol: str, start: str = None, end: str = None):
    if stock_data is None:
        raise HTTPException(status_code=500, detail='Dataset not found')
    records = stock_data.price_series(symbol, start=start, end=end)
    if not records:
        raise HTTPException(status_code=404, detail='No data for symbol')
    return {'symbol': symbol, 'data': records}


@app.get('/api/ma/{symbol}')
def ma_for_symbol(symbol: str, window: int = 20, start: str = None, end: str = None):
    if stock_data is None:
        raise HTTPException(status_code=500, detail='Dataset not found')
    try:
        records = stock_data.moving_average(symbol, window=window, start=start, end=end)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    return {'symbol': symbol, 'window': window, 'ma': records}


@app.get('/api/indicators/{symbol}')
def indicators(symbol: str, start: str = None, end: str = None):
    if stock_data is None:
        raise HTTPException(status_code=500, detail='Dataset not found')
    result = stock_data.indicators(symbol, start=start, end=end)
    return {'symbol': symbol, 'indicators': result}
