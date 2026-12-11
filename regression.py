"""
Factor regressions for each region's ETF.

Model: ETF excess return = alpha + b1*(Mkt-RF) + b2*SMB + b3*HML + b4*MOM + error

  alpha  = return the factors DON'T explain
  beta   = how exposed the ETF is to each factor
  R^2    = share of the ETF's ups and downs the factors explain

Three models, simple -> richer:
  CAPM     : market only                (class)
  FF3      : market + size + value      (Fama-French 1993)
  Carhart4 : FF3 + momentum             (Carhart 1997)
"""
import pandas as pd
import statsmodels.api as sm

MODELS = {
    "CAPM": ["Mkt-RF"],
    "FF3": ["Mkt-RF", "SMB", "HML"],
    "Carhart4": ["Mkt-RF", "SMB", "HML", "MOM"],
}


def run_regression(df, factors, y_col="ETF_excess"):
    """
    OLS regression of the ETF's excess return on the factors.
    Newey-West (HAC) standard errors: monthly returns have changing volatility and
    can be correlated over time, which makes normal t-stats look too good.
    """
    data = df[[y_col] + factors].dropna()
    X = sm.add_constant(data[factors])        # 'const' column = alpha
    fit = sm.OLS(data[y_col], X).fit(cov_type="HAC", cov_kwds={"maxlags": 3})

    out = {"alpha (ann.)": fit.params["const"] * 12,   # monthly -> annual
           "alpha t": fit.tvalues["const"]}
    for f in factors:
        out[f"beta {f}"] = fit.params[f]
        out[f"t {f}"] = fit.tvalues[f]
    out["R2"] = fit.rsquared
    out["months"] = int(fit.nobs)
    return out


def rolling_betas(df, factors, window=36, y_col="ETF_excess"):
    """Re-run the regression on a moving 36-month window: how exposures change over time."""
    data = df[[y_col] + factors].dropna()
    rows = {}
    for end in range(window, len(data) + 1):
        chunk = data.iloc[end - window:end]
        rows[chunk.index[-1]] = sm.OLS(chunk[y_col], sm.add_constant(chunk[factors])).fit().params
    return pd.DataFrame(rows).T
