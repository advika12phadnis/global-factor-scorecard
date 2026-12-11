"""
Risk and performance metrics (monthly data).
"""
import numpy as np
import pandas as pd

PERIODS = 12  # monthly data -> 12 periods per year


def ann_return(r, periods=PERIODS):
    """Geometric (compound) annual return: what you actually earned per year."""
    r = r.dropna()
    return (1 + r).prod() ** (periods / len(r)) - 1


def ann_vol(r, periods=PERIODS):
    """Annualized volatility: sigma * sqrt(n). Sample std (n-1)."""
    return r.dropna().std(ddof=1) * np.sqrt(periods)


def sharpe(excess, periods=PERIODS):
    """Annualized Sharpe: mean excess / std excess, times sqrt(n)."""
    excess = excess.dropna()
    return excess.mean() / excess.std(ddof=1) * np.sqrt(periods)


def sortino(excess, mar=0.0, periods=PERIODS):
    """Like Sharpe, but only penalizes returns below the target (MAR = 0)."""
    excess = excess.dropna()
    downside = np.minimum(excess - mar, 0)
    downside_dev = np.sqrt((downside ** 2).mean())
    if downside_dev == 0:
        return np.nan   # undefined: no downside months & divides by 0
    return (excess.mean() - mar) / downside_dev * np.sqrt(periods)


def max_drawdown(r):
    """Largest peak-to-trough fall in cumulative wealth (a positive number)."""
    wealth = (1 + r.dropna()).cumprod()
    hwm = wealth.cummax()                 # high-water mark
    return ((hwm - wealth) / hwm).max()


def summary(excess):
    """All metrics for one return series."""
    return {
        "Ann. return": ann_return(excess),
        "Ann. vol": ann_vol(excess),
        "Sharpe": sharpe(excess),
        "Sortino": sortino(excess),
        "Max drawdown": max_drawdown(excess),
    }


def factor_scorecard(regions, load_factors, start="1990-07-01"):
    """Metrics for every factor in every region.
    Factor returns are already excess returns (Mkt-RF, and long-short SMB/HML/MOM)."""
    rows = {}
    for region in regions:
        f = load_factors(region, start)
        for factor in ["Mkt-RF", "SMB", "HML", "MOM"]:
            rows[(region, factor)] = summary(f[factor])
    return pd.DataFrame(rows).T


if __name__ == "__main__":
    import os
    from data import REGIONS, load_factors

    card = factor_scorecard(REGIONS, load_factors)
    os.makedirs("results", exist_ok=True)
    card.to_csv("results/factor_scorecard.csv")
    print(card.round(3))