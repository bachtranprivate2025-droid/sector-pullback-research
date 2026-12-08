"""Intraday bars for S&P 500 stocks (yfinance): 1h ~730 days, 5m ~60 days.
Output: data/stk_1h.csv.gz, data/stk_5m.csv.gz (symbol, ts [America/New_York], o, h, l, c, v)."""
import time
import pandas as pd
import yfinance as yf

U = pd.read_csv("universe_gics.csv")
T = sorted(set(U.iloc[:, 0].astype(str).str.replace(".", "-", regex=False)))

def grab(interval, period, out):
    frames, bad = [], []
    for i in range(0, len(T), 25):
        chunk = T[i:i + 25]
        df = None
        for a in range(4):
            try:
                df = yf.download(chunk, period=period, interval=interval, auto_adjust=False, prepost=False,
                                 group_by="ticker", threads=True, progress=False)
                break
            except Exception as ex:  # noqa: BLE001
                print("err", ex); time.sleep(20)
        if df is None:
            bad += chunk; continue
        for t in chunk:
            try:
                d = df[t].dropna(subset=["Close"]).reset_index()
            except Exception:  # noqa: BLE001
                bad.append(t); continue
            if d.empty:
                bad.append(t); continue
            ts = d.columns[0]
            d["ts"] = pd.to_datetime(d[ts]).dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d %H:%M")
            d = d.rename(columns={"Open": "o", "High": "h", "Low": "l", "Close": "c", "Volume": "v"})
            d["symbol"] = t
            frames.append(d[["symbol", "ts", "o", "h", "l", "c", "v"]].round(4))
        time.sleep(3)
    pd.concat(frames).to_csv(out, index=False, compression="gzip")
    print(interval, "ok", len(frames), "bad", len(bad), bad[:30])

grab("1h", "730d", "data/stk_1h.csv.gz")
grab("5m", "60d", "data/stk_5m.csv.gz")
