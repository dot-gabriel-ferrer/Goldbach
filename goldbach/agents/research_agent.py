"""
ResearchAgent
=============
Curates and summarises key theoretical knowledge about the Goldbach conjecture:
historical context, known partial results, analytical tools, and open
sub-problems.  This agent works from a built-in knowledge base (no network
calls required) and enriches the shared state with structured reference data.
"""

from __future__ import annotations

from typing import Any, Dict

from goldbach.agents.base_agent import BaseAgent
from goldbach.shared_state import MessageType

# ---------------------------------------------------------------------------
# Built-in knowledge base
# ---------------------------------------------------------------------------
KNOWLEDGE_BASE: Dict[str, Any] = {
    "conjecture": (
        "Goldbach's Conjecture (1742): Every even integer greater than 2 can be "
        "expressed as the sum of two prime numbers."
    ),
    "strong_vs_weak": {
        "strong": (
            "Strong Goldbach: every even n > 2 is the sum of two primes. "
            "Unproven as of 2025."
        ),
        "weak": (
            "Weak (Odd) Goldbach: every odd n > 5 is the sum of three primes. "
            "Proved by Harald Helfgott in 2013."
        ),
    },
    "verified_range": (
        "Computationally verified for all even numbers up to ~4 × 10^18 "
        "(Oliveira e Silva et al., 2014)."
    ),
    "partial_results": [
        {
            "result": "Chen's Theorem (1966/1973)",
            "statement": (
                "Every sufficiently large even integer is the sum of a prime and "
                "a semi-prime (product of at most two primes)."
            ),
            "authors": "Jing-Run Chen",
        },
        {
            "result": "Vinogradov's Theorem (1937)",
            "statement": (
                "Every sufficiently large odd integer is the sum of three primes."
            ),
            "authors": "Ivan Vinogradov",
        },
        {
            "result": "Goldbach-Linnik theorem",
            "statement": (
                "Every even integer is the sum of two primes and at most K powers "
                "of 2 for some effective constant K."
            ),
            "authors": "Linnik, 1951",
        },
        {
            "result": "Density result",
            "statement": (
                "Almost all even integers satisfy the conjecture in an asymptotic "
                "sense (Montgomery & Vaughan, 1975)."
            ),
            "authors": "Montgomery & Vaughan",
        },
    ],
    "analytical_tools": [
        "Hardy-Littlewood circle method",
        "Sieve theory (Brun, Selberg sieves)",
        "Exponential sums (Vinogradov's method)",
        "L-functions and the Generalised Riemann Hypothesis",
        "Probabilistic heuristics (Cramér's model)",
    ],
    "open_questions": [
        "Does every even n > 2 have at least one Goldbach pair? (The conjecture itself)",
        "Does g(n) = #{(p,q): p+q=n, p≤q both prime} → ∞ as n → ∞?",
        "Goldbach comet: why does g(n) grow roughly as n / (log n)^2?",
    ],
    "heuristic_estimate": (
        "Hardy-Littlewood conjecture B predicts g(n) ~ C₂ · n / (log n)^2 · "
        "∏_{p|n, p>2} (p-1)/(p-2), where C₂ ≈ 1.3203 is the twin-prime constant."
    ),
}


class ResearchAgent(BaseAgent):
    """
    Populates the shared state with structured theoretical knowledge and
    posts a research summary to the message bus.
    """

    @property
    def name(self) -> str:
        return "ResearchAgent"

    def run(self) -> dict:
        self.set_status("Loading Goldbach knowledge base")
        self.store("knowledge_base", KNOWLEDGE_BASE)

        summary: Dict[str, Any] = {
            "conjecture": KNOWLEDGE_BASE["conjecture"],
            "verified_range": KNOWLEDGE_BASE["verified_range"],
            "key_partial_results": [r["result"] for r in KNOWLEDGE_BASE["partial_results"]],
            "analytical_tools_count": len(KNOWLEDGE_BASE["analytical_tools"]),
            "open_questions_count": len(KNOWLEDGE_BASE["open_questions"]),
        }
        self.store("research_summary", summary)
        self.post(MessageType.RESULT, summary)
        self.set_status("Research base loaded")
        return summary
