# Put-call parity in Python, and the pricing bugs it won't catch

A European call minus the put at the same strike has to cost the stock minus the discounted strike. I use it as the first check on any option pricer I write, and I'd still do that, but it took me a while to notice how much it lets through. If you get d1 wrong in Black-Scholes, parity still holds perfectly.

```python
from parity import call_minus_put, arbitrage, implied_rate, black_scholes, d_check

call, put = black_scholes(100, 100, 0.05, 0.2, 1)    # 10.4506, 5.5735
call - put                                           # 4.8771
call_minus_put(100, 100, 0.05, 1)                    # 4.8771
implied_rate(100, 100, 1, call, put)                 # 0.05

arbitrage(100, 100, 0.05, 1, call=12, put=5.57)      # keep 1.55 today: sell the call, buy the put and the stock, borrow 95.12
```

## Why a wrong d1 gets through

The call uses N(d1) and the put uses N(-d1), and those two add up to 1 whatever d1 is, so when you subtract one price from the other d1 disappears (I should probably have seen that sooner than I did). I tried it with the sign of the volatility term flipped (it's probably the most common slip) and the call came out at 10.2969 when it should be 10.4506, yet the difference was still 4.8771 to four decimals.

However, there's another check I'd add, which is that the stock times the normal density at d1 should equal the discounted strike times the density at d2. `d_check` gives you the difference, so you'd want zero, and with the flipped sign it gives 1.55. You could also compare with a simulation, though you'd need a lot of paths to see an error of 0.15.

I'd also avoid testing only with one year to expiry, which I think a lot of us do because that's what the textbooks use. If you forget the square root on the time, nothing looks wrong at one year because the square root of 1 is 1, and at six months the same bug prices the call at 5.29 when it should be 6.89.

## Tests

You can run them with `python3 -m unittest test_parity`, and you'll only need the standard library. I've checked parity and the density test on 2,000 random options, and then planted two bugs to make sure they get past the first test and are caught by the second. There's also a test that adds up the cash from each leg of the arbitrage today and makes sure you're left with nothing to pay at expiry, wherever the stock finishes.

I've only written it for European options with no dividends. If yours are American the put can be exercised early, so you'd only get a range for the difference (and you shouldn't expect an exact match).

I've written out the proof with a worked example at https://academicquant.co.uk/blog-put-call-parity-explained?utm_source=github&utm_medium=post&utm_campaign=github-put-call-parity

MIT licence.
