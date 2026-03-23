"""
SimulationAgent
===============
Computationally verifies the Goldbach conjecture for all even integers in a
given range, recording the Goldbach decompositions (pairs of primes that sum
to each even number).
"""

from __future__ import annotations

from typing import Dict, List, Optional, Set, Tuple

from goldbach.agents.base_agent import BaseAgent
from goldbach.agents.primality_agent import _is_prime_miller_rabin
from goldbach.shared_state import MessageType, SharedState


def goldbach_pairs(n: int, primes_set: Set[int]) -> List[Tuple[int, int]]:
    """
    Return all (p, q) with p ≤ q, p+q == n, both prime.
    *n* must be an even integer > 2.
    """
    if n <= 2 or n % 2 != 0:
        return []
    pairs: List[Tuple[int, int]] = []
    for p in primes_set:
        if p > n // 2:
            break
        q = n - p
        if q in primes_set:
            pairs.append((p, q))
    return sorted(pairs)


class SimulationAgent(BaseAgent):
    """
    Verifies the Goldbach conjecture for every even number in [4, *upper_bound*].

    Stores:
      * ``goldbach_verified``     — dict mapping even n → list of prime pairs
      * ``goldbach_counterexample`` — first counterexample found, or None
      * ``verification_limit``    — the upper bound checked
    """

    def __init__(
        self,
        state: SharedState,
        upper_bound: int = 10_000,
    ) -> None:
        super().__init__(state)
        self.upper_bound = upper_bound

    @property
    def name(self) -> str:
        return "SimulationAgent"

    def _get_primes_set(self) -> Set[int]:
        primes_set: Optional[Set[int]] = self.fetch("primes_set")
        if primes_set is None:
            # Fallback: generate on the fly (slower)
            self._log.warning(
                "primes_set not found in shared state; building locally."
            )
            from goldbach.agents.primality_agent import sieve_of_eratosthenes

            primes_set = set(sieve_of_eratosthenes(self.upper_bound))
        return primes_set

    def run(self) -> dict:
        self.set_status("Starting Goldbach verification up to %d" % self.upper_bound)
        primes_set = self._get_primes_set()

        verified: Dict[int, List[Tuple[int, int]]] = {}
        counterexample: Optional[int] = None
        checked = 0

        for n in range(4, self.upper_bound + 1, 2):
            pairs = goldbach_pairs(n, primes_set)
            if not pairs:
                # Need Miller-Rabin check for numbers beyond sieve range
                # Recalculate with full primality test
                fallback_pairs: List[Tuple[int, int]] = []
                for p in range(2, n // 2 + 1):
                    if _is_prime_miller_rabin(p):
                        q = n - p
                        if _is_prime_miller_rabin(q):
                            fallback_pairs.append((p, q))
                            break
                if not fallback_pairs:
                    counterexample = n
                    self._log.error(
                        "COUNTEREXAMPLE FOUND: %d cannot be written as sum of two primes!",
                        n,
                    )
                    break
                verified[n] = fallback_pairs
            else:
                verified[n] = pairs
            checked += 1

        self.store("goldbach_verified", verified)
        self.store("goldbach_counterexample", counterexample)
        self.store("verification_limit", self.upper_bound)

        summary = {
            "even_numbers_checked": checked,
            "upper_bound": self.upper_bound,
            "counterexample": counterexample,
            "conjecture_holds": counterexample is None,
        }
        self.post(MessageType.RESULT, summary)
        self.set_status(
            "Verification complete — conjecture holds=%s up to %d"
            % (counterexample is None, self.upper_bound)
        )
        return summary
