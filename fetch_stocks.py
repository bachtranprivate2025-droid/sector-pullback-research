"""Download Yahoo daily OHLC (1999 → today) for the S&P 500 stock universe via yfinance.
Output: out/stocks_daily.csv.gz (symbol,date,open,high,low,close,adjclose,volume)."""
import csv, time
import pandas as pd
import yfinance as yf

tickers = [r["Symbol"] for r in csv.DictReader(open("universe_gics.csv"))]
ymap = {t.replace(".", "-"): t for t in tickers}
frames, bad = [], []
ys = list(ymap)
for i in range(0, len(ys), 50):
    chunk = ys[i:i + 50]
    for attempt in range(3):
        try:
            df = yf.download(chunk, start="1999-01-01", auto_adjust=False, actions=False, group_by="ticker",
                             threads=True, progress=False)
            break
        except Exception as ex:  # noqa: BLE001
            print("chunk error", i, ex); time.sleep(20)
    for y in chunk:
        try:
            d = df[y].dropna(subset=["Close", "Adj Close"]).reset_index()
        except Exception:  # noqa: BLE001
            bad.append(y); continue
        if d.empty:
            bad.append(y); continue
        d = d.rename(columns={"Date": "date", "Open": "open", "High": "high", "Low": "low", "Close": "close",
                              "Adj Close": "adjclose", "Volume": "volume"})
        d["symbol"] = ymap[y]
        frames.append(d[["symbol", "date", "open", "high", "low", "close", "adjclose", "volume"]])
    print("done", i + len(chunk), "bad so far", len(bad), flush=True)
    time.sleep(3)
out = pd.concat(frames)
out["date"] = pd.to_datetime(out["date"]).dt.date
f = out["adjclose"] / out["close"]
slim = pd.DataFrame({"symbol": out["symbol"], "date": out["date"], "o": (out["open"] * f).round(4),
                     "c": out["adjclose"].round(4), "v": out["volume"].fillna(0).astype("int64")})
slim.to_csv("data/stocks_adj_oc.csv.gz", index=False, compression="gzip")
print("ok", out.symbol.nunique(), "rows", len(out), "bad", len(bad), bad[:30])
