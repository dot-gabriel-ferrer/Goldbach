"""
LogicalThinkingAgent
====================
Applies formal logical inference to consolidate findings and identify
deductive chains relevant to the Goldbach conjecture.

The agent:
  1. Verifies consistency between the empirical simulation and known theorems.
  2. Builds an inference chain toward (and identifying gaps to) a full proof.
  3. Classifies the current state of knowledge as one of:
       PROVED | DISPROVED | PARTIAL | OPEN
  4. Identifies logical requirements still needed for a complete proof.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from goldbach.agents.base_agent import BaseAgent
from goldbach.shared_state import MessageType


class LogicalThinkingAgent(BaseAgent):
    """
    Formal logical reasoning about the Goldbach conjecture.
    """

    @property
    def name(self) -> str:
        return "LogicalThinkingAgent"

    def run(self) -> dict:
        self.set_status("Starting logical analysis")

        # Gather evidence from shared state
        counterexample: Optional[int] = self.fetch("goldbach_counterexample")
        verification_limit: Optional[int] = self.fetch("verification_limit")
        patterns: Optional[Dict[str, Any]] = self.fetch("goldbach_patterns")
        math_analysis: Optional[Dict[str, Any]] = self.fetch("math_analysis")
        knowledge_base: Optional[Dict[str, Any]] = self.fetch("knowledge_base")

        inference_chain: List[str] = []
        gaps: List[str] = []

        # Step 1: Empirical evidence
        if verification_limit is not None and counterexample is None:
            inference_chain.append(
                "P1 (Empirical): For all even n in [4, %d], at least one Goldbach "
                "pair exists. No counterexample found." % verification_limit
            )
        elif counterexample is not None:
            inference_chain.append(
                "P1 (Empirical): COUNTEREXAMPLE at n=%d — conjecture is FALSE!" % counterexample
            )

        # Step 2: Known partial results from research
        if knowledge_base:
            inference_chain.append(
                "P2 (Chen's Theorem): Every sufficiently large even integer is the "
                "sum of a prime and a semi-prime (p + p1·p2). This is a weaker "
                "form than Goldbach but rigorously proved."
            )
            inference_chain.append(
                "P3 (Vinogradov / Helfgott): Every odd n > 5 is the sum of three "
                "primes (Weak Goldbach, proved 2013). This does not directly imply "
                "the strong form."
            )
            inference_chain.append(
                "P4 (Montgomery-Vaughan): Almost all even integers satisfy Goldbach "
                "in an asymptotic sense; exceptions form a set of density 0."
            )

        # Step 3: Hardy-Littlewood heuristic alignment
        if math_analysis and "mean_relative_error_hl" in math_analysis:
            err = math_analysis["mean_relative_error_hl"]
            inference_chain.append(
                "P5 (H-L alignment): Hardy-Littlewood estimate for g(n) has mean "
                "relative error %.2f%% over the sample, consistent with the "
                "probabilistic model." % (err * 100)
            )

        # Step 4: Pattern evidence
        if patterns and patterns.get("min_pair_count", 0) >= 1:
            inference_chain.append(
                "P6 (Pattern): g(n) ≥ 1 for all n in the verified range. "
                "Mean g(n) = %.2f suggesting robust growth." % patterns.get("mean_pairs_per_even", 0)
            )

        # Step 5: Logical gaps
        gaps = [
            "GAP-1: Finite computational verification cannot establish an infinite "
            "universal statement. A formal proof or disproof is still required.",
            "GAP-2: Chen's Theorem covers 'prime + semi-prime', not 'prime + prime'. "
            "Closing this gap requires ruling out that the second summand always "
            "requires a composite factor.",
            "GAP-3: The circle method (Hardy-Littlewood) gives an asymptotic formula "
            "but depends on unproved bounds on exponential sums near major arcs.",
            "GAP-4: Any proof via GRH would be conditional; unconditional proof "
            "remains out of reach with current techniques.",
        ]

        # Step 6: Overall status
        if counterexample is not None:
            status = "DISPROVED"
        elif verification_limit is not None and verification_limit >= 10_000:
            status = "PARTIAL"  # empirically strong, no general proof
        else:
            status = "OPEN"

        conclusion = {
            "status": status,
            "inference_chain": inference_chain,
            "logical_gaps": gaps,
            "summary": (
                "The Goldbach conjecture is OPEN as of this analysis. "
                "Computational evidence is strong up to %s and "
                "partial theoretical results (Chen, Vinogradov) support "
                "the conjecture, but a complete rigorous proof is not yet known."
                % (str(verification_limit) if verification_limit else "unknown limit")
            ),
        }

        self.store("logical_conclusion", conclusion)
        self.post(MessageType.RESULT, conclusion)
        self.set_status("Logical analysis complete — status: %s" % status)
        return conclusion
