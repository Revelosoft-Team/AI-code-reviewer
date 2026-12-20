
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate

from config.settings import settings
from ai_layer.prompts import CODE_REVIEW_SYSTEM_PROMPT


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
      "severity": "high",
      "filename": "example.py",
      "line_number": 10,
      "title": "SQL Injection",
      "description": "Explain the security problem and its impact.",
      "suggested_fix": "Use parameterized SQL queries.",
      "owasp_category": "A05:2025 - Injection",
      "owasp_description": "Untrusted input is used in a database query."
    }}
  ]
}}

Official OWASP Top 10:2025 categories:

- A01:2025 - Broken Access Control
- A02:2025 - Security Misconfiguration
- A03:2025 - Software Supply Chain Failures
- A04:2025 - Cryptographic Failures
- A05:2025 - Injection
- A06:2025 - Insecure Design
- A07:2025 - Authentication Failures
- A08:2025 - Software or Data Integrity Failures
- A09:2025 - Security Logging and Alerting Failures
- A10:2025 - Mishandling of Exceptional Conditions

Rules:
- Severity must be critical, high, medium, or low.
- Line numbers must refer to NEW file line numbers.
- Only report issues introduced by the changes.
- Do not invent line numbers.
- Classify security findings using the most relevant OWASP Top 10:2025 category.
- Use the exact category names listed above.
- Explain the classification in owasp_description.
- For non-security findings, set owasp_category and owasp_description to null.
- Do not force OWASP categories onto ordinary code quality issues.
- Do not invent security vulnerabilities merely to assign a category.
- Use an empty issues array if no problems are found.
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
