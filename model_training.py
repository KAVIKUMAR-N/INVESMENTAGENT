# ---- train_model.py ----
import yfinance as yf
import pandas as pd
import xgboost as xgb
import pickle
from datetime import datetime
from collections import Counter

def download_stock_data(ticker, start_date, end_date):
    try:
        data = yf.download(ticker, start=start_date, end=end_date)
        if data.empty or len(data) < 200:
            print(f"Skipping {ticker} due to insufficient data")
            return None

        data['Return'] = data['Close'].pct_change()
        data['SMA_50'] = data['Close'].rolling(window=50).mean()
        data['SMA_200'] = data['Close'].rolling(window=200).mean()
        
        data['future_return'] = (data['Close'].shift(-10) - data['Close']) / data['Close']
        data['Target'] = data['future_return'].apply(
            lambda x: 2 if x > 0.03 else (0 if x < -0.03 else 1))

        return data.dropna()
    except Exception as e:
        print(f"Error processing {ticker}: {str(e)}")
        return None

# Mixed US + Indian stocks
tickers = [
'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', # US Stocks
'RELIANCE.NS', 'TATASTEEL.NS', 'INFY.NS', # NSE Stocks
'HDFCBANK.NS', 'TCS.NS', 'BHARTIARTL.NS',
'RELIANCE.BO', 'TATASTEEL.BO', 'INFY.BO', # BSE Stocks
'HDFCBANK.BO', 'TCS.BO', 'BHARTIARTL.BO'
]

start_date = '2015-01-01'
end_date = datetime.now().strftime('%Y-%m-%d')
all_data = []

for ticker in tickers:
    print(f"Processing {ticker}")
    data = download_stock_data(ticker, start_date, end_date)
    if data is not None:
        all_data.append(data)

if not all_data:
    raise ValueError("No valid stock data downloaded")

df = pd.concat(all_data)
features = ['Return', 'SMA_50', 'SMA_200']
X = df[features]
y = df['Target']

print("Class distribution:", Counter(y))

model = xgb.XGBClassifier(
    objective="multi:softprob",
    num_class=3,
    use_label_encoder=False,
    eval_metric='mlogloss',
    n_estimators=300,
    max_depth=6,
    learning_rate=0.05,
    subsample=0.8,
    colsample_bytree=0.8
)
model.fit(X, y)

with open("model.pkl", "wb") as f:
    pickle.dump(model, f)

print("Model saved as model.pkl")
