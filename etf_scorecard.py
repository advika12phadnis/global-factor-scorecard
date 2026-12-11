"""
ETF scorecard: risk metrics + factor regressions for each region's ETF.
Uses data.py (pipeline), metrics.py (risk ratios) and regression.py.

Run:  python3 data.py          (once, to fill data/)
      python3 etf_scorecard.py
"""
import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")                  # save charts to files, no pop-up windows
import matplotlib.pyplot as plt

from data import REGIONS
from metrics import ann_return, ann_vol, sharpe, sortino, max_drawdown
from regression import MODELS, run_regression, rolling_betas


def load_region(region):
    """Read data/<region>.csv saved by data.py."""
    df = pd.read_csv(f"data/{region}.csv", index_col=0)
    if df.empty:
        raise ValueError(f"data/{region}.csv has no rows - rerun data.py "
                         f"(the ETF download probably failed).")
    df.index = pd.PeriodIndex(df.index, freq="M")
    return df


def main():
    os.makedirs("results", exist_ok=True)
    card, regs, growth, roll = [], [], {}, {}

    for region, cfg in REGIONS.items():
        df = load_region(region)
        etf = cfg["etf"]

        # Risk metrics: total return for return/vol/drawdown, excess for Sharpe/Sortino
        row = {"Region": region, "ETF": etf,
               "Ann. return": ann_return(df[etf]),
               "Ann. vol": ann_vol(df[etf]),
               "Sharpe": sharpe(df["ETF_excess"]),
               "Sortino": sortino(df["ETF_excess"]),
               "Max drawdown": max_drawdown(df[etf])}

        for model, factors in MODELS.items():
            res = run_regression(df, factors)
            regs.append({"Region": region, "Model": model, **res})
            if model == "Carhart4":
                row.update({"Alpha (ann.)": res["alpha (ann.)"], "Alpha t": res["alpha t"],
                            "Mkt beta": res["beta Mkt-RF"], "Size": res["beta SMB"],
                            "Value": res["beta HML"], "Momentum": res["beta MOM"],
                            "R2": res["R2"]})
        card.append(row)
        growth[f"{region} ({etf})"] = (1 + df[etf]).cumprod()
        roll[region] = rolling_betas(df, MODELS["Carhart4"])

    card = pd.DataFrame(card).set_index("Region")
    regs = pd.DataFrame(regs).set_index(["Region", "Model"])
    card.to_csv("results/etf_scorecard.csv")
    regs.to_csv("results/etf_regressions.csv")

    # Chart 1: growth of $1
    g = pd.DataFrame(growth); g.index = g.index.to_timestamp()
    g.plot(figsize=(9, 5), title="Growth of $1 (USD, total return)").set_ylabel("$")
    plt.tight_layout(); plt.savefig("results/growth_of_1.png", dpi=150); plt.close()

    # Chart 2: factor exposures by region
    ax = card[["Mkt beta", "Size", "Value", "Momentum"]].plot(
        kind="bar", figsize=(9, 5), title="Factor exposures by region (Carhart 4-factor)")
    ax.axhline(0, color="black", lw=0.8); plt.xticks(rotation=0)
    plt.tight_layout(); plt.savefig("results/factor_exposures.png", dpi=150); plt.close()

    # Chart 3: rolling 36-month market beta and value exposure
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    for region, rb in roll.items():
        axes[0].plot(rb.index.to_timestamp(), rb["Mkt-RF"], label=region)
        axes[1].plot(rb.index.to_timestamp(), rb["HML"], label=region)
    axes[0].set_title("Rolling 36-month market beta")
    axes[1].set_title("Rolling 36-month value (HML) exposure")
    axes[1].axhline(0, color="black", lw=0.8); axes[0].legend()
    plt.tight_layout(); plt.savefig("results/rolling_betas.png", dpi=150); plt.close()

    pd.set_option("display.width", 200)
    print(card.round(2).to_string())
    print("\nSaved to results/: etf_scorecard.csv, etf_regressions.csv, 3 charts")


if __name__ == "__main__":
    main()
