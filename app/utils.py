import numpy as np
import pandas as pd
import statsmodels.api as sm


def load_table(path_or_buffer) -> pd.DataFrame:
    name = getattr(path_or_buffer, "name", str(path_or_buffer)).lower()
    if name.endswith(".csv"):
        return pd.read_csv(path_or_buffer)
    if name.endswith((".xls", ".xlsx")):
        return pd.read_excel(path_or_buffer)
    raise ValueError("Only CSV/Excel supported")


def _prepare_complete_cases(df, cols, cov_kw=None):
    mask = df[cols].notna().all(axis=1)
    clean_kw = dict(cov_kw) if cov_kw else None
    if clean_kw and "groups" in clean_kw:
        groups = pd.Series(clean_kw["groups"], index=df.index)
        mask = mask & groups.notna()
        clean_kw["groups"] = groups.loc[mask]
    return df.loc[mask], clean_kw


def _fit_with_cov(model, cov_type=None, cov_kw=None, **fit_kw):
    if cov_type:
        fit_kw["cov_type"] = cov_type
        if cov_kw:
            fit_kw["cov_kwds"] = cov_kw
    return model.fit(**fit_kw)


def _exp_ci_table(res, label):
    summ = res.summary2().tables[1].copy()
    coef = summ["Coef."]
    se = summ["Std.Err."]
    summ[label] = np.exp(coef)
    summ[f"{label} 2.5%"] = np.exp(coef - 1.96 * se)
    summ[f"{label} 97.5%"] = np.exp(coef + 1.96 * se)
    return summ[[label, f"{label} 2.5%", f"{label} 97.5%", "P>|z|"]]


def fit_logit(df, y, X_cols, cov_type=None, cov_kw=None):
    sub, clean_kw = _prepare_complete_cases(df, [y, *X_cols], cov_kw)
    X = sm.add_constant(sub[X_cols]).astype(float)
    yv = sub[y].astype(float)
    m = sm.Logit(yv, X)
    res = _fit_with_cov(m, cov_type=cov_type, cov_kw=clean_kw, disp=0)
    return res, _exp_ci_table(res, "OR")


def fit_poisson(df, y, X_cols, offset_col, cov_type=None, cov_kw=None):
    sub, clean_kw = _prepare_complete_cases(df, [y, offset_col, *X_cols], cov_kw)
    offset_vals = sub[offset_col].astype(float)
    if (offset_vals <= 0).any():
        raise ValueError("Offset (person-time) must be strictly positive (> 0).")
    X = sm.add_constant(sub[X_cols]).astype(float)
    yv = sub[y].astype(float)
    off = np.log(offset_vals)
    m = sm.GLM(yv, X, family=sm.families.Poisson(), offset=off)
    res = _fit_with_cov(m, cov_type=cov_type, cov_kw=clean_kw)
    return res, _exp_ci_table(res, "IRR")
