import yfinance as yf
import requests
import time

# --- 1. CONFIGURATION ---
API_KEY = 'INSERT_YOUR_API_KEY_HERE'
SECRET_KEY = 'INSERT_YOUR_SECRET_KEY_HERE'
BASE_URL = 'https://paper-api.alpaca.markets'

HEADERS = {
    "APCA-API-KEY-ID": API_KEY,
    "APCA-API-SECRET-KEY": SECRET_KEY
}

# --- 2. UNIVERSE DEFINITION ---
tickers = ["AAPL", "MSFT", "NVDA", "GOOGL", "AMZN", "META", "TSLA", "NFLX", "AVGO", "TSM"]

def run_rebalancing():
    print("Starting market scan (Direct REST Method)...")

    # --- 3. MOMENTUM CALCULATION (Last 60 days) ---
    data = yf.download(tickers, period="4mo", interval="1d")["Close"]
    momentum_60 = data.pct_change(periods=60).iloc[-1].dropna()

    # --- 4. SELECTION & RISK FILTER ---
    ranking = momentum_60.sort_values(ascending=False)
    top_3 = ranking[ranking > 0].head(3).index.tolist()

    print(f"Top 3 selected for this month: {top_3}")

    # --- 5. ALPACA EXECUTION ---
    print("Closing existing positions...")
    requests.delete(f"{BASE_URL}/v2/positions", headers=HEADERS)
    time.sleep(3)  # Pause to allow servers to process

    if not top_3:
        print("No stock has positive momentum. Holding 100% CASH.")
        return

    account_resp = requests.get(f"{BASE_URL}/v2/account", headers=HEADERS).json()

    if 'equity' not in account_resp:
        print(f"Alpaca connection error: {account_resp}")
        print("Make sure you have correctly pasted your API Keys!")
        return

    equity = float(account_resp['equity'])
    budget_per_stock = equity / len(top_3)

    print(f"Total equity: ${equity:.2f}. Buying ${budget_per_stock:.2f} per position.")

    # Submit fractional buy orders
    for ticker in top_3:
        order_data = {
            "symbol": ticker,
            "notional": str(round(budget_per_stock, 2)),
            "side": "buy",
            "type": "market",
            "time_in_force": "day"
        }
        res = requests.post(f"{BASE_URL}/v2/orders", json=order_data, headers=HEADERS)

        if res.status_code in [200, 201]:
            print(f"✅ Order Sent: BOUGHT {ticker}")
        else:
            print(f"❌ Error on {ticker}: {res.json()}")

    print("Monthly rebalancing completed successfully!")

if __name__ == "__main__":
    run_rebalancing()
