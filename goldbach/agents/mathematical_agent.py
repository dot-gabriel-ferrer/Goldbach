"""
MathematicalProcessAgent
========================
Applies formal mathematical methods to the Goldbach problem.

Tasks performed:
  1. Hardy-Littlewood heuristic estimate of g(n) for a sample of even numbers.
  2. Brun's constant approximation (sum of reciprocals of twin primes).
  3. Checking alignment between empirical g(n) and the H-L prediction.
  4. Density analysis: proportion of even numbers in range where g(n) == 1
     (numbers with a unique decomposition).
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional

from goldbach.agents.base_agent import BaseAgent
from goldbach.shared_state import MessageType


def _twin_prime_constant() -> float:
    """
    Approximate C₂ ≈ ∏_{p prime, p>2} p(p-2)/(p-1)^2.
    We use a product over the first 1 000 odd primes as an approximation.
    """
    from goldbach.agents.primality_agent import sieve_of_eratosthenes

    primes = sieve_of_eratosthenes(8000)[1:]  # skip 2
    product = 1.0
    for p in primes:
        product *= p * (p - 2) / (p - 1) ** 2
    return product


def hardy_littlewood_estimate(n: int, twin_prime_const: float) -> float:
    """
    Hardy-Littlewood conjecture B:
      g(n) ≈ 2 C₂ n / (log n)^2 × ∏_{p | n, p odd prime} (p-1)/(p-2)
    """
    if n < 4 or n % 2 != 0:
        return 0.0
    base = 2.0 * twin_prime_const * n / (math.log(n) ** 2)
    # correction factor for odd prime divisors of n
    from goldbach.agents.primality_agent import _is_prime_miller_rabin

    correction = 1.0
    temp = n
    # factorise n over small primes
    for p in range(3, min(n + 1, 10_001), 2):
        if temp % p == 0:
            if _is_prime_miller_rabin(p):
                correction *= (p - 1) / (p - 2)
            while temp % p == 0:
                temp //= p
        if temp == 1:
            break
    if temp > 2:  # large odd prime factor (skip p==2: formula undefined for p-2 == 0)
        p = temp
        correction *= (p - 1) / (p - 2)
    return base * correction


class MathematicalProcessAgent(BaseAgent):
    """
    Analytical and algebraic examination of the Goldbach problem.
    """

    @property
    def name(self) -> str:
        return "MathematicalProcessAgent"

    def run(self) -> dict:
        self.set_status("Running mathematical analysis")

        pair_counts: Optional[Dict[int, int]] = self.fetch("goldbach_pair_counts")
        primes_list: Optional[List[int]] = self.fetch("primes_list")

        results: Dict[str, Any] = {}

        # 1. Twin-prime constant
        try:
            c2 = _twin_prime_constant()
        except Exception as exc:
            c2 = 1.3203  # fallback
            self._log.warning("Using fallback C2: %s", exc)
        results["twin_prime_constant_approx"] = c2

        # 2. Hardy-Littlewood estimates vs empirical
        if pair_counts:
            sample_ns = sorted(pair_counts.keys())[:100]
            hl_comparisons: List[Dict[str, Any]] = []
            errors = []
            for n in sample_ns:
                empirical = pair_counts[n]
                hl_est = hardy_littlewood_estimate(n, c2)
                rel_err = abs(empirical - hl_est) / max(hl_est, 1)
                errors.append(rel_err)
                hl_comparisons.append(
                    {
                        "n": n,
                        "empirical_g_n": empirical,
                        "hl_estimate": round(hl_est, 3),
                        "relative_error": round(rel_err, 4),
                    }
                )
            results["hl_comparison_sample"] = hl_comparisons[:10]  # top 10 for readability
            results["mean_relative_error_hl"] = round(
                sum(errors) / len(errors) if errors else 0, 4
            )

        # 3. Brun's constant approximation (sum of 1/p for twin primes)
        if primes_list:
            twin_primes = [p for p in primes_list if (p + 2) in set(primes_list)]
            brun_approx = sum(1.0 / p + 1.0 / (p + 2) for p in twin_primes)
            results["brun_constant_approx"] = round(brun_approx, 6)
            results["twin_prime_pairs_found"] = len(twin_primes)

        # 4. Unique-decomposition numbers (g(n) == 1)
        if pair_counts:
            unique_decomp = [n for n, c in pair_counts.items() if c == 1]
            results["unique_decomposition_count"] = len(unique_decomp)
            results["unique_decomposition_examples"] = unique_decomp[:10]

        self.store("math_analysis", results)
        self.post(MessageType.RESULT, results)
        self.set_status("Mathematical analysis complete")
        return results
