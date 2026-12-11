# Global Factor Scorecard

How much of the returns of US, European, Japanese and Asian equity markets can be explained by well-known risk factors (market, size, value, momentum), and how do those factors and markets compare on a risk-adjusted basis?

## What it does

1. **Factor scorecard:** risk and performance metrics for each Fama-French factor in each region (1990 onward)
2. **ETF scorecard:** for one ETF per region (SPY, VGK, EWJ, AAXJ), monthly in USD from 2008:
   - risk ratios: annual return, volatility, Sharpe, Sortino, max drawdown
   - factor regressions: CAPM, Fama-French 3-factor, Carhart 4-factor
   - rolling 36-month factor exposures

## Model

```
ETF excess return = α + β₁(Mkt−RF) + β₂·SMB + β₃·HML + β₄·MOM + ε
```

| Term | Meaning |
|---|---|
| Mkt−RF | Market return above the risk-free rate |
| SMB | Small minus big (size) |
| HML | High minus low book-to-market (value) |
| MOM | Recent winners minus recent losers (momentum) |
| α | Return the factors don't explain |
| R² | Share of return variation the factors explain |

Each region is regressed on its **own** factors from Ken French's data library. Standard errors are Newey-West (3 lags), since return volatility clusters over time and ordinary t-stats would overstate significance.

## Files

| File | What it does |
|---|---|
| `data.py` | Downloads regional Fama-French factors and ETF prices; builds monthly excess returns |
| `metrics.py` | Annual return, volatility, Sharpe, Sortino, max drawdown; factor scorecard |
| `regression.py` | CAPM / FF3 / Carhart regressions and rolling betas |
| `etf_scorecard.py` | Risk metrics + regressions for each ETF; saves tables and charts |

## How to run

```bash
pip install -r requirements.txt
python data.py            # downloads data into data/
python metrics.py         # results/factor_scorecard.csv
python etf_scorecard.py   # results/etf_scorecard.csv, etf_regressions.csv, charts
```

## Results

### Factor scorecard (1990 onward)

<!-- Fill in from results/factor_scorecard.csv -->
_Key takeaways to add._

### ETF scorecard (2008 onward)

<!-- Add after running etf_scorecard.py:
![Factor exposures](results/factor_exposures.png)
![Rolling betas](results/rolling_betas.png)
-->
_Coming soon._

## Caveats

- French's "Asia Pacific ex Japan" factors include Australia and New Zealand; AAXJ does not, so the ETF and factors cover slightly different countries.
- ETFs are tradable proxies for each region, not the full market.
- Regional factors are in USD, so currency moves are part of the returns.
