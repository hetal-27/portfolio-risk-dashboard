from flask import Flask, render_template, request, redirect, url_for
import yfinance as yf
import pandas as pd
import numpy as np
import os
import datetime

app = Flask(__name__)

RISK_FREE_RATE = 0.065
TRADING_DAYS = 252
BENCHMARK_TICKER = '^NSEI'
REFRESH_INTERVAL_SECONDS = 120
# A curated list of NSE-listed companies spanning large, mid, and small
# caps across sectors - not just the obvious Nifty 50 names. This powers
# the autocomplete search so people can find a stock by company name
# instead of needing to already know its ticker symbol.
STOCK_DATABASE = [
    {'name': 'Reliance Industries', 'ticker': 'RELIANCE.NS'},
    {'name': 'Tata Consultancy Services', 'ticker': 'TCS.NS'},
    {'name': 'HDFC Bank', 'ticker': 'HDFCBANK.NS'},
    {'name': 'Infosys', 'ticker': 'INFY.NS'},
    {'name': 'ICICI Bank', 'ticker': 'ICICIBANK.NS'},
    {'name': 'State Bank of India', 'ticker': 'SBIN.NS'},
    {'name': 'Bharti Airtel', 'ticker': 'BHARTIARTL.NS'},
    {'name': 'Hindustan Unilever', 'ticker': 'HINDUNILVR.NS'},
    {'name': 'ITC', 'ticker': 'ITC.NS'},
    {'name': 'Larsen & Toubro', 'ticker': 'LT.NS'},
    {'name': 'Kotak Mahindra Bank', 'ticker': 'KOTAKBANK.NS'},
    {'name': 'Axis Bank', 'ticker': 'AXISBANK.NS'},
    {'name': 'Bajaj Finance', 'ticker': 'BAJFINANCE.NS'},
    {'name': 'Maruti Suzuki', 'ticker': 'MARUTI.NS'},
    {'name': 'Asian Paints', 'ticker': 'ASIANPAINT.NS'},
    {'name': 'Sun Pharmaceutical', 'ticker': 'SUNPHARMA.NS'},
    {'name': 'Titan Company', 'ticker': 'TITAN.NS'},
    {'name': 'Wipro', 'ticker': 'WIPRO.NS'},
    {'name': 'Adani Enterprises', 'ticker': 'ADANIENT.NS'},
    {'name': 'Adani Ports', 'ticker': 'ADANIPORTS.NS'},
    {'name': 'Tata Motors', 'ticker': 'TATAMOTORS.NS'},
    {'name': 'Tata Steel', 'ticker': 'TATASTEEL.NS'},
    {'name': 'Mahindra & Mahindra', 'ticker': 'M&M.NS'},
    {'name': 'JSW Steel', 'ticker': 'JSWSTEEL.NS'},
    {'name': 'NTPC', 'ticker': 'NTPC.NS'},
    {'name': 'Power Grid Corporation', 'ticker': 'POWERGRID.NS'},
    {'name': 'Coal India', 'ticker': 'COALINDIA.NS'},
    {'name': 'Oil and Natural Gas Corporation', 'ticker': 'ONGC.NS'},
    {'name': 'Hindalco Industries', 'ticker': 'HINDALCO.NS'},
    {'name': 'UltraTech Cement', 'ticker': 'ULTRACEMCO.NS'},
    {'name': 'Nestle India', 'ticker': 'NESTLEIND.NS'},
    {'name': 'HCL Technologies', 'ticker': 'HCLTECH.NS'},
    {'name': 'Tech Mahindra', 'ticker': 'TECHM.NS'},
    {'name': 'Dr Reddys Laboratories', 'ticker': 'DRREDDY.NS'},
    {'name': 'Cipla', 'ticker': 'CIPLA.NS'},
    {'name': 'Divis Laboratories', 'ticker': 'DIVISLAB.NS'},
    {'name': 'Britannia Industries', 'ticker': 'BRITANNIA.NS'},
    {'name': 'Grasim Industries', 'ticker': 'GRASIM.NS'},
    {'name': 'IndusInd Bank', 'ticker': 'INDUSINDBK.NS'},
    {'name': 'Bajaj Auto', 'ticker': 'BAJAJ-AUTO.NS'},
    {'name': 'Eicher Motors', 'ticker': 'EICHERMOT.NS'},
    {'name': 'SBI Life Insurance', 'ticker': 'SBILIFE.NS'},
    {'name': 'HDFC Life Insurance', 'ticker': 'HDFCLIFE.NS'},
    {'name': 'Bajaj Finserv', 'ticker': 'BAJAJFINSV.NS'},
    {'name': 'Shree Cement', 'ticker': 'SHREECEM.NS'},
    {'name': 'Apollo Hospitals', 'ticker': 'APOLLOHOSP.NS'},
    {'name': 'Vedanta', 'ticker': 'VEDL.NS'},
    {'name': 'Zomato', 'ticker': 'ZOMATO.NS'},
    {'name': 'Paytm (One97 Communications)', 'ticker': 'PAYTM.NS'},
    {'name': 'Nykaa (FSN E-Commerce)', 'ticker': 'NYKAA.NS'},
    {'name': 'PolicyBazaar (PB Fintech)', 'ticker': 'POLICYBZR.NS'},
    {'name': 'Suzlon Energy', 'ticker': 'SUZLON.NS'},
    {'name': 'Yes Bank', 'ticker': 'YESBANK.NS'},
    {'name': 'IRCTC', 'ticker': 'IRCTC.NS'},
    {'name': 'IDFC First Bank', 'ticker': 'IDFCFIRSTB.NS'},
    {'name': 'Punjab National Bank', 'ticker': 'PNB.NS'},
    {'name': 'Bank of Baroda', 'ticker': 'BANKBARODA.NS'},
    {'name': 'DLF', 'ticker': 'DLF.NS'},
    {'name': 'Godrej Properties', 'ticker': 'GODREJPROP.NS'},
    {'name': 'Trent', 'ticker': 'TRENT.NS'},
    {'name': 'Zydus Lifesciences', 'ticker': 'ZYDUSLIFE.NS'},
    {'name': 'Lupin', 'ticker': 'LUPIN.NS'},
    {'name': 'Ashok Leyland', 'ticker': 'ASHOKLEY.NS'},
    {'name': 'Bharat Electronics', 'ticker': 'BEL.NS'},
    {'name': 'Hindustan Aeronautics', 'ticker': 'HAL.NS'},
    {'name': 'Indian Railway Finance Corporation', 'ticker': 'IRFC.NS'},
    {'name': 'Railtel Corporation', 'ticker': 'RAILTEL.NS'},
    {'name': 'Central Depository Services', 'ticker': 'CDSL.NS'},
    {'name': 'Multi Commodity Exchange', 'ticker': 'MCX.NS'},
    {'name': 'Info Edge (Naukri)', 'ticker': 'NAUKRI.NS'},
    {'name': 'Persistent Systems', 'ticker': 'PERSISTENT.NS'},
    {'name': 'Mphasis', 'ticker': 'MPHASIS.NS'},
    {'name': 'Havells India', 'ticker': 'HAVELLS.NS'},
    {'name': 'Voltas', 'ticker': 'VOLTAS.NS'},
    {'name': 'Page Industries', 'ticker': 'PAGEIND.NS'},
    {'name': 'Dixon Technologies', 'ticker': 'DIXON.NS'},
    {'name': 'Polycab India', 'ticker': 'POLYCAB.NS'},
]


@app.route('/search_tickers')
def search_tickers():
    """
    Powers the autocomplete dropdown. Takes a partial company name via
    ?q=, returns up to 8 matching {name, ticker} entries as JSON. A
    simple substring match, case-insensitive - no need for anything
    fancier at this list size.
    """
    query = request.args.get('q', '').strip().lower()
    if not query:
        return {'results': []}

    matches = [
        stock for stock in STOCK_DATABASE
        if query in stock['name'].lower() or query in stock['ticker'].lower()
    ]
    return {'results': matches[:8]}


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/analyze', methods=['GET', 'POST'])
def analyze():
    if request.method == 'POST':
        tickers_raw = request.form.get('tickers', '')
        weights_raw = request.form.get('weights', '')
        return redirect(url_for('analyze', tickers=tickers_raw, weights=weights_raw))

    tickers_raw = request.args.get('tickers', '')
    weights_raw = request.args.get('weights', '')

    if not tickers_raw or not weights_raw:
        return redirect(url_for('index'))

    tickers = [t.strip().upper() for t in tickers_raw.split(',') if t.strip()]
    weights = [float(w.strip()) for w in weights_raw.split(',') if w.strip()]

    if len(tickers) != len(weights):
        return render_template(
            'index.html',
            error=f"You entered {len(tickers)} tickers but {len(weights)} weights. These must match."
        )

    if abs(sum(weights) - 100) > 0.01:
        return render_template(
            'index.html',
            error=f"Weights must add up to 100. Yours add up to {sum(weights)}."
        )

    weights = [w / 100 for w in weights]

    price_series = {}
    failed_tickers = []
    for ticker in tickers:
        history = yf.Ticker(ticker).history(period='6mo')
        if history.empty:
            failed_tickers.append(ticker)
        else:
            price_series[ticker] = history['Close']

    if failed_tickers:
        return render_template(
            'index.html',
            error=(
                f"Couldn't fetch price data for: {', '.join(failed_tickers)}. "
                "Double-check the ticker symbol (Indian stocks need a .NS suffix, "
                "e.g. RELIANCE.NS), or Yahoo Finance may be temporarily unavailable."
            )
        )

    data = pd.concat(price_series, axis=1)
    data = data.dropna()

    latest_prices = data.iloc[-1]

    portfolio_summary = []
    for ticker, weight in zip(tickers, weights):
        weight_pct = round(weight * 100, 1)
        if weight_pct >= 40:
            position_label = "Core holding - this one stock drives most of your portfolio's behavior"
        elif weight_pct >= 20:
            position_label = "Significant position - meaningfully moves your overall risk"
        else:
            position_label = "Smaller position - limited impact on its own"
        portfolio_summary.append({
            'ticker': ticker,
            'weight': weight_pct,
            'latest_price': round(float(latest_prices[ticker]), 2),
            'position_label': position_label
        })

    max_holding = max(portfolio_summary, key=lambda h: h['weight'])
    if max_holding['weight'] >= 40:
        concentration_note = (
            f"Your portfolio is concentrated: {max_holding['ticker']} alone is "
            f"{max_holding['weight']}% of it. A big move in that one stock will "
            f"dominate your overall return, for better or worse."
        )
    else:
        concentration_note = (
            "No single stock dominates your portfolio's weight - that's usually "
            "a good sign, though it doesn't tell you whether the stocks move "
            "together, which the risk analysis below actually checks."
        )

    returns = data.pct_change().dropna()
    weights_arr = np.array(weights)

    portfolio_returns = returns.dot(weights_arr)

    cov_matrix = returns.cov() * TRADING_DAYS
    portfolio_variance = weights_arr @ cov_matrix.values @ weights_arr
    portfolio_volatility = float(np.sqrt(portfolio_variance))

    annualized_return = float(portfolio_returns.mean() * TRADING_DAYS)

    sharpe_ratio = (annualized_return - RISK_FREE_RATE) / portfolio_volatility

    cumulative = (1 + portfolio_returns).cumprod()
    running_max = cumulative.cummax()
    drawdown_series = (cumulative - running_max) / running_max
    max_drawdown = float(drawdown_series.min())

    var_95 = float(np.percentile(portfolio_returns, 5))

    benchmark_hist = yf.Ticker(BENCHMARK_TICKER).history(period='6mo')['Close']
    benchmark_returns = benchmark_hist.pct_change().dropna()
    aligned = pd.concat(
        [portfolio_returns.rename('portfolio'), benchmark_returns.rename('benchmark')],
        axis=1, join='inner'
    )
    covariance = aligned['portfolio'].cov(aligned['benchmark'])
    benchmark_variance = aligned['benchmark'].var()
    beta = float(covariance / benchmark_variance)

    metrics = {
        'volatility_pct': round(portfolio_volatility * 100, 1),
        'annualized_return_pct': round(annualized_return * 100, 1),
        'sharpe_ratio': round(sharpe_ratio, 2),
        'max_drawdown_pct': round(abs(max_drawdown) * 100, 1),
        'var_95_pct': round(abs(var_95) * 100, 2),
        'beta': round(beta, 2)
    }

    correlation_matrix = returns.corr()
    heatmap_rows = build_heatmap(correlation_matrix, tickers)
    correlation_insight = build_correlation_insight(correlation_matrix, tickers)

    frontier_data = None
    frontier_insight = None
    if len(tickers) >= 2:
        frontier_data = run_monte_carlo(returns, tickers, weights_arr, portfolio_volatility, annualized_return)
        frontier_insight = build_frontier_insight(frontier_data)

    narrative = build_narrative(metrics, tickers)

    last_updated = datetime.datetime.now().strftime('%I:%M:%S %p')

    return render_template(
        'results.html',
        portfolio=portfolio_summary,
        tickers=tickers,
        weights_raw=weights_raw,
        concentration_note=concentration_note,
        metrics=metrics,
        narrative=narrative,
        heatmap_rows=heatmap_rows,
        correlation_insight=correlation_insight,
        frontier_data=frontier_data,
        frontier_insight=frontier_insight,
        last_updated=last_updated,
        refresh_interval=REFRESH_INTERVAL_SECONDS
    )


def run_monte_carlo(returns, tickers, current_weights, current_vol, current_return, num_portfolios=2000):
    num_assets = len(tickers)
    mean_returns = returns.mean() * TRADING_DAYS
    cov_matrix = returns.cov() * TRADING_DAYS

    cloud_points = []
    best_sharpe = -np.inf
    best_weights = None
    best_return = None
    best_vol = None

    for _ in range(num_portfolios):
        w = np.random.random(num_assets)
        w /= np.sum(w)

        port_return = float(np.dot(w, mean_returns))
        port_vol = float(np.sqrt(w @ cov_matrix.values @ w))
        port_sharpe = (port_return - RISK_FREE_RATE) / port_vol

        cloud_points.append({'x': round(port_vol * 100, 2), 'y': round(port_return * 100, 2)})

        if port_sharpe > best_sharpe:
            best_sharpe = port_sharpe
            best_weights = w
            best_return = port_return
            best_vol = port_vol

    optimal_weights = [
        {'ticker': t, 'weight_pct': round(float(w) * 100, 1)}
        for t, w in zip(tickers, best_weights)
    ]

    return {
        'cloud_points': cloud_points,
        'current_point': {'x': round(current_vol * 100, 2), 'y': round(current_return * 100, 2)},
        'optimal_point': {'x': round(best_vol * 100, 2), 'y': round(best_return * 100, 2)},
        'optimal_sharpe': round(best_sharpe, 2),
        'optimal_weights': optimal_weights,
        'num_simulations': num_portfolios
    }


def build_frontier_insight(frontier_data):
    current_return = frontier_data['current_point']['y']
    current_vol = frontier_data['current_point']['x']
    optimal_return = frontier_data['optimal_point']['y']
    optimal_vol = frontier_data['optimal_point']['x']

    weights_str = ', '.join(
        f"{w['ticker']} at {w['weight_pct']}%" for w in frontier_data['optimal_weights']
    )

    if optimal_return > current_return and optimal_vol < current_vol:
        comparison = (
            f"the simulation found a reweighting - {weights_str} - that would have delivered a HIGHER "
            f"return ({optimal_return}% vs your {current_return}%) at LOWER risk ({optimal_vol}% vs your "
            f"{current_vol}%). That's a genuine free lunch: same stocks, better mix."
        )
    elif optimal_return > current_return:
        comparison = (
            f"the simulation found a reweighting - {weights_str} - that would have delivered a higher "
            f"return ({optimal_return}% vs your {current_return}%), though it comes with somewhat "
            f"different risk ({optimal_vol}% vs your {current_vol}%). Whether that trade is worth it "
            f"depends on your own risk tolerance."
        )
    else:
        comparison = (
            f"your current weighting is already close to the best risk-adjusted mix this simulation found "
            f"among these specific holdings - the optimal weighting ({weights_str}) is not meaningfully "
            f"better than what you're already holding."
        )

    return (
        f"Using only the same holdings you already picked, the app simulated {frontier_data['num_simulations']} "
        f"random weight combinations and plotted each one's risk against its return - that's the scattered "
        f"cloud below. Your actual portfolio sits at {current_vol}% volatility and {current_return}% "
        f"annualized return, marked in gold. Running mean-variance optimization across that cloud, "
        f"{comparison} This is the core idea behind Modern Portfolio Theory: for a fixed set of assets, "
        f"there's usually a strictly better way to weight them than an arbitrary split."
    )


def build_heatmap(corr_matrix, tickers):
    rows = []
    for row_ticker in tickers:
        cells = []
        for col_ticker in tickers:
            value = round(float(corr_matrix.loc[row_ticker, col_ticker]), 2)
            cells.append({
                'value': value,
                'color': correlation_to_color(value)
            })
        rows.append({'ticker': row_ticker, 'cells': cells})
    return rows


def correlation_to_color(value):
    if value >= 0:
        t = value
        r = int(19 + t * (201 - 19))
        g = int(23 + t * (162 - 23))
        b = int(32 + t * (39 - 32))
    else:
        t = abs(value)
        r = int(19 + t * (193 - 19))
        g = int(23 + t * (68 - 23))
        b = int(32 + t * (60 - 32))
    return f"rgb({r}, {g}, {b})"


def build_correlation_insight(corr_matrix, tickers):
    if len(tickers) < 2:
        return (
            "With only one holding, there's nothing to correlate against - "
            "diversification isn't really in play yet. Add a second position "
            "to see how they move relative to each other."
        )

    pairs = []
    for i in range(len(tickers)):
        for j in range(i + 1, len(tickers)):
            t1, t2 = tickers[i], tickers[j]
            value = float(corr_matrix.loc[t1, t2])
            pairs.append((t1, t2, value))

    highest = max(pairs, key=lambda p: p[2])
    lowest = min(pairs, key=lambda p: p[2])

    insight = (
        f"The most correlated pair in your portfolio is {highest[0]} and {highest[1]}, "
        f"at {round(highest[2], 2)}. When correlation is close to 1, it means these two "
        f"stocks have historically moved together almost in lockstep - so even though "
        f"they're technically separate positions, they're not doing much to protect you "
        f"from each other's bad days. "
    )

    if lowest[2] < 0.3:
        insight += (
            f"On the other end, {lowest[0]} and {lowest[1]} are only weakly related "
            f"(correlation of {round(lowest[2], 2)}), which is where real diversification "
            f"in this portfolio is actually coming from - when one lags, the other isn't "
            f"guaranteed to lag with it."
        )
    else:
        insight += (
            f"Even your least correlated pair, {lowest[0]} and {lowest[1]}, still sits at "
            f"{round(lowest[2], 2)} - fairly correlated. That suggests this portfolio's "
            f"diversification benefit is limited; most of these holdings tend to rise and "
            f"fall together rather than offsetting each other."
        )

    return insight


def build_narrative(m, tickers):
    paragraphs = []

    paragraphs.append(
        f"Based on the last 6 months of price history for {', '.join(tickers)}, your portfolio has an "
        f"annualized volatility of {m['volatility_pct']}%. That's the size of the swings your portfolio's "
        f"value has been making over a typical year - not a prediction of the future, just a measurement "
        f"of how much it has actually bounced around recently. Over the same window, it produced an "
        f"annualized return of {m['annualized_return_pct']}%, based purely on how these specific holdings moved."
    )

    if m['sharpe_ratio'] > 1:
        sharpe_read = "generally considered good - you're being compensated well for the risk you're carrying"
    elif m['sharpe_ratio'] > 0:
        sharpe_read = "positive but modest - you're earning some extra return for the risk, but not a large cushion"
    else:
        sharpe_read = "a warning sign - historically, you were taking on volatility without being paid for it"
    paragraphs.append(
        f"Your Sharpe ratio is {m['sharpe_ratio']}, which is {sharpe_read}. The Sharpe ratio answers a specific "
        f"question: for every unit of volatility you're exposed to, how much return are you getting above what "
        f"you'd have earned just parking the money in a safe, risk-free asset (we're using {int(RISK_FREE_RATE*100)}% "
        f"as that baseline here)? It's the single number analysts reach for first when comparing two portfolios "
        f"with different risk levels, because raw returns alone don't tell you whether the risk was worth it."
    )

    paragraphs.append(
        f"At its worst point in this 6-month window, your portfolio would have been down {m['max_drawdown_pct']}% "
        f"from its prior peak before recovering - that's the maximum drawdown. This is arguably more intuitive "
        f"than volatility, because it's the number you'd actually feel: not an abstract statistical wobble, but "
        f"'if I'd bought at the exact wrong moment, how bad would my account have looked?'"
    )

    paragraphs.append(
        f"On a day-to-day basis, there's roughly a 5% chance - about one trading day in twenty, historically - "
        f"that this portfolio loses more than {m['var_95_pct']}% in a single day. That's the 95% Value-at-Risk "
        f"figure. It's not a worst-case doomsday number; it's closer to 'a realistically bad day,' which is why "
        f"risk desks track it daily rather than treating it as a rare tail event."
    )

    if m['beta'] > 1.1:
        beta_read = f"more volatile than the Nifty 50 - when the index moves 1%, this portfolio has tended to move about {m['beta']}% in the same direction"
    elif m['beta'] > 0.9:
        beta_read = "moving roughly in line with the Nifty 50 - it doesn't meaningfully amplify or dampen market-wide swings"
    elif m['beta'] > 0:
        beta_read = f"less volatile than the Nifty 50 - it's tended to move about {m['beta']}% for every 1% move in the index"
    else:
        beta_read = "moving opposite to the Nifty 50 on average, which is unusual and worth double-checking with a longer time window"
    paragraphs.append(
        f"Compared to the broader market, your portfolio's beta is {m['beta']}, meaning it's been {beta_read}. "
        f"A beta of exactly 1 means a portfolio mirrors the market; well above 1 means it swings harder than the "
        f"market in both directions, which cuts both ways - bigger gains in a rally, bigger losses in a selloff."
    )

    return paragraphs


if __name__ == '__main__':
    debug_mode = os.environ.get('FLASK_ENV') != 'production'
    app.run(debug=debug_mode, host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))