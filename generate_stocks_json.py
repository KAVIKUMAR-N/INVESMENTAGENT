import requests
import pandas as pd
import json
from io import StringIO
import yfinance as yf

# Step 1: Get NSE stocks
print("📥 Fetching NSE data...")
url = "https://archives.nseindia.com/content/equities/EQUITY_L.csv"
headers = {"User-Agent": "Mozilla/5.0"}
response = requests.get(url, headers=headers)
response.raise_for_status()
df = pd.read_csv(StringIO(response.text))

df = df[['SYMBOL', 'NAME OF COMPANY']]
df['SYMBOL'] = df['SYMBOL'].str.strip().str.upper() + '.NS'
df['NAME OF COMPANY'] = df['NAME OF COMPANY'].str.title().str.strip()

nse_stocks = [{"symbol": row['SYMBOL'], "name": f"{row['NAME OF COMPANY']} (NSE)"} for _, row in df.iterrows()]

# Step 2: Add selected BSE stocks
print("📥 Fetching BSE data...")
bse_tickers = [
    "RELIANCE.BO", "TCS.BO", "INFY.BO", "HDFCBANK.BO", "ICICIBANK.BO",
    "BHARTIARTL.BO", "ITC.BO", "LT.BO", "SBIN.BO", "AXISBANK.BO"
]

bse_stocks = []
for ticker in bse_tickers:
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        name = info.get("longName") or info.get("shortName") or ticker
        bse_stocks.append({
            "symbol": ticker,
            "name": f"{name} (BSE)"
        })
    except Exception as e:
        print(f"⚠️ Error fetching {ticker}: {e}")

# Step 3: Combine and save
all_stocks = nse_stocks + bse_stocks

with open("stocks.json", "w", encoding="utf-8") as f:
    json.dump(all_stocks, f, indent=2)

print(f"✅ Created stocks.json with {len(all_stocks)} entries (NSE + BSE).")
