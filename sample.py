"""Made-up prices, so anyone can try the code without the real price files."""

import numpy as np
import pandas as pd


def sample_market(days=1500, seed=2):
    """A random price walk. The seed gives the same prices on every run."""
    random = np.random.default_rng(seed)
    close = 300 * np.exp(np.cumsum(random.normal(0, 0.01, days)))
    open_ = close * (1 + random.normal(0, 0.003, days))
    market = pd.DataFrame({
        "open": open_,
        "high": np.maximum(open_, close) * (1 + random.uniform(0, 0.008, days)),
        "low": np.minimum(open_, close) * (1 - random.uniform(0, 0.008, days)),
        "close": close,
        "volume": random.integers(50_000_000, 150_000_000, days),
        "vix": random.uniform(12, 30, days),
    })
    market.index = pd.bdate_range("2000-01-03", periods=days)
    market["news_count"] = np.arange(days) // 10     # big news every 10 days
    return market
