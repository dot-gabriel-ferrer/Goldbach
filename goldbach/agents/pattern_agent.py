"""
PatternAnalysisAgent
====================
Analyses statistical and structural patterns in the Goldbach decompositions
produced by SimulationAgent.

Observations include:
  * Goldbach comet — g(n) = number of ways to write n as p+q
  * Minimum prime in pairs (how close is the smallest prime to 2?)
  * Distribution of pairs per even number
  * Running average of g(n)
"""

from __future__ import annotations

import statistics
from typing import Any, Dict, List, Tuple

from goldbach.agents.base_agent import BaseAgent
from goldbach.shared_state import MessageType


class PatternAnalysisAgent(BaseAgent):
    """
    Reads ``goldbach_verified`` from shared state and computes pattern metrics.
    """

    @property
    def name(self) -> str:
        return "PatternAnalysisAgent"

    def run(self) -> dict:
        self.set_status("Analysing Goldbach patterns")
        verified: Dict[int, List[Tuple[int, int]]] = self.fetch("goldbach_verified") or {}

        if not verified:
            self.set_status("No verification data available")
            return {"error": "goldbach_verified not found in shared state"}

        pair_counts = {n: len(pairs) for n, pairs in verified.items()}
        counts = list(pair_counts.values())

        # Numbers with fewest / most decompositions
        min_count = min(counts)
        max_count = max(counts)
        ns_with_min = [n for n, c in pair_counts.items() if c == min_count]
        ns_with_max = [n for n, c in pair_counts.items() if c == max_count]

        # Smallest prime used across all pairs (Goldbach comet lower edge)
        smallest_primes: Dict[int, int] = {n: pairs[0][0] for n, pairs in verified.items() if pairs}

        # Running average of g(n)
        running_avg = []
        cumsum = 0
        for n in sorted(pair_counts):
            cumsum += pair_counts[n]
            running_avg.append(cumsum / ((n - 2) // 2 + 1))

        # Twin-prime pairs: pairs where q - p == 2
        twin_pairs = {
            n: [(p, q) for p, q in pairs if q - p == 2]
            for n, pairs in verified.items()
        }
        twin_pair_counts = {n: len(tp) for n, tp in twin_pairs.items() if tp}

        patterns: Dict[str, Any] = {
            "total_even_numbers": len(verified),
            "mean_pairs_per_even": statistics.mean(counts) if counts else 0,
            "median_pairs_per_even": statistics.median(counts) if counts else 0,
            "stdev_pairs_per_even": statistics.stdev(counts) if len(counts) > 1 else 0,
            "min_pair_count": min_count,
            "max_pair_count": max_count,
            "examples_min_pairs": ns_with_min[:5],
            "examples_max_pairs": ns_with_max[:5],
            "even_numbers_with_twin_prime_pairs": len(twin_pair_counts),
            "final_running_avg_pairs": running_avg[-1] if running_avg else 0,
        }

        self.store("goldbach_patterns", patterns)
        self.store("goldbach_pair_counts", pair_counts)
        self.store("goldbach_smallest_primes", smallest_primes)
        self.post(MessageType.RESULT, patterns)
        self.set_status("Pattern analysis complete")
        return patterns
