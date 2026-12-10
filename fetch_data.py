"""Fetch provisional FII/DII cash-market data from NSE."""
import time, requests

HOME = "https://www.nseindia.com"
API = "https://www.nseindia.com/api/fiidiiTradeReact"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://www.nseindia.com/reports/fii-dii",
}

def _num(x):
    return float(str(x).replace(",", "").strip())

def fetch(retries=3):
    last = None
    for i in range(retries):
        try:
            s = requests.Session()
            s.headers.update(HEADERS)
            s.get(HOME, timeout=15)                    # sets cookies NSE needs
            s.get(HOME + "/reports/fii-dii", timeout=15)
            r = s.get(API, timeout=15)
            r.raise_for_status()
            rows = r.json()
            out = {"date": rows[0]["date"]}            # e.g. "09-Dec-2026"
            for row in rows:
                cat = row["category"].upper()
                key = "DII" if cat.startswith("DII") else "FII" if cat.startswith("FII") else None
                if key:
                    out[key] = _num(row["netValue"])
            if "DII" not in out or "FII" not in out:
                raise ValueError(f"Unexpected NSE response: {rows}")
            out["NET"] = round(out["DII"] + out["FII"], 2)
            return out
        except Exception as e:
            last = e
            time.sleep(5 * (i + 1))
    raise RuntimeError(f"NSE fetch failed: {last}")

if __name__ == "__main__":
    print(fetch())
