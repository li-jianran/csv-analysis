"""UI strings for the English / Chinese toggle."""

STRINGS = {
    "en": {
        "language": "Language",
        "title": "AI Data Analyst",
        "caption": "Upload a CSV / Excel file to get data-quality checks, statistical analysis, "
                   "charts, and a plain-language interpretation from an LLM.",
        "upload": "Upload data",
        "upload_hint": "Upload a file in the sidebar to get started.",
        "read_fail": "Failed to read file",
        "rows": "Rows",
        "cols": "Columns",
        "dup": "Duplicate rows",
        "missing_cells": "Missing cells",
        "tab_quality": "Data quality",
        "tab_stats": "Descriptive stats",
        "tab_plot": "Charts",
        "tab_test": "Hypothesis tests",
        "tab_ai": "AI interpretation",
        "missing_header": "Missing values",
        "no_missing": "No missing values",
        "outliers_header": "Outliers (IQR rule)",
        "no_outliers": "No outliers detected",
        "no_numeric": "No numeric columns",
        "normality_header": "Normality test (Shapiro-Wilk)",
        "corr_header": "Strongly correlated pairs",
        "plot_dist": "Distribution of a numeric column",
        "plot_freq": "Frequency of a categorical column",
        "plot_heatmap": "Correlation heatmap",
        "group_var": "Grouping variable",
        "num_var": "Numeric variable",
        "group_means": "Group means:",
        "group_sizes": "Group sizes:",
        "test_result": "**{name}**: p = {p:.4g} ({verdict} at α = 0.05)",
        "significant": "significant",
        "not_significant": "not significant",
        "test_note": "If the two tests disagree, the data likely deviate from normality or have "
                     "unequal variances; prefer the non-parametric result.",
        "need_cols": "Needs at least one categorical column and one numeric column.",
        "too_few_groups": "Fewer than 2 valid groups (each group needs at least 2 observations).",
        "ai_caption": "Only a statistical summary is sent to the model, never the raw data rows.",
        "ai_question": "Anything specific you want to know? (optional)",
        "ai_button": "Generate report",
        "no_key": "The ANTHROPIC_API_KEY environment variable is not set.",
        "spinner": "Analyzing...",
        "api_fail": "API call failed",
    },
    "zh": {
        "language": "语言",
        "title": "AI 数据分析助手",
        "caption": "上传 CSV / Excel，自动做数据质量检查、统计分析、可视化，并用大模型解释结果。",
        "upload": "上传数据",
        "upload_hint": "请在左侧上传文件开始分析。",
        "read_fail": "读取失败",
        "rows": "行数",
        "cols": "列数",
        "dup": "重复行",
        "missing_cells": "缺失单元格",
        "tab_quality": "数据质量",
        "tab_stats": "描述统计",
        "tab_plot": "可视化",
        "tab_test": "假设检验",
        "tab_ai": "AI 解读",
        "missing_header": "缺失值",
        "no_missing": "没有缺失值",
        "outliers_header": "异常值（IQR 法）",
        "no_outliers": "没有检测到异常值",
        "no_numeric": "没有数值列",
        "normality_header": "正态性检验（Shapiro-Wilk）",
        "corr_header": "强相关变量对",
        "plot_dist": "数值列分布",
        "plot_freq": "分类列频数",
        "plot_heatmap": "相关系数热力图",
        "group_var": "分组变量",
        "num_var": "数值变量",
        "group_means": "各组均值：",
        "group_sizes": "各组样本量：",
        "test_result": "**{name}**：p = {p:.4g}（{verdict}，α = 0.05）",
        "significant": "显著",
        "not_significant": "不显著",
        "test_note": "两种检验结论不一致时，数据可能偏离正态或方差不齐，优先参考非参数检验。",
        "need_cols": "需要至少一个分类列和一个数值列。",
        "too_few_groups": "有效分组少于 2 组（每组至少 2 个观测）。",
        "ai_caption": "只会把统计摘要发给大模型，不会发送原始数据行。",
        "ai_question": "想重点了解什么？（可留空）",
        "ai_button": "生成分析报告",
        "no_key": "未设置环境变量 ANTHROPIC_API_KEY。",
        "spinner": "分析中…",
        "api_fail": "调用失败",
    },
}

LANGUAGES = {"English": "en", "中文": "zh"}


def make_t(lang: str):
    table = STRINGS[lang]

    def t(key: str, **kwargs) -> str:
        s = table[key]
        return s.format(**kwargs) if kwargs else s

    return t
