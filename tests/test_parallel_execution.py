
import threading

from ai_layer import review_graph


def test_four_agents_execute_concurrently(monkeypatch):
    """Verify all four graph agents can run at the same time."""

    barrier = threading.Barrier(4)
    lock = threading.Lock()

    active_agents = 0
    maximum_concurrent_agents = 0

    def make_fake_agent(output_key, agent_name):
        def fake_agent(state):
            nonlocal active_agents, maximum_concurrent_agents

            with lock:
                active_agents += 1
                maximum_concurrent_agents = max(
                    maximum_concurrent_agents,
                    active_agents,
                )

            try:
                # Each agent must reach this point before any can continue.
                barrier.wait(timeout=5)

                return {
                    output_key: [
                        {
                            "severity": "low",
                            "filename": f"{agent_name}.py",
                            "line_number": 1,
                            "title": f"{agent_name} test finding",
                            "description": "Test finding",
                            "suggested_fix": "Test fix",
                            "owasp_category": None,
                            "owasp_description": None,
                        }
                    ]
                }

            finally:
                with lock:
                    active_agents -= 1

        return fake_agent

    monkeypatch.setattr(
        review_graph,
        "security_review_agent",
        make_fake_agent("security_findings", "security"),
    )

    monkeypatch.setattr(
        review_graph,
        "bug_detection_agent",
        make_fake_agent("bug_findings", "bug"),
    )

    monkeypatch.setattr(
        review_graph,
        "performance_review_agent",
        make_fake_agent("performance_findings", "performance"),
    )

    monkeypatch.setattr(
        review_graph,
        "code_quality_agent",
        make_fake_agent("quality_findings", "quality"),
    )

    result = review_graph.run_multi_agent_review(
        {
            "title": "Parallel execution test",
            "description": "Testing four agents",
            "files": [],
        }
    )

    assert result["status"] == "completed"
    assert len(result["issues"]) == 4
    assert maximum_concurrent_agents == 4
