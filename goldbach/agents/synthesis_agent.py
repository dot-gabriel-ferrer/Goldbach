"""
SynthesisAgent
==============
Integrates the outputs of all other agents into a unified, structured report
on the Goldbach conjecture investigation.
"""

from __future__ import annotations

from typing import Any, Dict

from goldbach.agents.base_agent import BaseAgent
from goldbach.shared_state import MessageType


class SynthesisAgent(BaseAgent):
    """
    Reads all stored results and composes the final investigation report.
    """

    @property
    def name(self) -> str:
        return "SynthesisAgent"

    def run(self) -> dict:
        self.set_status("Synthesising all findings")

        research = self.fetch("research_summary") or {}
        math = self.fetch("math_analysis") or {}
        patterns = self.fetch("goldbach_patterns") or {}
        logic = self.fetch("logical_conclusion") or {}
        kb = self.fetch("knowledge_base") or {}

        report: Dict[str, Any] = {
            "title": "Goldbach Conjecture — Multi-Agent Investigation Report",
            "conjecture": research.get("conjecture", ""),
            "verified_range_external": research.get("verified_range", ""),
            "verified_range_this_run": "up to %s"
            % self.fetch("verification_limit", "N/A"),
            "conjecture_holds_this_run": self.fetch("goldbach_counterexample") is None,
            "computational_summary": {
                "even_numbers_checked": patterns.get("total_even_numbers", 0),
                "mean_pairs_per_even": round(
                    patterns.get("mean_pairs_per_even", 0), 3
                ),
                "median_pairs_per_even": round(
                    patterns.get("median_pairs_per_even", 0), 3
                ),
                "stdev_pairs_per_even": round(
                    patterns.get("stdev_pairs_per_even", 0), 3
                ),
                "unique_decomposition_count": math.get("unique_decomposition_count", 0),
            },
            "analytical_findings": {
                "twin_prime_constant": math.get("twin_prime_constant_approx"),
                "brun_constant_approx": math.get("brun_constant_approx"),
                "hl_mean_relative_error": math.get("mean_relative_error_hl"),
            },
            "key_theoretical_results": kb.get(
                "partial_results",
                research.get("key_partial_results", []),
            ),
            "analytical_tools_available": kb.get("analytical_tools", []),
            "open_questions": kb.get("open_questions", []),
            "logical_status": logic.get("status", "OPEN"),
            "inference_chain": logic.get("inference_chain", []),
            "logical_gaps": logic.get("logical_gaps", []),
            "overall_conclusion": logic.get("summary", ""),
        }

        self.store("final_report", report)
        self.post(MessageType.RESULT, {"report_ready": True, "status": report["logical_status"]})
        self.set_status("Synthesis complete")
        return report
