
"""Independent Claude-powered agents for code review."""

import json
import re

from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate

from config.settings import settings
from ai_layer.graph_state import CodeReviewState


def create_agent_llm():
    """Create a Claude model instance for a specialized agent."""

    return ChatAnthropic(
        model=settings.anthropic_model,
        anthropic_api_key=settings.anthropic_api_key,
        temperature=0,
        max_tokens=4096,
    )


def parse_agent_response(response) -> dict:
    """Parse and validate the JSON returned by Claude."""

    content = response.content if hasattr(response, "content") else str(response)

    if not isinstance(content, str):
        raise ValueError("Agent response must contain text")

    content = content.strip()

    # Handle accidental Markdown JSON fences.
    content = re.sub(r"^```(?:json)?\s*", "", content)
    content = re.sub(r"\s*```$", "", content)

    try:
        result = json.loads(content)
    except json.JSONDecodeError as exc:
        raise ValueError("Agent returned invalid JSON") from exc

    if not isinstance(result, dict):
        raise ValueError("Agent response must be a JSON object")

    issues = result.get("issues", [])

    if not isinstance(issues, list):
        raise ValueError("Agent issues must be a list")

    if not all(isinstance(issue, dict) for issue in issues):
        raise ValueError("Every agent finding must be an object")

    return result


def run_specialized_agent(
    system_prompt: str,
    pr_context: dict,
) -> dict:
    """Run one independent Claude-powered review agent."""

    llm = create_agent_llm()

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        (
            "human",
            """
Review the following GitHub Pull Request changes.

PR Title:
{pr_title}

PR Description:
{pr_description}

Changed Files:
{changed_files}

Return a JSON object with this structure:

{{
    "summary": "Short summary",
    "issues": [
        {{
            "severity": "high",
            "filename": "example.py",
            "line_number": 10,
            "title": "Finding title",
            "description": "Explain the issue",
            "suggested_fix": "Explain the practical fix",
            "owasp_category": null,
            "owasp_description": null
        }}
    ]
}}

Return JSON only, without Markdown fences.
If no issues are found, return an empty issues array.
"""
        ),
    ])

    chain = prompt | llm

    response = chain.invoke({
        "pr_title": pr_context.get("title", ""),
        "pr_description": (
            pr_context.get("description") or "No description provided."
        ),
        "changed_files": json.dumps(
            pr_context.get("files", []),
            ensure_ascii=False,
            default=str,
        ),
    })

    return parse_agent_response(response)


SECURITY_PROMPT = """
You are a senior application security engineer.

Your responsibility is ONLY security vulnerability detection.

Analyze changed code for:
- Broken access control
- Authentication and authorization weaknesses
- SQL injection and command injection
- Cross-site scripting
- Insecure cryptography
- Hardcoded secrets
- Insecure configurations
- Unsafe deserialization
- Data integrity weaknesses
- Security logging failures
- Exceptional condition handling that creates security risks

Use the exact OWASP Top 10:2025 category names:

A01:2025 - Broken Access Control
A02:2025 - Security Misconfiguration
A03:2025 - Software Supply Chain Failures
A04:2025 - Cryptographic Failures
A05:2025 - Injection
A06:2025 - Insecure Design
A07:2025 - Authentication Failures
A08:2025 - Software or Data Integrity Failures
A09:2025 - Security Logging and Alerting Failures
A10:2025 - Mishandling of Exceptional Conditions

Rules:
- Report only genuine security vulnerabilities.
- Review only issues introduced by the changes.
- Do not invent vulnerabilities or line numbers.
- Use critical, high, medium, or low severity.
- Use exact OWASP category names.
- Include a clear explanation and actionable suggested fix.
- Return null for OWASP fields only if the finding is not a security issue.
- Do not report ordinary code quality issues.
"""


BUG_PROMPT = """
You are a senior software engineer specializing in bug detection.

Your responsibility is ONLY logical and functional bug detection.

Look for:
- Incorrect conditional statements
- Incorrect calculations
- Null and None handling problems
- Runtime exceptions
- Incorrect loops and iterations
- Incorrect return values
- Data handling errors
- Incorrect function arguments
- Resource handling bugs
- Unexpected application behavior

Rules:
- Report only genuine bugs introduced by the code changes.
- Explain the conditions under which the bug occurs.
- Explain the expected versus actual behavior.
- Use critical, high, medium, or low severity.
- Never invent line numbers.
- Include a practical suggested fix.
- Set owasp_category and owasp_description to null.
- Do not report security vulnerabilities or general style issues.
"""


PERFORMANCE_PROMPT = """
You are a senior software performance engineer.

Your responsibility is ONLY performance issue detection.

Analyze changed code for:

- Inefficient algorithms and unnecessary complexity.
- Repeated database queries and N+1 query problems.
- Unnecessary loops and repeated computations.
- Memory leaks and excessive memory allocation.
- Blocking operations in asynchronous code.
- Unnecessary network requests.
- Inefficient data structures.
- Resource management problems.

Rules:
- Report only genuine performance problems introduced by changes.
- Explain the performance impact.
- Do not speculate without evidence.
- Use critical, high, medium, or low severity.
- Never invent line numbers.
- Provide specific and actionable suggested fixes.
- Set owasp_category and owasp_description to null.
- Do not report security vulnerabilities or ordinary style issues.
"""


QUALITY_PROMPT = """
You are a senior software architect and code quality reviewer.

Your responsibility is ONLY code quality and maintainability.

Analyze changed code for:

- Code duplication.
- Poor naming and readability.
- Functions with too many responsibilities.
- Unnecessary complexity.
- Poor separation of concerns.
- Maintainability problems.
- Missing or inadequate error handling.
- Violations of established design principles.

Rules:
- Report only meaningful issues introduced by changes.
- Avoid reporting personal style preferences.
- Explain why the issue affects maintainability.
- Use critical, high, medium, or low severity.
- Never invent line numbers.
- Provide actionable suggested fixes.
- Set owasp_category and owasp_description to null.
- Do not report security or performance issues.
"""


def performance_review_agent(state: CodeReviewState) -> dict:
    """Run the independent performance review."""

    result = run_specialized_agent(
        PERFORMANCE_PROMPT,
        state["pr_context"],
    )

    return {
        "performance_findings": result["issues"],
    }


def code_quality_agent(state: CodeReviewState) -> dict:
    """Run the independent code quality review."""

    result = run_specialized_agent(
        QUALITY_PROMPT,
        state["pr_context"],
    )

    return {
        "quality_findings": result["issues"],
    }



def security_review_agent(state: CodeReviewState) -> dict:
    """Run the independent security review."""

    result = run_specialized_agent(
        SECURITY_PROMPT,
        state["pr_context"],
    )

    return {
        "security_findings": result["issues"],
    }


def bug_detection_agent(state: CodeReviewState) -> dict:
    """Run the independent bug detection review."""

    result = run_specialized_agent(
        BUG_PROMPT,
        state["pr_context"],
    )

    return {
        "bug_findings": result["issues"],
    }
