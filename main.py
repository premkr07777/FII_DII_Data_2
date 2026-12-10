import sys, json, os, datetime as dt
from zoneinfo import ZoneInfo
from fetch_data import fetch
from render import render
from notify import send_telegram

IST = ZoneInfo("Asia/Kolkata")

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    force = "--force" in sys.argv          # skip the "is data for today?" check
    data = json.load(open(args[0])) if args else fetch()
    print("Data:", data)

    if not args and not force:
        data_date = dt.datetime.strptime(data["date"], "%d-%b-%Y").date()
        if data_date != dt.datetime.now(IST).date():
            print(f"NSE data is for {data_date}, not today (holiday or not yet published). Skipping.")
            sys.exit(0)

    out = render(data)
    print("Saved:", out)
    send_telegram(out, f"FII/DII update {data['date']}")
