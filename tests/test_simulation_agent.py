"""
Tests for SimulationAgent and the goldbach_pairs helper.
"""

import pytest

from goldbach.agents.primality_agent import PrimalityAgent
from goldbach.agents.simulation_agent import SimulationAgent, goldbach_pairs
from goldbach.shared_state import SharedState

# ---------------------------------------------------------------------------
# goldbach_pairs helper
# ---------------------------------------------------------------------------

@pytest.fixture
def small_primes_set():
    return {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31}


def test_goldbach_pairs_4(small_primes_set):
    pairs = goldbach_pairs(4, small_primes_set)
    assert (2, 2) in pairs


def test_goldbach_pairs_6(small_primes_set):
    pairs = goldbach_pairs(6, small_primes_set)
    assert (3, 3) in pairs


def test_goldbach_pairs_28(small_primes_set):
    # 28 = 5+23 = 11+17
    pairs = goldbach_pairs(28, small_primes_set)
    assert (5, 23) in pairs
    assert (11, 17) in pairs


def test_goldbach_pairs_odd_returns_empty(small_primes_set):
    assert goldbach_pairs(7, small_primes_set) == []


def test_goldbach_pairs_too_small(small_primes_set):
    assert goldbach_pairs(2, small_primes_set) == []


# ---------------------------------------------------------------------------
# SimulationAgent integration tests
# ---------------------------------------------------------------------------

def _state_with_primes(limit: int = 100) -> SharedState:
    state = SharedState()
    PrimalityAgent(state, limit=limit).run()
    return state


def test_simulation_agent_no_counterexample():
    state = _state_with_primes(100)
    agent = SimulationAgent(state, upper_bound=100)
    result = agent.run()

    assert result["conjecture_holds"] is True
    assert result["counterexample"] is None
    assert result["even_numbers_checked"] == 49  # 4,6,...,100 → 49 numbers


def test_simulation_agent_stores_results():
    state = _state_with_primes(50)
    SimulationAgent(state, upper_bound=50).run()

    verified = state.get_result("goldbach_verified")
    assert isinstance(verified, dict)
    # Check a known value: 50 = 3+47 = 7+43 = 13+37 = 19+31
    assert 50 in verified
    assert len(verified[50]) >= 1


def test_simulation_agent_all_have_pairs():
    state = _state_with_primes(200)
    SimulationAgent(state, upper_bound=200).run()
    verified = state.get_result("goldbach_verified")
    for n, pairs in verified.items():
        assert len(pairs) >= 1, f"No pairs found for n={n}"


def test_simulation_agent_small_counterexample_detection():
    """
    SimulationAgent uses a Miller-Rabin fallback when primes_set is missing/empty.
    Even with an empty primes_set, 4 = 2+2 is found via the fallback, so the
    conjecture should still hold.  This test confirms the fallback is exercised.
    """
    state = SharedState()
    state.store_result("primes_set", set())  # intentionally empty → fallback path
    state.store_result("primes_list", [])
    agent = SimulationAgent(state, upper_bound=4)
    result = agent.run()
    # 4 = 2 + 2 is found via the Miller-Rabin fallback
    assert result["counterexample"] is None
    assert result["conjecture_holds"] is True
