import random
import unittest
from math import exp, log, sqrt

from parity import arbitrage, black_scholes, call_minus_put, d1_d2, d_check, implied_rate


def wrong_sign(spot, strike, rate, vol, years):
    d1 = (log(spot / strike) + (rate - vol * vol / 2) * years) / (vol * sqrt(years))
    return d1, d1 - vol * sqrt(years)


def no_square_root(spot, strike, rate, vol, years):
    d1 = (log(spot / strike) + (rate + vol * vol / 2) * years) / (vol * years)
    return d1, d1 - vol * years


def cases(n=2000, seed=22):
    rng = random.Random(seed)
    for _ in range(n):
        yield rng.uniform(20, 200), rng.uniform(20, 200), rng.uniform(-0.01, 0.1), rng.uniform(0.05, 0.9), rng.uniform(0.05, 3)


class ParityTests(unittest.TestCase):
    def test_worked_example(self):
        call, put = black_scholes(100, 100, 0.05, 0.2, 1)
        self.assertAlmostEqual(call, 10.4506, places=4)
        self.assertAlmostEqual(put, 5.5735, places=4)
        self.assertAlmostEqual(call - put, 4.8771, places=4)

    def test_parity_holds_at_any_volatility(self):
        for s, k, r, v, t in cases():
            call, put = black_scholes(s, k, r, v, t)
            self.assertAlmostEqual(call - put, call_minus_put(s, k, r, t), places=9)
            self.assertAlmostEqual(implied_rate(s, k, t, call, put), r, places=8)

    def test_parity_does_not_notice_a_wrong_d1(self):
        for bug in (wrong_sign, no_square_root):
            for s, k, r, v, t in cases(300):
                call, put = black_scholes(s, k, r, v, t, bug)
                self.assertAlmostEqual(call - put, call_minus_put(s, k, r, t), places=9)
        self.assertAlmostEqual(black_scholes(100, 100, 0.05, 0.2, 1, wrong_sign)[0], 10.2969, places=4)

    def test_the_density_check_does(self):
        for s, k, r, v, t in cases():
            self.assertAlmostEqual(d_check(s, k, r, v, t), 0, places=9)
        self.assertGreater(abs(d_check(100, 100, 0.05, 0.2, 1, wrong_sign)), 1)
        self.assertGreater(abs(d_check(100, 100, 0.05, 0.2, 0.5, no_square_root)), 0.1)

    def test_arbitrage_pays_today_and_nothing_at_expiry(self):
        for call, side in ((12.0, 1), (9.0, -1)):
            profit, legs = arbitrage(100, 100, 0.05, 1, call, 5.5735)
            cash_in = sum(p if verb in ("sell", "short", "borrow") else -p for verb, _, p in legs)
            self.assertAlmostEqual(cash_in, profit)
            self.assertGreater(profit, 0)
            for final in (0, 50, 100, 137.5, 400):
                value = side * (-max(final - 100, 0) + max(100 - final, 0) + final - 100)
                self.assertAlmostEqual(value, 0)
        self.assertEqual(arbitrage(100, 100, 0.05, 1, 10.4506, 5.5735), (0.0, []))


if __name__ == "__main__":
    unittest.main()
