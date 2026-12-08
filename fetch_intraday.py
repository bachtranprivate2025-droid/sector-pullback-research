"""Intraday bars for the sector-rotation ETFs (yfinance): 1h for ~730 days and 5m for ~60 days.
Output: data/etf_1h.csv.gz and data/etf_5m.csv.gz (symbol, ts [America/New_York], o, h, l, c, v)."""
import time
import pandas as pd
import yfinance as yf

T = ("SPY QQQ XLK XLF XLV XLY XLC XLI XLP XLE XLU XLRE XLB SMH SOXX DRAM IGV SKYY CIBR BUG ARKK ARKW KRE KBE "
     "KIE IAK HYG JNK XBI IBB ARKG PJP IHE ITB XHB ITA XAR SHLD PAVE IFRA XOP IEO URA URNM ICLN TAN XME PICK "
     "COPX LIT REMX GDX GDXJ JETS PEJ IBIT ETHA BSOL WGMI BLOK").split()

def grab(interval, period, out):
    frames, bad = [], []
    for i in range(0, len(T), 20):
        chunk = T[i:i + 20]
        for a in range(3):
            try:
                df = yf.download(chunk, period=period, interval=interval, auto_adjust=False, prepost=False,
                                 group_by="ticker", threads=True, progress=False)
                break
            except Exception as ex:  # noqa: BLE001
                print("err", ex); time.sleep(15)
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
        time.sleep(2)
    pd.concat(frames).to_csv(out, index=False, compression="gzip")
    print(interval, "ok", len(frames), "bad", bad)

grab("1h", "730d", "data/etf_1h.csv.gz")
grab("5m", "60d", "data/etf_5m.csv.gz")
