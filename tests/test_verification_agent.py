
import json
from unittest.mock import MagicMock, patch

import pytest

from ai_layer.verification_agent import verify_finding


@pytest.fixture
def sample_finding():
    return {
        "title": "SQL injection vulnerability",
        "description": "User input is directly included in an SQL query.",
        "filename": "app.py",
        "line_number": 25,
        "severity": "medium",
        "suggested_fix": "Use parameterized queries.",
        "owasp_category": "A03:2025 Injection",
    }


@pytest.fixture
def sample_context():
    return {
        "repository": "test-repository",
        "pull_request_number": 10,
        "description": "Test pull request",
    }


def mock_llm_response(payload):
    response = MagicMock()
    response.content = json.dumps(payload)
    return response


def configure_mock_chain(mock_prompt, payload):
    """Configure the mocked LangChain prompt and model chain."""
    mock_chain = MagicMock()
    mock_chain.invoke.return_value = mock_llm_response(payload)

    # The prompt's __or__ method creates the chain.
    mock_prompt.return_value.__or__.return_value = mock_chain

    return mock_chain


def test_verified_finding(sample_finding, sample_context):
    payload = {
        "verified": True,
        "confidence": 0.95,
        "reason": "The finding is valid.",
        "corrected_severity": "high",
        "suggested_fix": "Use parameterized queries.",
    }

    with patch(
        "ai_layer.verification_agent.create_agent_llm"
    ), patch(
        "ai_layer.verification_agent.ChatPromptTemplate.from_template"
    ) as mock_prompt:

        mock_chain = configure_mock_chain(mock_prompt, payload)

        result = verify_finding(sample_finding, sample_context)

    assert result["verification"]["verified"] is True
    assert result["verification"]["confidence"] == 0.95
    assert result["verification"]["reason"] == "The finding is valid."
    assert result["severity"] == "high"
    assert result["suggested_fix"] == "Use parameterized queries."
    mock_chain.invoke.assert_called_once()


def test_rejected_finding(sample_finding, sample_context):
    payload = {
        "verified": False,
        "confidence": 0.98,
        "reason": "The finding is not supported by the evidence.",
        "corrected_severity": "low",
        "suggested_fix": "",
    }

    with patch(
        "ai_layer.verification_agent.create_agent_llm"
    ), patch(
        "ai_layer.verification_agent.ChatPromptTemplate.from_template"
    ) as mock_prompt:

        configure_mock_chain(mock_prompt, payload)

        result = verify_finding(sample_finding, sample_context)

    assert result["verification"]["verified"] is False
    assert result["verification"]["confidence"] == 0.98
    assert result["verification"]["reason"] == (
        "The finding is not supported by the evidence."
    )

    # Rejected findings should retain their original severity and fix.
    assert result["severity"] == sample_finding["severity"]
    assert result["suggested_fix"] == sample_finding["suggested_fix"]


def test_severity_correction(sample_finding, sample_context):
    payload = {
        "verified": True,
        "confidence": 0.90,
        "reason": "The issue is valid and has high impact.",
        "corrected_severity": "critical",
        "suggested_fix": "Use parameterized queries.",
    }

    with patch(
        "ai_layer.verification_agent.create_agent_llm"
    ), patch(
        "ai_layer.verification_agent.ChatPromptTemplate.from_template"
    ) as mock_prompt:

        configure_mock_chain(mock_prompt, payload)

        result = verify_finding(sample_finding, sample_context)

    assert result["verification"]["verified"] is True
    assert result["severity"] == "critical"


def test_invalid_response_raises_error(sample_finding, sample_context):
    # Missing the required "verified" boolean field.
    payload = {
        "confidence": 0.95,
        "reason": "The finding appears valid.",
    }

    with patch(
        "ai_layer.verification_agent.create_agent_llm"
    ), patch(
        "ai_layer.verification_agent.ChatPromptTemplate.from_template"
    ) as mock_prompt:

        configure_mock_chain(mock_prompt, payload)

        with pytest.raises(ValueError):
            verify_finding(sample_finding, sample_context)
