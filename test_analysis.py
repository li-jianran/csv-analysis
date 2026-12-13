import numpy as np
import pandas as pd

import analysis as an


def sample_df():
    rng = np.random.default_rng(0)
    x = rng.normal(0, 1, 200)
    return pd.DataFrame({
        "x": x,
        "y": 2 * x + rng.normal(0, 0.1, 200),
        "g": ["a", "b"] * 100,
        "h": ["a", "b", "c", "d"] * 50,
    })


def test_missing_report():
    df = sample_df()
    df.loc[:9, "x"] = np.nan
    r = an.missing_report(df)
    assert r.loc[0, "column"] == "x" and r.loc[0, "missing"] == 10


def test_outlier_detected():
    df = pd.DataFrame({"v": [1, 2, 3, 2, 1, 2, 3, 100]})
    r = an.outlier_report(df)
    assert r.loc[0, "n_outliers"] == 1


def test_top_correlations_finds_pair():
    r = an.top_correlations(sample_df())
    assert {r.loc[0, "var1"], r.loc[0, "var2"]} == {"x", "y"} and r.loc[0, "pearson"] > 0.99


def test_compare_groups_two_and_many():
    df = sample_df()
    assert an.compare_groups(df, "g", "x")["parametric"][0] == "Welch t-test"
    assert an.compare_groups(df, "h", "x")["parametric"][0] == "one-way ANOVA"


def test_compare_groups_too_few():
    assert "error" in an.compare_groups(pd.DataFrame({"g": ["a"], "v": [1.0]}), "g", "v")


def test_load_csv_gbk():
    raw = "姓名,分数\n张三,90\n李四,80\n".encode("gbk")
    assert an.load_table(raw, "a.csv").shape == (2, 2)


def test_build_summary_runs():
    assert "Dataset" in an.build_summary(sample_df())


def test_i18n_keys_match():
    from i18n import STRINGS
    assert STRINGS["en"].keys() == STRINGS["zh"].keys()


def test_i18n_format_placeholders():
    from i18n import make_t
    for lang in ("en", "zh"):
        out = make_t(lang)("test_result", name="ANOVA", p=0.01234, verdict="x")
        assert "ANOVA" in out and "0.01234" in out


def test_compare_groups_error_key_exists_in_ui():
    from i18n import STRINGS
    err = an.compare_groups(pd.DataFrame({"g": ["a"], "v": [1.0]}), "g", "v")["error"]
    assert err in STRINGS["en"] and err in STRINGS["zh"]
