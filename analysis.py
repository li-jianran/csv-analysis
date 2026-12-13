"""Pure statistical analysis functions (no Streamlit dependency, easy to test with pytest)."""
from __future__ import annotations

import io

import numpy as np
import pandas as pd
from scipy import stats


def load_table(data: bytes, filename: str) -> pd.DataFrame:
    """Read CSV / Excel. CSV files are tried with several common encodings (e.g. gbk for Chinese data)."""
    if filename.lower().endswith((".xlsx", ".xls")):
        return pd.read_excel(io.BytesIO(data))
    for enc in ("utf-8-sig", "utf-8", "gbk"):
        try:
            return pd.read_csv(io.BytesIO(data), encoding=enc)
        except UnicodeDecodeError:
            continue
    raise ValueError("Could not detect the file encoding. Please re-save it as a UTF-8 CSV.")


def numeric_cols(df: pd.DataFrame) -> list[str]:
    return df.select_dtypes(include="number").columns.tolist()


def categorical_cols(df: pd.DataFrame, max_levels: int = 20) -> list[str]:
    cols = df.select_dtypes(exclude="number").columns
    return [c for c in cols if 2 <= df[c].nunique() <= max_levels]


def missing_report(df: pd.DataFrame) -> pd.DataFrame:
    miss = df.isna().sum()
    out = pd.DataFrame({"column": miss.index, "missing": miss.values})
    out["missing_pct"] = (out["missing"] / max(len(df), 1) * 100).round(2)
    return out[out["missing"] > 0].sort_values("missing", ascending=False).reset_index(drop=True)


def outlier_report(df: pd.DataFrame, k: float = 1.5) -> pd.DataFrame:
    """IQR rule: values outside [Q1 - k*IQR, Q3 + k*IQR] are flagged as outliers."""
    rows = []
    for c in numeric_cols(df):
        s = df[c].dropna()
        if s.empty:
            continue
        q1, q3 = s.quantile(0.25), s.quantile(0.75)
        iqr = q3 - q1
        lo, hi = q1 - k * iqr, q3 + k * iqr
        n = int(((s < lo) | (s > hi)).sum())
        if n:
            rows.append({"column": c, "n_outliers": n,
                         "pct": round(n / len(s) * 100, 2),
                         "lower": round(lo, 4), "upper": round(hi, 4)})
    return pd.DataFrame(rows, columns=["column", "n_outliers", "pct", "lower", "upper"])


def describe_numeric(df: pd.DataFrame) -> pd.DataFrame:
    cols = numeric_cols(df)
    if not cols:
        return pd.DataFrame()
    d = df[cols].describe().T
    d["skew"] = df[cols].skew()
    return d.round(4)


def top_correlations(df: pd.DataFrame, k: int = 5, min_abs: float = 0.3) -> pd.DataFrame:
    cols = numeric_cols(df)
    if len(cols) < 2:
        return pd.DataFrame(columns=["var1", "var2", "pearson", "p_value"])
    corr = df[cols].corr()
    rows = []
    for i, a in enumerate(cols):
        for b in cols[i + 1:]:
            r = corr.loc[a, b]
            if pd.notna(r) and abs(r) >= min_abs:
                pair = df[[a, b]].dropna()
                p = stats.pearsonr(pair[a], pair[b])[1] if len(pair) > 2 else np.nan
                rows.append({"var1": a, "var2": b, "pearson": round(r, 4), "p_value": p})
    out = pd.DataFrame(rows, columns=["var1", "var2", "pearson", "p_value"])
    if out.empty:
        return out
    return out.reindex(out["pearson"].abs().sort_values(ascending=False).index).head(k).reset_index(drop=True)


def normality_report(df: pd.DataFrame, max_n: int = 5000, seed: int = 0) -> pd.DataFrame:
    """Shapiro-Wilk normality test (randomly subsamples when n > max_n)."""
    rows = []
    for c in numeric_cols(df):
        s = df[c].dropna()
        if len(s) < 3 or s.nunique() < 3:
            continue
        if len(s) > max_n:
            s = s.sample(max_n, random_state=seed)
        w, p = stats.shapiro(s)
        rows.append({"column": c, "W": round(w, 4), "p_value": p, "looks_normal(p>0.05)": bool(p > 0.05)})
    return pd.DataFrame(rows, columns=["column", "W", "p_value", "looks_normal(p>0.05)"])


def compare_groups(df: pd.DataFrame, cat: str, num: str) -> dict:
    """Compare a numeric variable across groups: Welch t + Mann-Whitney for 2 groups, ANOVA + Kruskal-Wallis for 3+."""
    sub = df[[cat, num]].dropna()
    groups = {str(k): g[num].to_numpy() for k, g in sub.groupby(cat) if len(g) >= 2}
    if len(groups) < 2:
        return {"error": "too_few_groups"}  # key into the UI strings (see i18n.py)
    arrays = list(groups.values())
    res = {"group_means": {k: round(float(v.mean()), 4) for k, v in groups.items()},
           "group_sizes": {k: int(len(v)) for k, v in groups.items()}}
    if len(groups) == 2:
        res["parametric"] = ("Welch t-test", float(stats.ttest_ind(*arrays, equal_var=False)[1]))
        res["nonparametric"] = ("Mann-Whitney U", float(stats.mannwhitneyu(*arrays)[1]))
    else:
        res["parametric"] = ("one-way ANOVA", float(stats.f_oneway(*arrays)[1]))
        res["nonparametric"] = ("Kruskal-Wallis", float(stats.kruskal(*arrays)[1]))
    return res


def build_summary(df: pd.DataFrame) -> str:
    """Condense results into text for the LLM. Only summary statistics are sent, never raw rows."""
    parts = [f"Dataset: {len(df)} rows x {df.shape[1]} columns, {int(df.duplicated().sum())} duplicate rows.",
             "Column types: " + "; ".join(f"{c}({t})" for c, t in df.dtypes.astype(str).items())]
    m = missing_report(df)
    parts.append("Missing values: " + (m.to_string(index=False) if not m.empty else "none"))
    o = outlier_report(df)
    parts.append("IQR outliers: " + (o.to_string(index=False) if not o.empty else "none"))
    d = describe_numeric(df)
    if not d.empty:
        parts.append("Descriptive statistics of numeric columns:\n" + d.to_string())
    c = top_correlations(df)
    parts.append("Strongly correlated variable pairs: " + ("\n" + c.to_string(index=False) if not c.empty else "none"))
    n = normality_report(df)
    if not n.empty:
        parts.append("Shapiro-Wilk normality test:\n" + n.to_string(index=False))
    return "\n\n".join(parts)
