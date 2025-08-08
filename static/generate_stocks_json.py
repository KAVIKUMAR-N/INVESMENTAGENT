import requests
import pandas as pd
import json
from io import StringIO

# NSE equity list URL (CSV format)
url = "https://archives.nseindia.com/content/equities/EQUITY_L.csv"
headers = {"User-Agent": "Mozilla/5.0"}

# Fetch and read CSV data
response = requests.get(url, headers=headers)
response.raise_for_status()  # Raise error if request fails
df = pd.read_csv(StringIO(response.text))

# Clean and format columns
df = df[['SYMBOL', 'NAME OF COMPANY']]
df['SYMBOL'] = df['SYMBOL'].str.strip().str.upper() + '.NS'
df['NAME OF COMPANY'] = df['NAME OF COMPANY'].str.title().str.strip()

# Build JSON list
stock_list = [{"symbol": row['SYMBOL'], "name": row['NAME OF COMPANY']} for _, row in df.iterrows()]

# Save to JSON file
with open("stocks.json", "w", encoding="utf-8") as f:
    json.dump(stock_list, f, indent=2)

print(f"✅ Created stocks.json with {len(stock_list)} entries.")
