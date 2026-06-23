import math
import numpy as np

def crr_put_price(
    S0: float,
    K: float,
    T: float,
    r: float,
    sigma: float,
    steps: int,
    american: bool = True,
) -> float:
    """Price a put option with the Cox-Ross-Rubinstein binomial tree.

    Units:
      S0, K  : same currency units
      T      : years, e.g. 90 trading days -> 90 / 252
      r      : continuously compounded annual rate, e.g. 0.06
      sigma  : annual volatility as a decimal, e.g. 0.25
      steps  : positive integer tree depth
    """
    if S0 <= 0 or K <= 0:
        raise ValueError("S0 and K must be positive")
    if T <= 0:
        return max(K - S0, 0.0)
    if sigma <= 0:
        raise ValueError("sigma must be positive for the CRR model")
    if int(steps) != steps or steps < 1:
        raise ValueError("steps must be a positive integer")

    steps = int(steps)
    dt = T / steps
    u = math.exp(sigma * math.sqrt(dt))
    d = 1.0 / u
    growth = math.exp(r * dt)
    p = (growth - d) / (u - d)
    disc = math.exp(-r * dt)

    if not (0.0 < p < 1.0):
        raise ValueError("Invalid risk-neutral probability; increase steps or check inputs")

    # Terminal layer: j up moves and steps-j down moves.
    j = np.arange(steps + 1)
    stock = S0 * (u ** j) * (d ** (steps - j))
    value = np.maximum(K - stock, 0.0)

    # Roll option values back
    for i in range(steps - 1, -1, -1):
        value = disc * (p * value[1:i + 2] + (1.0 - p) * value[0:i + 1])

        if american:
            j = np.arange(i + 1)
            stock = S0 * (u ** j) * (d ** (i - j))
            exercise = np.maximum(K - stock, 0.0)
            value = np.maximum(value, exercise)

    return float(value[0])

def extract_boundary(S0: float, K: float, T: float, r: float, sigma: float, steps: int):
    """Extracts the early exercise boundary of an American Put option over time."""
    dt = T / steps
    u = math.exp(sigma * math.sqrt(dt))
    d = 1.0 / u
    growth = math.exp(r * dt)
    p = (growth - d) / (u - d)
    disc = math.exp(-r * dt)

    j = np.arange(steps + 1)
    stock = S0 * (u ** j) * (d ** (steps - j))
    value = np.maximum(K - stock, 0.0)
    boundary = []

    for i in range(steps - 1, -1, -1):
        continuation = disc * (p * value[1:i + 2] + (1.0 - p) * value[0:i + 1])
        j = np.arange(i + 1)
        stock = S0 * (u ** j) * (d ** (i - j))
        exercise = np.maximum(K - stock, 0.0)
        
        # Exercise is strictly optimal if immediate value exceeds continuation
        exercise_now = (exercise > continuation + 1e-10)
        
        if np.any(exercise_now):
            boundary_stock = float(np.max(stock[exercise_now]))
            boundary.append((i * dt, boundary_stock))
        else:
            boundary.append((i * dt, None))
            
        value = np.maximum(continuation, exercise)

    boundary.reverse()
    return boundary