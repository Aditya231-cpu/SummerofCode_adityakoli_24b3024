import pytest
from american_put import crr_put_price

def test_american_put_not_less_than_european():
    """Sanity Check 1: American Put Price >= European Put Price"""
    args = dict(S0=100, K=105, T=1.0, r=0.05, sigma=0.25, steps=500)
    euro = crr_put_price(**args, american=False)
    amer = crr_put_price(**args, american=True)
    assert amer >= euro

def test_put_value_falls_as_spot_rises():
    """Sanity Check 2: Monotonicity in Spot Price (Put value falls as spot rises)"""
    low_spot = crr_put_price(80, 100, 1.0, 0.05, 0.25, 500, american=True)
    mid_spot = crr_put_price(100, 100, 1.0, 0.05, 0.25, 500, american=True)
    high_spot = crr_put_price(120, 100, 1.0, 0.05, 0.25, 500, american=True)
    assert low_spot > mid_spot > high_spot

def test_more_volatility_is_not_cheaper():
    """Sanity Check 3: Monotonicity in Volatility (Put value rises with volatility)"""
    low_vol = crr_put_price(100, 100, 1.0, 0.05, 0.15, 500, american=True)
    mid_vol = crr_put_price(100, 100, 1.0, 0.05, 0.25, 500, american=True)
    high_vol = crr_put_price(100, 100, 1.0, 0.05, 0.35, 500, american=True)
    assert high_vol > mid_vol > low_vol