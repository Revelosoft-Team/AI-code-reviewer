
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate

from config.settings import settings
from ai_layer.prompts import (
    CODE_REVIEW_SYSTEM_PROMPT,
)


def create_review_chain():
    """Create a structured Claude code review chain."""

    llm = ChatAnthropic(
        model=settings.anthropic_model,
        anthropic_api_key=settings.anthropic_api_key,
        temperature=0,
        max_tokens=4096,
    )

    prompt = ChatPromptTemplate.from_messages([
        ("system", CODE_REVIEW_SYSTEM_PROMPT),
        (
            "human",
            """
Review this GitHub Pull Request.

Title: {pr_title}

Description: {pr_description}

Changed files and patches:
{changed_files}

Return ONLY valid JSON using this exact structure:

{{
  "summary": "Short overall review summary",
  "issues": [
    {{
      "severity": "critical",
      "filename": "example.py",
      "line_number": 10,
      "title": "Hardcoded password",
      "description": "Explain the problem",
      "suggested_fix": "Explain how to fix it"
    }}
  ]
}}

Rules:
- Severity must be critical, high, medium, or low.
- Line numbers must refer to the NEW file line numbers.
- Only report issues introduced by the changes.
- Use an empty issues array if no problems are found.
- Do not invent line numbers.
- Return JSON only, without Markdown fences.
"""
        ),
    ])

    return prompt | llm


def review_code(pr_title, pr_description, changed_files):
    """Return Claude's structured review."""

    review_chain = create_review_chain()

    response = review_chain.invoke({
        "pr_title": pr_title,
        "pr_description": pr_description or "No description provided.",
        "changed_files": changed_files,
    })

    return response.content
