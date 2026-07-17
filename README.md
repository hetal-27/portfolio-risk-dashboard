# Portfolio Risk & Optimization Terminal

A live, interactive dashboard that pulls real-time stock prices, computes institutional-grade risk metrics, and runs Monte Carlo simulation to find the mathematically optimal portfolio weighting — built with Flask, yfinance, and NumPy.

**Live demo:** https://portfolio-risk-dashboard-ftsh.onrender.com/

## What it does

Enter any combination of stocks (Indian or global — search by company name, not just ticker) with your target weights, and the app:

- Pulls live price history via Yahoo Finance
- Computes **annualized volatility, Sharpe ratio, maximum drawdown, 95% historical Value-at-Risk, and beta** against the Nifty 50
- Renders a **correlation heatmap** across your holdings to visually flag hidden concentration risk
- Runs a **Monte Carlo simulation** of 2,000 randomly weighted portfolios using the same holdings, plots them as a risk-vs-return scatter, and identifies the max-Sharpe-ratio optimal allocation — a live implementation of Modern Portfolio Theory's efficient frontier
- Auto-refreshes on an interval so the analysis stays current, not a one-time snapshot
- Explains every metric in plain-English paragraphs with your specific numbers plugged in, not generic boilerplate

## Why

Most student finance projects stop at pulling data and plotting a price chart. This goes a step further into actual portfolio theory — the same risk framework (VaR, Sharpe, mean-variance optimization) used on real risk desks — and makes it interactive rather than a static analysis.

## Tech stack

- **Backend:** Flask, Python
- **Data:** yfinance (Yahoo Finance), live company search via Yahoo's search API
- **Computation:** NumPy, pandas — covariance matrices, Monte Carlo simulation, historical VaR
- **Frontend:** Chart.js for the efficient frontier scatter plot, vanilla JS for the autocomplete search
- **Deployment:** Render, gunicorn

## Key methodology notes

- **Volatility** is computed from the full covariance matrix of holdings, not a naive weighted average of individual stock volatilities — this correctly captures how correlation between holdings amplifies or dampens overall portfolio risk.
- **The efficient frontier** is approximated via Monte Carlo simulation (2,000 random weight combinations of the same holdings) rather than closed-form quadratic optimization — a deliberate tradeoff for transparency and simplicity over a `scipy.optimize` solver.
- **VaR** uses the historical simulation method (5th percentile of observed daily returns), not a parametric/normal-distribution assumption.

## Running locally

```bash
git clone https://github.com/hetal-27/portfolio-risk-dashboard.git
cd portfolio-risk-dashboard
pip3 install -r requirements.txt
python3 app.py
```

Then open `http://127.0.0.1:5000` in your browser.

## Known limitations

- Beta is currently benchmarked against the Nifty 50 regardless of portfolio composition — a meaningful comparison for Indian holdings, less so for a portfolio of purely US stocks.
- Price data is delayed (not true real-time tick data), consistent with Yahoo Finance's free API.
- Render's free tier spins down after 15 minutes of inactivity — the first request after idle time may take 30-50 seconds to respond.

## Roadmap

- Dynamic benchmark selection based on portfolio composition (S&P 500 vs Nifty 50)
- AI-generated plain-English portfolio commentary via the Claude API
- Persistent portfolios (save/reload without re-entering holdings each time)
