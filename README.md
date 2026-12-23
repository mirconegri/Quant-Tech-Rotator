# Quant-Tech-Rotator

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Alpaca API](https://img.shields.io/badge/Alpaca-REST_API-FCDA05?style=for-the-badge&logo=alpaca&logoColor=black)](https://alpaca.markets/)
[![Status](https://img.shields.io/badge/Status-Paper_Trading-orange?style=for-the-badge)]()
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)

> **[Visit the project website](https://quant-tech-rotator.mirconegri.com)**

A quantitative trading script executing a **Cross-Sectional Momentum strategy** on 10 US mega-cap tech stocks. Run manually once a month, it ranks the universe by 60-trading-day momentum, keeps only the strictly positive performers (up to 3), and rebalances an Alpaca **paper trading** account into them in equal shares — or holds 100% cash when none qualifies.

This project is the culmination of a 5-phase research journey into algorithmic trading, moving from theoretical retail indicators to systematic execution.

## Table of Contents

- [Preview](#preview)
- [The Quant Journey](#the-quant-journey)
- [Strategy Logic](#strategy-logic)
- [Tech Stack and Design Decisions](#tech-stack-and-design-decisions)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Usage](#usage)
- [Configuration and Environment](#configuration-and-environment)
- [Contributing](#contributing)
- [License](#license)

## Preview

![Monthly rotation flow diagram](images/rotation-flow.png)

How one monthly run works, from the 10-ticker universe to the Alpaca paper orders. Diagram of `monthly_executor.py`: it shows the strategy logic, not performance results.

## The Quant Journey

This project was developed through a 5-phase research pipeline, moving away from subjective chart reading toward purely data-driven mathematics:

1. **Awareness:** Acknowledging the limitations and lag of standard retail indicators (RSI, MACD).
2. **Adaptive Volatility:** Understanding market regimes and the dangers of applying static strategies to dynamic markets.
3. **Multi-Factor Models & Alpha Decay:** Testing institutional equations (e.g., GTJA191 dataset) and discovering how public formulas lose their edge over time due to high-frequency arbitrage.
4. **Multi-Asset Architecture:** Developing a custom AI-assisted Cross-Sectional algorithm. Backtesting on the S&P 500 during development reported a 1.21 Sharpe Ratio and a +40% annual return (2024 data) with minimal drawdown. That backtest is **not in this repository** — no backtest code, dataset, or results are shipped here, so those figures cannot be reproduced or verified from this repo and are not a performance claim for the script below.
5. **Paper Trading (Current):** Connecting the ranking logic to daily market data (`yfinance`) and order execution via the Alpaca REST API, to test execution with simulated funds. The script contains no slippage or latency measurement.

## Strategy Logic

The script is stateless and meant to be run manually once a month; no scheduler is included in the repository.

- **Universe:** 10 Mega-Cap Tech stocks (`AAPL, MSFT, NVDA, GOOGL, AMZN, META, TSLA, NFLX, AVGO, TSM`).
- **Momentum Calculation:** Rate of Change (RoC) over the last **60 trading days** for every asset, computed from 4 months of daily closing prices (`pct_change(periods=60)`).
- **Selection:** Ranks the universe by momentum, keeps only stocks with **strictly positive** momentum (zero does not qualify), and selects up to the **Top 3**.
- **Crash Filter (Risk Management):** A stock whose 60-trading-day momentum is zero or negative is discarded, even if it ranks in the Top 3. If no stock has positive momentum, the script closes all positions and holds 100% cash.
- **Allocation:** Total account equity is split equally **among the selected stocks** and invested via fractional (notional) market orders: one third each when three stocks qualify, half each when two qualify, and the full equity in a single stock when only one qualifies. No cash is held back for the empty slots.

## Tech Stack and Design Decisions

- **Language:** Python 3.10+ (developed on Python 3.13)
- **Market Data:** `yfinance>=1.5.0` (daily closing prices, parsed with `pandas>=2.3.0`)
- **Broker Integration:** `requests>=2.32.0` (Alpaca REST API, paper trading endpoint `paper-api.alpaca.markets`)

### Why pure `requests` instead of the official Alpaca SDK?

During development on Python 3.13, the official `alpaca-trade-api` caused fatal compilation errors due to its `PyYAML` dependency requiring heavy C++ Build Tools. To keep the script lightweight and portable, with no OS-level compiler requirement, the broker communication was rewritten using pure HTTP REST calls via the `requests` library.

## Project Structure

```
Quant-Tech-Rotator/
├── monthly_executor.py   # Main bot logic (data fetching, math, API execution)
├── requirements.txt      # Python dependencies
├── images/
│   └── rotation-flow.png # README diagram (monthly rotation flow)
├── .env.example          # Template for Alpaca API keys (copy to .env)
├── .gitignore            # Keeps .env and virtual environments out of git
├── CONTRIBUTING.md
├── LICENSE
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.10+
- An [Alpaca](https://alpaca.markets/) account (Paper Trading dashboard)

### Installation

1. Clone the repository:

```bash
git clone https://github.com/mirconegri/Quant-Tech-Rotator.git
cd Quant-Tech-Rotator
```

2. Create a virtual environment and install dependencies:

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

3. Configure your API keys. **Never commit your real keys!** Copy the template to `.env` (which is gitignored) and fill in your Alpaca paper trading keys:

```bash
cp .env.example .env   # Windows: copy .env.example .env
```

```text
API_KEY=your_paper_api_key
SECRET_KEY=your_paper_secret_key
```

Alternatively, export `API_KEY` and `SECRET_KEY` in the environment; exported variables take precedence over `.env`. The script reads the keys from the environment or `.env` at startup and stops with an explanatory message if they are missing — do not write real keys into `monthly_executor.py`, which is tracked by git.

## Usage

Run the script manually on the first trading day of the month, ideally 1 hour before market close. No scheduler is included; wrapping it in cron or a similar tool is up to you.

```bash
python monthly_executor.py
```

**Expected Output** (tickers and amounts are an example; the `yfinance` progress line may vary):

```text
Starting market scan (Direct REST Method)...
[*********************100%***********************]  10 of 10 completed
Top 3 selected for this month: ['MSFT', 'TSM', 'AMZN']
Closing existing positions...
Total equity: $100000.00. Buying $33333.33 per position.
✅ Order Sent: BOUGHT MSFT
✅ Order Sent: BOUGHT TSM
✅ Order Sent: BOUGHT AMZN
Monthly rebalancing completed successfully!
```

When fewer than three stocks have strictly positive momentum, the selected list is shorter and each position gets a larger share (half the equity each for two stocks, all of it for one). When none qualifies, the output ends with `No stock has positive momentum. Holding 100% CASH.` after the existing positions are closed. A rejected order prints a `❌ Error on <ticker>: ...` line with the Alpaca response instead of the confirmation.

## Configuration and Environment

| Item | Value | Notes |
| --- | --- | --- |
| `API_KEY` | *(your Alpaca paper key)* | Environment variable or `.env` file (see `.env.example`) |
| `SECRET_KEY` | *(your Alpaca paper secret)* | Environment variable or `.env` file (see `.env.example`) |
| `BASE_URL` | `https://paper-api.alpaca.markets` | Hardcoded paper trading endpoint — no real money is used |

**Security notes:**

- **Token handling:** Never commit your Alpaca `API_KEY` or `SECRET_KEY` to GitHub. Keys live in the environment or in `.env`, which `.gitignore` keeps out of git; `monthly_executor.py` contains no keys.
- **Execution:** The script is entirely stateless. Each run closes all current positions, waits 3 seconds, then buys the new allocation; it does not check the close-positions response or confirm order fills. Do not run this script multiple times a day, or you will lose capital to broker spread/slippage. Run it strictly **once a month**.

## Contributing

Contributions are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) for how to contribute.

Maintained by **Mirco Negri** — Computer Science @ UniTrento.

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
