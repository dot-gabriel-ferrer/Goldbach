"""
Tests for PatternAnalysisAgent, MathematicalProcessAgent,
LogicalThinkingAgent, SynthesisAgent, EvaluationAgent,
PlanningAgent, ResurrectionAgent, and ResearchAgent.
"""

import pytest

from goldbach.agents.evaluation_agent import EvaluationAgent
from goldbach.agents.logical_agent import LogicalThinkingAgent
from goldbach.agents.mathematical_agent import MathematicalProcessAgent
from goldbach.agents.pattern_agent import PatternAnalysisAgent
from goldbach.agents.planning_agent import PlanningAgent
from goldbach.agents.primality_agent import PrimalityAgent
from goldbach.agents.research_agent import ResearchAgent
from goldbach.agents.resurrection_agent import ResurrectionAgent
from goldbach.agents.simulation_agent import SimulationAgent
from goldbach.agents.synthesis_agent import SynthesisAgent
from goldbach.shared_state import SharedState


@pytest.fixture
def full_state():
    """SharedState after primality + simulation have run."""
    state = SharedState()
    PrimalityAgent(state, limit=200).run()
    SimulationAgent(state, upper_bound=200).run()
    return state


# ---------------------------------------------------------------------------
# ResearchAgent
# ---------------------------------------------------------------------------

def test_research_agent_loads_kb():
    state = SharedState()
    agent = ResearchAgent(state)
    result = agent.run()
    assert "conjecture" in result
    assert "key_partial_results" in result
    assert len(result["key_partial_results"]) >= 1
    assert state.get_result("knowledge_base") is not None


# ---------------------------------------------------------------------------
# PatternAnalysisAgent
# ---------------------------------------------------------------------------

def test_pattern_agent_requires_verified(full_state):
    agent = PatternAnalysisAgent(full_state)
    result = agent.run()
    assert "mean_pairs_per_even" in result
    assert result["total_even_numbers"] == 99  # 4..200 → 99 even numbers


def test_pattern_agent_no_data():
    state = SharedState()
    agent = PatternAnalysisAgent(state)
    result = agent.run()
    assert "error" in result


def test_pattern_agent_min_pairs_at_least_1(full_state):
    agent = PatternAnalysisAgent(full_state)
    result = agent.run()
    assert result["min_pair_count"] >= 1


# ---------------------------------------------------------------------------
# MathematicalProcessAgent
# ---------------------------------------------------------------------------

def test_math_agent_runs(full_state):
    PatternAnalysisAgent(full_state).run()
    agent = MathematicalProcessAgent(full_state)
    result = agent.run()
    assert "twin_prime_constant_approx" in result
    # C₂ ≈ 0.6601 (the H-L formula uses 2·C₂ ≈ 1.32)
    assert 0.5 < result["twin_prime_constant_approx"] < 1.0


def test_math_agent_brun_constant(full_state):
    agent = MathematicalProcessAgent(full_state)
    result = agent.run()
    assert "brun_constant_approx" in result
    assert result["brun_constant_approx"] > 0


# ---------------------------------------------------------------------------
# LogicalThinkingAgent
# ---------------------------------------------------------------------------

def test_logical_agent_status_partial(full_state):
    ResearchAgent(full_state).run()
    PatternAnalysisAgent(full_state).run()
    MathematicalProcessAgent(full_state).run()
    agent = LogicalThinkingAgent(full_state)
    result = agent.run()
    assert result["status"] in ("PARTIAL", "OPEN", "DISPROVED")
    assert len(result["inference_chain"]) >= 1
    assert len(result["logical_gaps"]) >= 1


def test_logical_agent_counterexample_disproved():
    state = SharedState()
    state.store_result("goldbach_counterexample", 10)
    state.store_result("verification_limit", 10)
    agent = LogicalThinkingAgent(state)
    result = agent.run()
    assert result["status"] == "DISPROVED"


# ---------------------------------------------------------------------------
# SynthesisAgent
# ---------------------------------------------------------------------------

def test_synthesis_agent_produces_report(full_state):
    ResearchAgent(full_state).run()
    PatternAnalysisAgent(full_state).run()
    MathematicalProcessAgent(full_state).run()
    LogicalThinkingAgent(full_state).run()
    agent = SynthesisAgent(full_state)
    report = agent.run()
    assert "title" in report
    assert "logical_status" in report
    assert "overall_conclusion" in report


# ---------------------------------------------------------------------------
# EvaluationAgent
# ---------------------------------------------------------------------------

def test_evaluation_agent_scores_populated(full_state):
    ResearchAgent(full_state).run()
    PatternAnalysisAgent(full_state).run()
    MathematicalProcessAgent(full_state).run()
    LogicalThinkingAgent(full_state).run()
    SynthesisAgent(full_state).run()
    agent = EvaluationAgent(full_state)
    result = agent.run()
    scores = result["scores"]
    assert 0.0 <= scores["overall"] <= 1.0
    assert 0.0 <= scores["completeness"] <= 1.0
    assert 0.0 <= scores["coverage"] <= 1.0
    assert 0.0 <= scores["rigour"] <= 1.0
    assert 0.0 <= scores["consistency"] <= 1.0


# ---------------------------------------------------------------------------
# PlanningAgent
# ---------------------------------------------------------------------------

def test_planning_agent_sets_plan():
    state = SharedState()
    agent = PlanningAgent(state)
    result = agent.run()
    assert result["step_count"] >= 5
    plan = state.get_plan()
    assert len(plan) == result["step_count"]


def test_planning_agent_revise_plan():
    state = SharedState()
    agent = PlanningAgent(state)
    agent.run()
    original_len = len(state.get_plan())
    agent.revise_plan(["Extra step A", "Extra step B"])
    assert len(state.get_plan()) == original_len + 2


# ---------------------------------------------------------------------------
# ResurrectionAgent
# ---------------------------------------------------------------------------

def test_resurrection_agent_skips_without_evaluation():
    state = SharedState()
    agent = ResurrectionAgent(state)
    result = agent.run()
    assert result["action"] == "skipped"


def test_resurrection_agent_none_needed_on_good_score():
    state = SharedState()
    state.store_result("evaluation", {"scores": {"overall": 0.9}, "alerts": [], "missing_outputs": []})
    agent = ResurrectionAgent(state, threshold=0.65)
    result = agent.run()
    assert result["action"] == "none_needed"


def test_resurrection_agent_triggers_on_low_score():
    state = SharedState()
    state.store_result(
        "evaluation",
        {
            "scores": {"overall": 0.3, "coverage": 0.1, "rigour": 0.5, "consistency": 0.5},
            "alerts": ["Coverage too low"],
            "missing_outputs": [],
        },
    )
    agent = ResurrectionAgent(state, threshold=0.65)
    result = agent.run()
    assert len(result.get("remediation_steps", [])) >= 1
