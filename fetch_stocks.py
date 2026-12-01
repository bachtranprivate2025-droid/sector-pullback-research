"""Download Yahoo daily OHLC (1999 → today, adjusted) for the S&P 500 stock universe.
Output: stocks_daily.csv.gz (symbol,date,open,high,low,close,adjclose,volume)."""
import csv, gzip, json, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124 Safari/537.36"}
tickers = [r["Symbol"] for r in csv.DictReader(open("universe_gics.csv"))]

def get(t):
    y = t.replace(".", "-")
    url = (f"https://query2.finance.yahoo.com/v8/finance/chart/{y}?period1=915148800&period2={int(time.time())}"
           "&interval=1d&events=div,split&includeAdjustedClose=true")
    for a in range(4):
        try:
            j = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40))
            r = j["chart"]["result"][0]
            ts, q = r["timestamp"], r["indicators"]["quote"][0]
            adj = r["indicators"]["adjclose"][0]["adjclose"]
            rows = []
            for i, s in enumerate(ts):
                if q["close"][i] is None or adj[i] is None:
                    continue
                d = datetime.fromtimestamp(s + r["meta"].get("gmtoffset", -18000), timezone.utc).date().isoformat()
                rows.append((t, d, q["open"][i], q["high"][i], q["low"][i], q["close"][i], adj[i], q["volume"][i]))
            return t, rows
        except Exception as ex:  # noqa: BLE001
            err = ex
            time.sleep(2 + 3 * a)
    return t, f"ERR {err}"

with ThreadPoolExecutor(8) as pool:
    res = list(pool.map(get, tickers))
ok = [r for r in res if isinstance(r[1], list)]
bad = [(t, r) for t, r in res if not isinstance(r, list)]
with gzip.open("out/stocks_daily.csv.gz", "wt", newline="") as f:
    w = csv.writer(f)
    w.writerow(["symbol", "date", "open", "high", "low", "close", "adjclose", "volume"])
    for _, rows in ok:
        w.writerows(rows)
print("ok", len(ok), "bad", len(bad), bad[:20])
