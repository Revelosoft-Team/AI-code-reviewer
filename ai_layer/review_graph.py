
"""LangGraph orchestration for the multi-agent code reviewer."""

import logging
import time

from langgraph.graph import StateGraph, START, END

from ai_layer.graph_state import CodeReviewState
from ai_layer.agents import (
    security_review_agent,
    bug_detection_agent,
    performance_review_agent,
    code_quality_agent,
)
from ai_layer.validation import validate_findings


logger = logging.getLogger(__name__)


def monitor_agent(agent_name, agent_function):
    """Monitor agent execution, duration, completion, and errors."""

    def monitored_node(state):
        start_time = time.perf_counter()

        logger.info("[AGENT STARTED] %s", agent_name)

        try:
            result = agent_function(state)

            duration = time.perf_counter() - start_time

            logger.info(
                "[AGENT COMPLETED] %s | Duration: %.2f seconds",
                agent_name,
                duration,
            )

            return result

        except Exception:
            duration = time.perf_counter() - start_time

            logger.exception(
                "[AGENT FAILED] %s | Duration: %.2f seconds",
                agent_name,
                duration,
            )
            raise

    return monitored_node


def aggregate_findings(state: CodeReviewState) -> dict:
    """Combine and validate findings from all four agents."""

    all_findings = (
        state.get("security_findings", [])
        + state.get("bug_findings", [])
        + state.get("performance_findings", [])
        + state.get("quality_findings", [])
    )

    validated_findings = validate_findings(all_findings)

    summary = (
        "Multi-agent code review completed. "
        f"Security: {len(state.get('security_findings', []))}, "
        f"Bugs: {len(state.get('bug_findings', []))}, "
        f"Performance: {len(state.get('performance_findings', []))}, "
        f"Code Quality: {len(state.get('quality_findings', []))}. "
        f"Total unique findings: {len(validated_findings)}."
    )

    logger.info(
        "[AGGREGATION COMPLETED] Total unique findings: %d",
        len(validated_findings),
    )

    return {
        "issues": validated_findings,
        "summary": summary,
    }


def create_review_graph():
    """Build and compile the parallel LangGraph workflow."""

    graph = StateGraph(CodeReviewState)

    # Register the four independent specialized agents.
    graph.add_node(
        "security_review",
        monitor_agent("Security Agent", security_review_agent),
    )

    graph.add_node(
        "bug_detection",
        monitor_agent("Bug Detection Agent", bug_detection_agent),
    )

    graph.add_node(
        "performance_review",
        monitor_agent("Performance Agent", performance_review_agent),
    )

    graph.add_node(
        "code_quality",
        monitor_agent("Code Quality Agent", code_quality_agent),
    )

    # Register the aggregation node.
    graph.add_node(
        "aggregate_findings",
        aggregate_findings,
    )

    # Fan-out: launch all four agents from START.
    graph.add_edge(START, "security_review")
    graph.add_edge(START, "bug_detection")
    graph.add_edge(START, "performance_review")
    graph.add_edge(START, "code_quality")

    # Fan-in: wait for all four agents before aggregation.
    graph.add_edge(
        [
            "security_review",
            "bug_detection",
            "performance_review",
            "code_quality",
        ],
        "aggregate_findings",
    )

    # Finish after aggregation.
    graph.add_edge("aggregate_findings", END)

    return graph.compile()


# Compile and initialize the graph once.



def run_multi_agent_review(pr_context: dict) -> dict:
    """Execute the multi-agent code review workflow."""

    start_time = time.perf_counter()

    logger.info("[REVIEW STARTED] Multi-agent code review")

    initial_state = {
        "pr_context": pr_context,
        "security_findings": [],
        "bug_findings": [],
        "performance_findings": [],
        "quality_findings": [],
        "summary": "",
        "issues": [],
    }

    try:
        active_graph = create_review_graph()
        result = active_graph.invoke(initial_state)

        total_duration = time.perf_counter() - start_time

        logger.info(
            "[REVIEW COMPLETED] Total duration: %.2f seconds | Findings: %d",
            total_duration,
            len(result["issues"]),
        )

        return {
            "status": "completed",
            "summary": result["summary"],
            "issues": result["issues"],
        }

    except Exception:
        total_duration = time.perf_counter() - start_time

        logger.exception(
            "[REVIEW FAILED] Total duration: %.2f seconds",
            total_duration,
        )

        raise
