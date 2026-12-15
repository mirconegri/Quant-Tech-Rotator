# Quant-Tech-Rotator

[![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Alpaca API](https://img.shields.io/badge/Alpaca-REST_API-FCDA05?style=for-the-badge&logo=alpaca&logoColor=black)](https://alpaca.markets/)
[![Status](https://img.shields.io/badge/Status-Paper_Trading-orange?style=for-the-badge)]()
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)

> **[Visit the project website](https://quant-tech-rotator.mirconegri.com)**

An automated quantitative trading script executing a **Cross-Sectional Momentum strategy** on top US Tech stocks. Powered by the Alpaca Paper Trading API, it dynamically rebalances a portfolio monthly while employing strict macroeconomic crash filters.

This project is the culmination of a 5-phase research journey into algorithmic trading, moving from theoretical retail indicators to institutional-grade systematic execution.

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

This project was developed through a rigorous 5-phase research pipeline, moving away from subjective chart reading toward purely data-driven mathematics:

1. **Awareness:** Acknowledging the limitations and lag of standard retail indicators (RSI, MACD).
2. **Adaptive Volatility:** Understanding market regimes and the dangers of applying static strategies to dynamic markets.
3. **Multi-Factor Models & Alpha Decay:** Testing institutional equations (e.g., GTJA191 dataset) and discovering how public formulas lose their edge over time due to high-frequency arbitrage.
4. **Multi-Asset Architecture:** Developing a custom AI-assisted Cross-Sectional algorithm. Backtesting on the S&P 500 during development reported a **1.21 Sharpe Ratio** and a +40% annual return (2024 data) with minimal drawdown.
5. **Paper Trading (Current):** Connecting the mathematical brain to real-time market data via the Alpaca REST API to test execution, slippage, and latency with simulated funds.

## Strategy Logic

The algorithm operates on a strict monthly rebalancing schedule (stateless execution).

- **Universe:** 10 Mega-Cap Tech stocks (`AAPL, MSFT, NVDA, GOOGL, AMZN, META, TSLA, NFLX, AVGO, TSM`).
- **Momentum Calculation:** Measures the 60-day Rate of Change (RoC) for all assets.
- **Selection:** Ranks the universe and selects the **Top 3** performing stocks.
- **Crash Filter (Risk Management):** If a stock is in the Top 3 but its 60-day momentum is negative, it is discarded. If all stocks are negative, the bot sells everything and holds 100% Cash to survive market crashes.
- **Allocation:** Equal weight (one third of total equity per position) distributed via fractional shares.

## Tech Stack and Design Decisions

- **Language:** Python 3.13
- **Market Data:** `yfinance` (Pandas-based historical data parsing)
- **Broker Integration:** `requests` (Alpaca REST API, paper trading endpoint `paper-api.alpaca.markets`)

### Why pure `requests` instead of the official Alpaca SDK?

During development on Python 3.13, the official `alpaca-trade-api` caused fatal compilation errors due to its `PyYAML` dependency requiring heavy C++ Build Tools. To keep the script lightweight, portable, and completely dependency-free regarding OS-level compilers, the broker communication was rewritten using pure HTTP REST calls via the standard `requests` library.

## Project Structure

```
Quant-Tech-Rotator/
├── monthly_executor.py   # Main bot logic (data fetching, math, API execution)
├── requirements.txt      # Python dependencies
├── images/               # README diagram (monthly rotation flow)
├── .env.example          # Template for Alpaca API keys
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

3. Configure your API keys. **Never commit your real keys!** Replace the `API_KEY` and `SECRET_KEY` placeholders at the top of `monthly_executor.py` with your Alpaca paper trading keys (see `.env.example` for the key names). The script file is tracked by git, so do not commit it after adding real keys.

## Usage

Run the script on the first trading day of the month, ideally 1 hour before market close:

```bash
python monthly_executor.py
```

**Expected Output:**

```text
Starting market scan (Direct REST Method)...
[*********************100%***********************]  10 of 10 completed
Top 3 selected for this month: ['MSFT', 'TSM', 'AMZN']
Closing existing positions...
Total equity: $100000.00. Buying $33333.33 per position.
Order Sent: BOUGHT MSFT
Order Sent: BOUGHT TSM
Order Sent: BOUGHT AMZN
Monthly rebalancing completed successfully!
```

## Configuration and Environment

| Item | Value | Notes |
| --- | --- | --- |
| `API_KEY` | *(your Alpaca key)* | Placeholder at the top of `monthly_executor.py` |
| `SECRET_KEY` | *(your Alpaca secret)* | Placeholder at the top of `monthly_executor.py` |
| `BASE_URL` | `https://paper-api.alpaca.markets` | Paper trading endpoint — no real money is used |

**Security notes:**

- **Token handling:** Never commit your Alpaca `API_KEY` or `SECRET_KEY` to GitHub. The repository uses `.gitignore` to prevent uploading environment files — but note that `monthly_executor.py` itself is tracked, so keep real keys out of it when committing.
- **Execution:** The script is entirely stateless. It wipes current positions and repurchases the new allocation. Do not run this script multiple times a day, or you will lose capital to broker spread/slippage. Run it strictly **once a month**.

## Contributing

Contributions are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) for how to contribute.

Maintained by **Mirco Negri** — Computer Science @ UniTrento.

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
