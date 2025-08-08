from flask import Flask, render_template, request
from datetime import datetime, timedelta
import yfinance as yf
import pickle
import numpy as np

app = Flask(__name__)

# Load trained model
with open("model.pkl", "rb") as f:
    model = pickle.load(f)

# Feature calculation
def compute_features(df):
    df["Return"] = df["Close"].pct_change()
    df["SMA_50"] = df["Close"].rolling(window=50).mean()
    df["SMA_200"] = df["Close"].rolling(window=200).mean()
    return df.dropna()

@app.route("/", methods=["GET", "POST"])
def index():
    recommendation = None
    confidence = None
    selected_ticker = ""
    custom_ticker = ""
    error = ""
    
    # Start and end dates blank initially
    start_date = ""
    end_date = ""

    if request.method == "POST":
        selected_ticker = request.form.get("ticker", "").strip()
        custom_ticker = request.form.get("customTicker", "").strip()
        start_date_str = request.form.get("start", "").strip()
        end_date_str = request.form.get("end", "").strip()

        ticker = custom_ticker or selected_ticker

        if not ticker:
            error = "Please select or enter a stock symbol."
        elif not start_date_str or not end_date_str:
            error = "Please select both start and end dates."
        else:
            try:
                # Convert string to date
                user_start = datetime.strptime(start_date_str, "%Y-%m-%d").date()
                user_end = datetime.strptime(end_date_str, "%Y-%m-%d").date()

                # Subtract buffer for moving averages
                historical_start = user_start - timedelta(days=300)

                # Download stock data
                df = yf.download(ticker, start=historical_start.isoformat(), end=user_end.isoformat())

                if df.empty or len(df) < 200:
                    raise ValueError(f"Not enough data. Only {len(df)} rows found. Please select a wider date range.")

                df = compute_features(df)

                # Filter for selected period
                df = df[(df.index.date >= user_start) & (df.index.date <= user_end)]

                if df.empty:
                    raise ValueError("No data available for prediction in the selected range.")

                # Use last row for prediction
                latest = df.iloc[-1][["Return", "SMA_50", "SMA_200"]].values.reshape(1, -1)
                pred = model.predict(latest)[0]
                prob = model.predict_proba(latest)[0][pred]

                label_map = {0: "Sell", 1: "Hold", 2: "Buy"}
                recommendation = label_map[pred]
                confidence = round(prob * 100, 2)

            except Exception as e:
                error = f"Error fetching or processing data: {e}"

        start_date = start_date_str
        end_date = end_date_str

    return render_template(
        "index.html",
        recommendation=recommendation,
        confidence=confidence,
        selected_ticker=selected_ticker,
        custom_ticker=custom_ticker,
        error=error,
        start_date=start_date,
        end_date=end_date
    )

if __name__ == "__main__":
    app.run(debug=True)
