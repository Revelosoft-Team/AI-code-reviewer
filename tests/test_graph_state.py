
from ai_layer.graph_state import CodeReviewState


def test_graph_state_structure():
    state: CodeReviewState = {
        "pr_context": {
            "title": "Test PR",
            "description": "Testing LangGraph",
            "files": [],
        },
        "security_findings": [],
        "bug_findings": [],
        "performance_findings": [],
        "quality_findings": [],
        "summary": "",
        "issues": [],
    }

    assert state["pr_context"]["title"] == "Test PR"
    assert state["security_findings"] == []
    assert state["bug_findings"] == []
    assert state["performance_findings"] == []
    assert state["quality_findings"] == []
    assert state["issues"] == []
