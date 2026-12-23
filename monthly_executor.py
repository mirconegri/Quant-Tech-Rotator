import os
import time
from pathlib import Path

import requests
import yfinance as yf


def load_env_file():
    """Load KEY=value pairs from a .env file next to this script.

    Variables already set in the environment take precedence, so exported
    values win over the file. A missing .env is fine: exported variables
    alone are enough.
    """
    env_path = Path(__file__).with_name(".env")
    if not env_path.is_file():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip().strip("'\""))


load_env_file()

# --- 1. CONFIGURATION ---
# Keys come from the environment or a local .env file (see .env.example).
# Never write real keys into this tracked file.
API_KEY = os.getenv("API_KEY", "")
SECRET_KEY = os.getenv("SECRET_KEY", "")
BASE_URL = 'https://paper-api.alpaca.markets'

HEADERS = {
    "APCA-API-KEY-ID": API_KEY,
    "APCA-API-SECRET-KEY": SECRET_KEY
}

# --- 2. UNIVERSE DEFINITION ---
tickers = ["AAPL", "MSFT", "NVDA", "GOOGL", "AMZN", "META", "TSLA", "NFLX", "AVGO", "TSM"]

def run_rebalancing():
    if not API_KEY or not SECRET_KEY or API_KEY.startswith("INSERT_") or SECRET_KEY.startswith("INSERT_"):
        print("Alpaca API keys are missing. Copy .env.example to .env and fill in "
              "API_KEY and SECRET_KEY, or export them in the environment.")
        return

    print("Starting market scan (Direct REST Method)...")

    # --- 3. MOMENTUM CALCULATION (last 60 trading days) ---
    data = yf.download(tickers, period="4mo", interval="1d")["Close"]
    momentum_60 = data.pct_change(periods=60).iloc[-1].dropna()

    # --- 4. SELECTION & RISK FILTER ---
    # Only strictly positive momentum qualifies; zero is discarded too.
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
        print("Make sure you have correctly set your API Keys!")
        return

    equity = float(account_resp['equity'])
    # Equity is split equally among the selected stocks: one third each
    # when three qualify, half each when two qualify, all of it when one does.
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
