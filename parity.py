"""Put-call parity for European options on a stock with no dividends, and what it can and can't check."""
from math import erfc, exp, log, pi, sqrt


def discounted_strike(strike, rate, years):
    return strike * exp(-rate * years)


def call_minus_put(spot, strike, rate, years):
    """What a call minus the put at the same strike has to cost."""
    return spot - discounted_strike(strike, rate, years)


def arbitrage(spot, strike, rate, years, call, put, tolerance=0.005):
    """The trade that takes the gap, as (profit today, legs). Legs is empty if parity holds."""
    gap = (call - put) - call_minus_put(spot, strike, rate, years)
    if abs(gap) <= tolerance:
        return 0.0, []
    cash = discounted_strike(strike, rate, years)
    if gap > 0:
        return gap, [("sell", "call", call), ("buy", "put", put), ("buy", "stock", spot), ("borrow", "cash", cash)]
    return -gap, [("buy", "call", call), ("sell", "put", put), ("short", "stock", spot), ("lend", "cash", cash)]


def implied_rate(spot, strike, years, call, put):
    """The interest rate the two option prices agree on."""
    return -log((spot - call + put) / strike) / years


def cdf(x):
    return 0.5 * erfc(-x / sqrt(2))


def pdf(x):
    return exp(-x * x / 2) / sqrt(2 * pi)


def d1_d2(spot, strike, rate, vol, years):
    d1 = (log(spot / strike) + (rate + vol * vol / 2) * years) / (vol * sqrt(years))
    return d1, d1 - vol * sqrt(years)


def black_scholes(spot, strike, rate, vol, years, d=d1_d2):
    """Call and put. Pass your own d function to see which checks notice a mistake in it."""
    d1, d2 = d(spot, strike, rate, vol, years)
    cash = discounted_strike(strike, rate, years)
    return spot * cdf(d1) - cash * cdf(d2), cash * cdf(-d2) - spot * cdf(-d1)


def d_check(spot, strike, rate, vol, years, d=d1_d2):
    """Zero when d1 and d2 are right: spot * pdf(d1) equals the discounted strike * pdf(d2)."""
    d1, d2 = d(spot, strike, rate, vol, years)
    return spot * pdf(d1) - discounted_strike(strike, rate, years) * pdf(d2)
