import pandas as pd
import numpy as np
from datetime import datetime

CSV_DTYPES = None


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    cols = {c.lower(): c for c in df.columns}
    # map common names
    mapping = {}
    if 'date' in cols:
        mapping[cols['date']] = 'Date'
    if 'symbol' in cols:
        mapping[cols['symbol']] = 'Symbol'
    if 'close' in cols:
        mapping[cols['close']] = 'Close'
    if 'open' in cols:
        mapping[cols['open']] = 'Open'
    if 'high' in cols:
        mapping[cols['high']] = 'High'
    if 'low' in cols:
        mapping[cols['low']] = 'Low'
    if 'volume' in cols:
        mapping[cols['volume']] = 'Volume'
    return df.rename(columns=mapping)


class StockData:
    def __init__(self, csv_path: str):
        self.csv_path = csv_path
        self.df = self._load_csv(csv_path)

    def _load_csv(self, path: str) -> pd.DataFrame:
        df = pd.read_csv(path)
        df = normalize_columns(df)
        if 'Date' not in df.columns:
            raise ValueError('CSV must contain a Date column')
        df['Date'] = pd.to_datetime(df['Date'])
        # ensure Symbol exists (some datasets use "Name" or "Symbol")
        if 'Symbol' not in df.columns:
            # try common alternatives
            for alt in ['Ticker', 'Name']:
                if alt in df.columns:
                    df['Symbol'] = df[alt]
                    break
        if 'Symbol' not in df.columns:
            raise ValueError('CSV must contain Symbol/Ticker/Name column')
        # sort
        df = df.sort_values(['Symbol', 'Date']).reset_index(drop=True)
        return df

    def companies(self):
        return sorted(self.df['Symbol'].unique().tolist())

    def price_series(self, symbol: str, start: str = None, end: str = None):
        d = self.df[self.df['Symbol'] == symbol].copy()
        if d.empty:
            return []
        if start:
            start_dt = pd.to_datetime(start)
            d = d[d['Date'] >= start_dt]
        if end:
            end_dt = pd.to_datetime(end)
            d = d[d['Date'] <= end_dt]
        d = d.sort_values('Date')
        # construct JSON-serializable list of dicts
        records = []
        for _, row in d.iterrows():
            records.append({
                'Date': row['Date'].strftime('%Y-%m-%d'),
                'Open': float(row['Open']) if 'Open' in row and not pd.isna(row['Open']) else None,
                'High': float(row['High']) if 'High' in row and not pd.isna(row['High']) else None,
                'Low': float(row['Low']) if 'Low' in row and not pd.isna(row['Low']) else None,
                'Close': float(row['Close']) if 'Close' in row and not pd.isna(row['Close']) else None,
                'Volume': int(row['Volume']) if 'Volume' in row and not pd.isna(row['Volume']) else None,
            })
        return records

    def moving_average(self, symbol: str, window: int = 20, start: str = None, end: str = None):
        d = self.df[self.df['Symbol'] == symbol].copy()
        if d.empty:
            return []
        d = d.sort_values('Date')
        if start:
            d = d[d['Date'] >= pd.to_datetime(start)]
        if end:
            d = d[d['Date'] <= pd.to_datetime(end)]
        if 'Close' not in d.columns:
            raise ValueError('Close column required for moving average')
        d['MA'] = d['Close'].rolling(window=window, min_periods=1).mean()
        return [{'Date': dt.strftime('%Y-%m-%d'), 'MA': float(ma)} for dt, ma in zip(d['Date'], d['MA'])]

    def indicators(self, symbol: str, start: str = None, end: str = None):
        d = self.df[self.df['Symbol'] == symbol].copy()
        if d.empty:
            return {}
        d = d.sort_values('Date')
        if start:
            d = d[d['Date'] >= pd.to_datetime(start)]
        if end:
            d = d[d['Date'] <= pd.to_datetime(end)]
        if 'Close' not in d.columns:
            return {}
        d['Return'] = d['Close'].pct_change()
        avg_daily_return = float(d['Return'].mean(skipna=True))
        daily_vol = float(d['Return'].std(skipna=True))
        # annualize (approx)
        annual_return = (1 + avg_daily_return) ** 252 - 1 if not np.isnan(avg_daily_return) else None
        annual_vol = daily_vol * np.sqrt(252) if not np.isnan(daily_vol) else None
        return {
            'avg_daily_return': avg_daily_return,
            'annual_return': annual_return,
            'daily_volatility': daily_vol,
            'annual_volatility': annual_vol,
            'observations': int(d.shape[0])
        }
