# AI Data Analyst / AI 数据分析助手

Upload a CSV / Excel file → automatic data-quality checks → descriptive statistics and hypothesis tests → charts → plain-language interpretation from an LLM. The UI and the AI report are available in **English and Chinese** (language selector at the top of the sidebar).

上传 CSV / Excel → 自动数据质量检查 → 描述统计与假设检验 → 可视化 → 大模型解读。界面和 AI 报告支持**中英文切换**（侧边栏顶部选择语言）。

## Run (Mac / VS Code terminal)
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export ANTHROPIC_API_KEY=your_key      # optional: without it everything works except the AI report
streamlit run app.py
pytest -q                              # run the tests
```

## Structure
- `analysis.py`: missing values, IQR outliers, correlations, Shapiro-Wilk, t-test / ANOVA (with non-parametric counterparts)
- `i18n.py`: English / Chinese UI strings
- `llm.py`: sends the statistical summary to Claude to generate a report in the selected language (raw rows are never sent)
- `app.py`: Streamlit UI
- `test_analysis.py`: pytest unit tests (including a check that both languages define the same UI strings)

## Adding a language
Add a new block to `STRINGS` in `i18n.py`, an entry in `LANGUAGES`, and a system prompt in `llm.py`.
