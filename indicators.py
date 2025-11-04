import pandas as pd, numpy as np

def ema(series, span): return series.ewm(span=span, adjust=False).mean()

def rsi(series, window=14):
    delta = series.diff()
    up, down = delta.clip(lower=0), -delta.clip(upper=0)
    roll_up, roll_down = up.ewm(alpha=1/window, adjust=False).mean(), down.ewm(alpha=1/window, adjust=False).mean()
    rs = roll_up / (roll_down + 1e-9)
    return 100 - (100 / (1 + rs))

def macd(series, fast=12, slow=26, signal=9):
    ema_fast, ema_slow = ema(series, fast), ema(series, slow)
    macd_line = ema_fast - ema_slow
    signal_line = ema(macd_line, signal)
    return macd_line, signal_line, macd_line - signal_line

def atr(h, l, c, window=14):
    prev_close = c.shift(1)
    tr = pd.concat([(h - l), (h - prev_close).abs(), (l - prev_close).abs()], axis=1).max(axis=1)
    return tr.rolling(window).mean()

def add_indicators(df):
    x = df.copy()
    x["ema_9"], x["ema_50"] = ema(x["close"], 9), ema(x["close"], 50)
    x["rsi_14"] = rsi(x["close"], 14)
    macd_line, sig_line, hist = macd(x["close"])
    x["macd_hist"] = hist
    x["atr_14"] = atr(x["high"], x["low"], x["close"])
    return x.dropna()
