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

### Factor scorecard (July 1990 – 2026)

| Region | Market Sharpe | Size Sharpe | Value Sharpe | Momentum Sharpe |
|---|---|---|---|---|
| US | 0.60 | 0.05 | 0.19 | 0.33 |
| Europe | 0.39 | −0.08 | 0.48 | 0.79 |
| Japan | 0.14 | −0.04 | 0.47 | 0.08 |
| Asia ex-Japan | 0.41 | −0.33 | 0.68 | 0.72 |

- **Momentum worked everywhere except Japan.** Sharpe of about 0.8 in Europe and 0.7 in Asia, but close to zero in Japan.
- **Value paid off in every region,** strongest in Asia ex-Japan (Sharpe 0.68, with the smallest drawdown of any factor, 28%).
- **Size didn't:** small stocks slightly underperformed big stocks in all four regions.
- **Japan's market** earned less than 1% a year over cash, with a 70% max drawdown.

### ETF scorecard (2008 – October 2026, monthly, USD)

| Region | ETF | Ann. return | Ann. vol | Sharpe | Max drawdown | Alpha (ann.) | Alpha t | Mkt beta | Size | Value | Momentum | R² |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| US | SPY | 11.5% | 15.5% | 0.70 | 46% | −0.0% | −0.15 | 0.98 | −0.14 | 0.01 | −0.01 | 1.00 |
| Europe | VGK | 5.2% | 19.3% | 0.29 | 56% | −0.2% | −0.45 | 1.01 | −0.19 | 0.00 | −0.01 | 0.99 |
| Japan | EWJ | 5.1% | 15.6% | 0.31 | 45% | −0.5% | −0.74 | 0.98 | −0.24 | −0.02 | −0.02 | 0.89 |
| Asia ex-Japan | AAXJ | 6.2% | 20.5% | 0.33 | 40% | 1.1% | 0.50 | 0.91 | 0.10 | 0.03 | −0.01 | 0.77 |

*Betas from the Carhart 4-factor model; Newey-West t-stats. AAXJ data starts September 2008.*

- **The US dominated:** SPY returned about 11.5% a year with a Sharpe of 0.70, more than double Europe, Japan and Asia.
- **No significant alpha anywhere** (all |t| < 1). As expected for passive index ETFs, the factors explain their returns.
- **Market beta is close to 1** for every region.
- **Large-cap tilt:** SPY, VGK and EWJ load negatively on size (t-stats of −5 to −17), since they hold mostly big companies. Value and momentum exposures are close to zero.
- **The factors explain US and Europe almost perfectly (R² ≈ 0.99–1.00) but Asia much less (0.77).** Likely because French's Asia Pacific ex Japan factors include Australia and New Zealand, while AAXJ is concentrated in China, Taiwan, Korea and India.

![Growth of $1](results/growth_of_1.png)
![Factor exposures](results/factor_exposures.png)
![Rolling betas](results/rolling_betas.png)

## Caveats

- Data: Kenneth R. French Data Library (factors), Yahoo Finance via yfinance (ETF prices).

- French's "Asia Pacific ex Japan" factors include Australia and New Zealand; AAXJ does not, so the ETF and factors cover slightly different countries.
- ETFs are tradable proxies for each region, not the full market.
- Regional factors are in USD, so currency moves are part of the returns.
