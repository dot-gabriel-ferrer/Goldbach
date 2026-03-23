"""
Tests for the PrimalityAgent — sieve and Miller-Rabin.
"""

import pytest

from goldbach.agents.primality_agent import (
    PrimalityAgent,
    _is_prime_miller_rabin,
    sieve_of_eratosthenes,
)
from goldbach.shared_state import SharedState

# ---------------------------------------------------------------------------
# Standalone function tests
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "n,expected",
    [
        (0, False),
        (1, False),
        (2, True),
        (3, True),
        (4, False),
        (5, True),
        (17, True),
        (25, False),
        (97, True),
        (100, False),
        (7919, True),  # 1000th prime
        (7920, False),
    ],
)
def test_is_prime_miller_rabin(n, expected):
    assert _is_prime_miller_rabin(n) == expected


def test_sieve_small():
    primes = sieve_of_eratosthenes(30)
    assert primes == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]


def test_sieve_empty():
    assert sieve_of_eratosthenes(1) == []
    assert sieve_of_eratosthenes(0) == []


def test_sieve_count():
    # There are 25 primes below 100
    assert len(sieve_of_eratosthenes(100)) == 25


def test_sieve_all_prime():
    """Every number returned by the sieve must be prime."""
    primes = sieve_of_eratosthenes(500)
    for p in primes:
        assert _is_prime_miller_rabin(p), f"{p} flagged as prime by sieve but Miller-Rabin disagrees"


# ---------------------------------------------------------------------------
# Agent integration tests
# ---------------------------------------------------------------------------


def test_primality_agent_run():
    state = SharedState()
    agent = PrimalityAgent(state, limit=100)
    result = agent.run()

    assert result["prime_count"] == 25
    assert result["limit"] == 100
    assert state.get_result("primes_list") is not None
    assert state.get_result("primes_set") is not None
    assert 2 in state.get_result("primes_set")
    assert 100 not in state.get_result("primes_set")


def test_primality_agent_is_prime():
    state = SharedState()
    agent = PrimalityAgent(state, limit=100)
    agent.run()  # populate cache

    assert agent.is_prime(97)
    assert not agent.is_prime(99)
    # Beyond limit — uses Miller-Rabin
    assert agent.is_prime(101)
    assert not agent.is_prime(102)
