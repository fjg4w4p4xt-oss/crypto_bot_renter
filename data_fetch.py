import requests, pandas as pd
BASE_URL = "https://api.binance.com"

def fetch_klines(symbol: str, interval: str = "30m", limit: int = 300) -> pd.DataFrame:
    url = f"{BASE_URL}/api/v3/klines"
    data = requests.get(url, params={"symbol": symbol, "interval": interval, "limit": limit}, timeout=10).json()
    rows = [{
        "open_time": pd.to_datetime(k[0], unit="ms"),
        "open": float(k[1]), "high": float(k[2]), "low": float(k[3]),
        "close": float(k[4]), "volume": float(k[5]),
        "close_time": pd.to_datetime(k[6], unit="ms")
    } for k in data]
    df = pd.DataFrame(rows)
    df.set_index("close_time", inplace=True)
    return df
