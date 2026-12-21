
"""Evidence-based AI finding verification agent."""

import json
import logging
import re

from langchain_core.prompts import ChatPromptTemplate

from ai_layer.agents import create_agent_llm
from ai_layer.validation import validate_finding

logger = logging.getLogger(__name__)


VERIFICATION_PROMPT = """
You are an independent senior software engineer verifying
AI-generated code review findings.

You must evaluate the finding using the actual GitHub pull request
patch evidence provided below.

Evaluate:

1. Does the finding describe a genuine technical issue?
2. Does the actual code patch support the finding?
3. Is the reported filename correct?
4. Is the reported line number relevant to the changed code?
5. Is the severity appropriate?
6. Is the suggested fix technically reasonable?

IMPORTANT DECISION RULES:

- Use "verified" only when the available code evidence supports
  the finding.
- Use "rejected" when the evidence demonstrates that the finding
  is incorrect or a false positive.
- Use "inconclusive" when the evidence is missing, incomplete,
  insufficient, or does not allow a reliable decision.
- Never classify a finding as rejected simply because its patch
  evidence is unavailable.
- Do not invent source code or evidence.
- Do not trust the original AI finding without independently
  evaluating its evidence.

Return ONLY valid JSON:

{{
    "status": "verified",
    "verified": true,
    "confidence": 0.95,
    "reason": "Explanation based on the actual patch evidence.",
    "corrected_severity": "high",
    "suggested_fix": "Recommended technical fix"
}}

Allowed status values:
- verified
- rejected
- inconclusive

The verified field must be true only when status is verified.

Finding:
{finding}

Matching PR File Evidence:
{file_evidence}

Evidence Availability:
{evidence_availability}

Pull Request Context:
{pr_context}
"""


def extract_changed_line_ranges(patch: str) -> list[tuple[int, int]]:
    """Extract new-file line ranges from GitHub unified diff hunks."""

    ranges = []

    if not patch:
        return ranges

    pattern = r"@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@"

    for match in re.finditer(pattern, patch):
        start_line = int(match.group(1))
        line_count = int(match.group(2) or 1)

        if line_count > 0:
            ranges.append(
                (start_line, start_line + line_count - 1)
            )

    return ranges


def find_file_evidence(issue: dict, pr_context: dict) -> dict:
    """Find matching PR file patch evidence for one finding."""

    filename = issue.get("filename", "")

    matching_file = next(
        (
            file
            for file in pr_context.get("files", [])
            if file.get("filename", "").replace("\\", "/")
            == filename.replace("\\", "/")
        ),
        None,
    )

    if matching_file is None:
        return {
            "available": False,
            "reason": "Finding filename was not found in the PR files.",
            "filename": filename,
            "patch": "",
            "changed_line_ranges": [],
            "reported_line_changed": False,
        }

    patch = matching_file.get("patch", "")
    changed_ranges = extract_changed_line_ranges(patch)

    line_number = issue.get("line_number")

    line_changed = (
        type(line_number) is int
        and any(
            start <= line_number <= end
            for start, end in changed_ranges
        )
    )

    if not patch:
        reason = (
            "GitHub did not provide a patch for this file. "
            "The finding cannot be verified using patch evidence alone."
        )
    elif not changed_ranges:
        reason = (
            "No changed-line ranges could be extracted from the patch."
        )
    elif line_changed:
        reason = "The reported line falls within a changed-line range."
    else:
        reason = (
            "The reported line does not fall within an added or "
            "modified line range. Context may still be relevant."
        )

    return {
        "available": bool(patch),
        "reason": reason,
        "filename": filename,
        "status": matching_file.get("status"),
        "additions": matching_file.get("additions", 0),
        "deletions": matching_file.get("deletions", 0),
        "patch": patch,
        "changed_line_ranges": changed_ranges,
        "reported_line_changed": line_changed,
    }


def verify_finding(issue: dict, pr_context: dict) -> dict:
    """Verify one AI-generated finding using actual PR patch evidence."""

    try:
        validated_issue = validate_finding(issue)

        file_evidence = find_file_evidence(
            validated_issue,
            pr_context,
        )

        if file_evidence["available"]:
            evidence_availability = (
                "A matching file patch is available. "
                "Evaluate the actual patch carefully."
            )
        else:
            evidence_availability = file_evidence["reason"]

        llm = create_agent_llm()

        prompt = ChatPromptTemplate.from_template(
            VERIFICATION_PROMPT
        )

        chain = prompt | llm

        response = chain.invoke(
            {
                "finding": json.dumps(
                    validated_issue,
                    indent=2,
                ),
                "file_evidence": json.dumps(
                    file_evidence,
                    indent=2,
                ),
                "evidence_availability": evidence_availability,
                "pr_context": json.dumps(
                    {
                        "title": pr_context.get("title", ""),
                        "description": pr_context.get("description", ""),
                        "pr_number": pr_context.get("pr_number"),
                        "base_branch": pr_context.get("base_branch"),
                        "head_branch": pr_context.get("head_branch"),
                        "head_sha": pr_context.get("head_sha"),
                    },
                    indent=2,
                ),
            }
        )

        content = response.content

        if isinstance(content, list):
            content = "".join(
                block.get("text", "")
                for block in content
                if isinstance(block, dict)
            )

        if not isinstance(content, str):
            raise ValueError("Verification response must be text.")

        # Handle optional Markdown JSON code fences.
        content = content.strip()

        if content.startswith("```"):
            content = re.sub(
                r"^```(?:json)?\s*",
                "",
                content,
                count=1,
                flags=re.IGNORECASE,
            )
            content = re.sub(r"\s*```$", "", content)

        if not content:
            logger.error("Claude returned an empty verification response.")

        elif not content.lstrip().startswith("{"):
            logger.error(
                "Claude returned a non-JSON response. Preview: %r",
                content[:500],
        )

        
        # Extract JSON even if Claude adds explanatory text.
        result = None

        if content:
            decoder = json.JSONDecoder()

            for index, character in enumerate(content):
                if character != "{":
                    continue

                try:
                    candidate, _ = decoder.raw_decode(
                        content[index:]
                    )

                    if isinstance(candidate, dict):
                        result = candidate
                        break

                except json.JSONDecodeError:
                    continue

        # Fail safely instead of crashing the complete review graph.
        if result is None:
            logger.warning(
                "Claude did not return valid JSON. "
                "Marking finding as inconclusive. Response: %r",
                content[:500] if content else "",
            )

            result = {
                "status": "inconclusive",
                "verified": False,
                "confidence": 0.0,
                "reason": (
                    "The verification model did not return a "
                    "valid JSON response. Manual verification "
                    "is required."
                ),
                "corrected_severity": validated_issue["severity"],
                "suggested_fix": "",
            }


        if not isinstance(result, dict):
            raise ValueError("Invalid verification response.")

        # Maintain compatibility with earlier model responses.
        status = result.get("status")

        if status is None:
            status = (
                "verified"
                if result.get("verified") is True
                else "rejected"
            )

        if status not in {"verified", "rejected", "inconclusive"}:
            raise ValueError("Invalid verification status.")

        verified = result.get("verified")

        if type(verified) is not bool:
            raise ValueError("Missing valid verification decision.")

        # Prevent contradictory decisions.
        if verified != (status == "verified"):
            raise ValueError(
                "Verification status and verified boolean disagree."
            )

        confidence = result.get("confidence")

        if (
            type(confidence) not in (int, float)
            or not 0 <= confidence <= 1
        ):
            raise ValueError("Invalid confidence score.")

        reason = result.get("reason")

        if not isinstance(reason, str) or not reason.strip():
            raise ValueError("Missing verification reason.")

        verified_issue = validated_issue.copy()

        verified_issue["verification"] = {
            "status": status,
            "verified": verified,
            "confidence": float(confidence),
            "reason": reason.strip(),
            "evidence_available": file_evidence["available"],
            "reported_line_changed": file_evidence[
                "reported_line_changed"
            ],
            "evidence_reason": file_evidence["reason"],
        }

        # Only verified findings can receive corrections.
        if status == "verified":
            corrected_severity = result.get(
                "corrected_severity",
                verified_issue["severity"],
            )

            if (
                isinstance(corrected_severity, str)
                and corrected_severity.lower()
                in {"critical", "high", "medium", "low"}
            ):
                verified_issue["severity"] = (
                    corrected_severity.lower()
                )

            suggested_fix = result.get("suggested_fix")

            if isinstance(suggested_fix, str) and suggested_fix.strip():
                verified_issue["suggested_fix"] = suggested_fix.strip()

        logger.info(
            "[FINDING VERIFIED] Status: %s | File: %s | Line: %s",
            status,
            verified_issue.get("filename"),
            verified_issue.get("line_number"),
        )

        return verified_issue

    except Exception:
        logger.exception("Finding verification failed")
        raise
