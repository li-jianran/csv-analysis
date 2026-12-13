# AI Data Analyst

Upload a CSV or Excel file and get automatic data-quality checks, descriptive statistics, hypothesis tests, charts, and a plain-language report written by an LLM. The app runs in **English and Chinese** (language selector in the sidebar).

**Live demo:** https://csv-analysis-web.streamlit.app/
## Screenshots

| Data quality | Hypothesis tests |
|---|---|
| ![Data quality](docs/images/quality.png) | ![Hypothesis tests](docs/images/tests.png) |

**Charts**

![Charts](docs/images/charts.png)

**AI interpretation**

| Report (part 1) | Report (part 2) |
|---|---|
| ![AI report part 1](docs/images/aireport-1.png) | ![AI report part 2](docs/images/aireport-2.png) |

## Features

- **Data quality:** missing values, duplicate rows, and outliers flagged with the IQR rule.
- **Descriptive statistics:** mean, spread, skewness, Shapiro-Wilk normality tests, and the most strongly correlated variable pairs (with p-values).
- **Charts:** histogram with box plot, category frequencies, correlation heatmap.
- **Hypothesis tests:** compare a numeric variable across groups. Two groups use Welch's t-test and Mann-Whitney U; three or more use one-way ANOVA and Kruskal-Wallis. The parametric and non-parametric results are shown side by side.
- **AI interpretation:** an LLM turns the statistics into a written report with caveats and suggested next steps, in the selected language.
- **Bilingual UI:** English / Chinese, with all UI strings kept in one file.

## Design decisions

- **Statistics are computed in plain Python, not by the LLM.** The model only explains numbers that SciPy and pandas already produced, and the prompt tells it not to invent figures or imply causation from correlation.
- **Raw data never leaves your machine.** Only a text summary of the statistics (column types, missing counts, descriptive stats, test results) is sent to the model.
- **Both parametric and non-parametric tests are reported.** If they disagree, the data probably violate normality or equal-variance assumptions, and the non-parametric result is the safer one.
- **Analysis code is separate from the UI.** `analysis.py` has no Streamlit dependency, so every function is unit-tested with pytest.
- **UI strings live in `i18n.py`.** A test checks that the English and Chinese dictionaries define exactly the same keys.

## Quick start

```bash
git clone https://github.com/li-jianran/csv-analysis.git
cd csv-analysis
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export ANTHROPIC_API_KEY=your_key   # optional: everything except the AI report works without it
streamlit run app.py
```

To try it, upload any CSV, for example the Titanic `train.csv` from Kaggle.

Run the tests with `pytest -q`.

## Project structure

```
app.py            Streamlit UI
analysis.py       Missing values, IQR outliers, correlations, normality, group comparison
i18n.py           English / Chinese UI strings
llm.py            Prompts and the Claude API call
test_analysis.py  pytest unit tests
docs/images/      Screenshots used in this README
```

## Limitations and next steps

- Outliers are flagged but not removed; there is no option yet to drop, cap, or keep them.
- The correlation table runs many tests without multiple-testing correction (Bonferroni / Benjamini-Hochberg would be the natural fix).
- Shapiro-Wilk rejects normality for almost any large sample, so for big datasets read it together with the histogram.
- Planned: a linear regression tab (coefficients, R², residual plots).

---

## 中文简介

上传 CSV / Excel，自动完成数据质量检查、描述统计、假设检验和可视化，并由大模型生成自然语言分析报告。界面和报告支持中英文切换。

- 统计计算全部由 pandas / SciPy 完成，大模型只负责解释已经算出的数字。
- 只发送统计摘要给模型，不发送原始数据行。
- 同时给出参数检验与非参数检验，结论不一致时优先参考非参数结果。

运行方式见上方 Quick start。