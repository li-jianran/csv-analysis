"""Use Claude to explain statistical results in plain language (English or Chinese).
Requires the ANTHROPIC_API_KEY environment variable."""
import os

import anthropic

MODEL = os.getenv("ANALYST_MODEL", "claude-sonnet-5-5")

SYSTEM = {
    "en": (
        "You are a careful data analyst. Write an analysis report in English based on the "
        "statistical summary provided. Requirements: 1) rely only on numbers in the summary "
        "and never invent any; 2) distinguish correlation from causation; 3) point out data "
        "quality issues (missing values, outliers, skewness) and suggest how to handle them; "
        "4) interpret p-values correctly and mention multiple-testing risk where relevant; "
        "5) finish with 2-3 suggested next steps for the analysis."
    ),
    "zh": (
        "你是一位严谨的数据分析师。根据用户提供的统计摘要，用中文写分析报告。"
        "要求：1) 只依据摘要中的数字，不要编造；2) 区分相关性与因果；"
        "3) 指出数据质量问题（缺失、异常值、偏态）及处理建议；"
        "4) 注意 p 值的含义与多重检验风险；5) 最后给出 2-3 条下一步分析建议。"
    ),
}

USER = {
    "en": ("Here is the statistical summary:\n\n{summary}", "\n\nI especially want to know: {q}"),
    "zh": ("统计摘要如下（英文原文，请用中文回答）：\n\n{summary}", "\n\n我特别想知道：{q}"),
}


def explain(summary: str, question: str = "", lang: str = "en") -> str:
    if lang not in SYSTEM:
        raise ValueError(f"Unsupported language: {lang}")
    client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY automatically
    base, extra = USER[lang]
    user = base.format(summary=summary)
    if question.strip():
        user += extra.format(q=question.strip())
    resp = client.messages.create(
        model=MODEL,
        max_tokens=1500,
        system=SYSTEM[lang],
        messages=[{"role": "user", "content": user}],
    )
    return "".join(b.text for b in resp.content if b.type == "text")
