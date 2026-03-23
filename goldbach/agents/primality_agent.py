"""
PrimalityAgent
==============
Specialised in efficient primality testing and prime-set construction.

Provides:
  * Sieve of Eratosthenes for small ranges
  * Miller-Rabin deterministic test for larger numbers
  * A shared prime cache accessible to other agents
"""

from __future__ import annotations

import math
from typing import List, Set

from goldbach.agents.base_agent import BaseAgent
from goldbach.shared_state import MessageType, SharedState

# Deterministic witnesses sufficient for n < 3,317,044,064,679,887,385,961,981
_MILLER_RABIN_WITNESSES = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]


def _is_prime_miller_rabin(n: int) -> bool:
    """Deterministic Miller-Rabin primality test."""
    if n < 2:
        return False
    if n == 2 or n == 3:
        return True
    if n % 2 == 0:
        return False

    # Write n-1 as 2^r * d
    r, d = 0, n - 1
    while d % 2 == 0:
        r += 1
        d //= 2

    for a in _MILLER_RABIN_WITNESSES:
        if a >= n:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True


def sieve_of_eratosthenes(limit: int) -> List[int]:
    """Return all primes up to *limit* (inclusive) via the sieve."""
    if limit < 2:
        return []
    is_prime = bytearray([1]) * (limit + 1)
    is_prime[0] = is_prime[1] = 0
    for i in range(2, math.isqrt(limit) + 1):
        if is_prime[i]:
            is_prime[i * i :: i] = bytearray(len(is_prime[i * i :: i]))
    return [i for i, v in enumerate(is_prime) if v]


class PrimalityAgent(BaseAgent):
    """
    Builds a prime set up to *limit* and stores it on the shared state for
    use by SimulationAgent and PatternAnalysisAgent.
    """

    def __init__(self, state: SharedState, limit: int = 10_000) -> None:
        super().__init__(state)
        self.limit = limit

    @property
    def name(self) -> str:
        return "PrimalityAgent"

    def is_prime(self, n: int) -> bool:
        """
        Test primality.  Uses the cached sieve for n ≤ limit, Miller-Rabin
        otherwise.
        """
        primes_set: Set[int] = self.fetch("primes_set") or set()
        if n <= self.limit:
            return n in primes_set
        return _is_prime_miller_rabin(n)

    def run(self) -> dict:
        self.set_status("Building prime sieve up to %d" % self.limit)
        primes = sieve_of_eratosthenes(self.limit)
        primes_set = set(primes)

        self.store("primes_list", primes)
        self.store("primes_set", primes_set)
        self.store("prime_count", len(primes))
        self.post(
            MessageType.RESULT,
            {
                "prime_count": len(primes),
                "largest_prime": primes[-1] if primes else None,
                "limit": self.limit,
            },
        )
        self.set_status("Done — %d primes found up to %d" % (len(primes), self.limit))
        return {"prime_count": len(primes), "limit": self.limit}
