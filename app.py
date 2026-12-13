import os

import plotly.express as px
import streamlit as st

import analysis as an
from i18n import LANGUAGES, make_t
from llm import explain

st.set_page_config(page_title="AI Data Analyst", layout="wide")

# Language selector (kept at the top of the sidebar so it is always visible)
lang_label = st.sidebar.selectbox("Language / 语言", list(LANGUAGES))
lang = LANGUAGES[lang_label]
t = make_t(lang)

st.title(t("title"))
st.caption(t("caption"))

up = st.sidebar.file_uploader(t("upload"), type=["csv", "xlsx", "xls"])
if up is None:
    st.info(t("upload_hint"))
    st.stop()


@st.cache_data
def _load(data: bytes, name: str):
    return an.load_table(data, name)


try:
    df = _load(up.getvalue(), up.name)
except Exception as e:  # noqa: BLE001
    st.error(f"{t('read_fail')}: {e}")
    st.stop()

num, cat = an.numeric_cols(df), an.categorical_cols(df)
c1, c2, c3, c4 = st.columns(4)
c1.metric(t("rows"), len(df))
c2.metric(t("cols"), df.shape[1])
c3.metric(t("dup"), int(df.duplicated().sum()))
c4.metric(t("missing_cells"), int(df.isna().sum().sum()))

t_quality, t_stats, t_plot, t_test, t_ai = st.tabs(
    [t("tab_quality"), t("tab_stats"), t("tab_plot"), t("tab_test"), t("tab_ai")])

with t_quality:
    st.dataframe(df.head(50), use_container_width=True)
    st.subheader(t("missing_header"))
    m = an.missing_report(df)
    st.dataframe(m, use_container_width=True) if not m.empty else st.success(t("no_missing"))
    st.subheader(t("outliers_header"))
    o = an.outlier_report(df)
    st.dataframe(o, use_container_width=True) if not o.empty else st.success(t("no_outliers"))

with t_stats:
    d = an.describe_numeric(df)
    st.dataframe(d, use_container_width=True) if not d.empty else st.warning(t("no_numeric"))
    st.subheader(t("normality_header"))
    st.dataframe(an.normality_report(df), use_container_width=True)
    st.subheader(t("corr_header"))
    st.dataframe(an.top_correlations(df, k=10), use_container_width=True)

with t_plot:
    if num:
        col = st.selectbox(t("plot_dist"), num)
        st.plotly_chart(px.histogram(df, x=col, marginal="box"), use_container_width=True)
    if cat:
        col = st.selectbox(t("plot_freq"), cat)
        vc = df[col].value_counts().reset_index()
        vc.columns = [col, "count"]
        st.plotly_chart(px.bar(vc, x=col, y="count"), use_container_width=True)
    if len(num) >= 2:
        st.plotly_chart(px.imshow(df[num].corr(), text_auto=".2f", zmin=-1, zmax=1,
                                  color_continuous_scale="RdBu_r", title=t("plot_heatmap")),
                        use_container_width=True)

with t_test:
    if cat and num:
        a, b = st.columns(2)
        cat_col, num_col = a.selectbox(t("group_var"), cat), b.selectbox(t("num_var"), num)
        r = an.compare_groups(df, cat_col, num_col)
        if "error" in r:
            st.warning(t(r["error"]))
        else:
            st.write(t("group_means"), r["group_means"])
            st.write(t("group_sizes"), r["group_sizes"])
            for key in ("parametric", "nonparametric"):
                name, p = r[key]
                verdict = t("significant") if p < 0.05 else t("not_significant")
                st.write(t("test_result", name=name, p=p, verdict=verdict))
            st.caption(t("test_note"))
    else:
        st.info(t("need_cols"))

with t_ai:
    st.caption(t("ai_caption"))
    q = st.text_input(t("ai_question"))
    if st.button(t("ai_button")):
        if not os.getenv("ANTHROPIC_API_KEY"):
            st.error(t("no_key"))
        else:
            with st.spinner(t("spinner")):
                try:
                    st.markdown(explain(an.build_summary(df), q, lang))
                except Exception as e:  # noqa: BLE001
                    st.error(f"{t('api_fail')}: {e}")
