# Contributing to Quant-Tech-Rotator

Contributions are welcome — especially improvements to the strategy logic, risk filters, or execution safety.

## How to contribute

1. Fork the repository.
2. Create a branch for your change (`git checkout -b feature/your-feature`).
3. Commit your changes with a clear message in English.
4. Open a Pull Request describing what you changed and how you tested it.

## Guidelines

- **Never commit real API keys.** Keys are read from the environment or a local `.env` file (copy `.env.example` to `.env` and fill it in; `.env` is gitignored). Do not write keys into `monthly_executor.py`. Test only against the Alpaca paper trading endpoint (`paper-api.alpaca.markets`) — never against a live brokerage account.
- Keep the monthly, stateless execution model: do not add intraday trading or automatic re-runs without discussion.
- If you change the universe, momentum window, selection rules, allocation, or crash filter, update the Strategy Logic section in `README.md` (and the Preview diagram, if it no longer matches) in the same change.
- Test changes with paper funds only, and run the script at most once per test cycle.
