"""
EvaluationAgent
===============
Evaluates the quality, completeness, and rigour of the work performed by
the other agents.

Scoring dimensions:
  1. Coverage   — how large was the verified range vs. what is feasible?
  2. Rigour     — are logical inferences sound? are gaps acknowledged?
  3. Consistency — do empirical results align with theory?
  4. Completeness — have all planned agents produced output?
"""

from __future__ import annotations

from typing import Any, Dict, List

from goldbach.agents.base_agent import BaseAgent
from goldbach.shared_state import MessageType

_EXPECTED_RESULTS = [
    "primes_list",
    "goldbach_verified",
    "goldbach_patterns",
    "math_analysis",
    "logical_conclusion",
    "research_summary",
    "final_report",
]


class EvaluationAgent(BaseAgent):
    """
    Scores the investigation along multiple quality dimensions and flags
    any deficiencies via ALERT messages.
    """

    @property
    def name(self) -> str:
        return "EvaluationAgent"

    def run(self) -> dict:
        self.set_status("Evaluating investigation quality")

        scores: Dict[str, float] = {}
        alerts: List[str] = []

        # ----------------------------------------------------------------
        # 1. Completeness
        # ----------------------------------------------------------------
        produced = [k for k in _EXPECTED_RESULTS if self.fetch(k) is not None]
        completeness = len(produced) / len(_EXPECTED_RESULTS)
        scores["completeness"] = round(completeness, 2)
        missing = [k for k in _EXPECTED_RESULTS if k not in produced]
        if missing:
            msg = "Missing outputs: %s" % missing
            alerts.append(msg)
            self.post(MessageType.ALERT, msg)

        # ----------------------------------------------------------------
        # 2. Coverage
        # ----------------------------------------------------------------
        limit = self.fetch("verification_limit") or 0
        coverage_score = min(limit / 100_000, 1.0)  # full marks at 100k
        scores["coverage"] = round(coverage_score, 2)
        if limit < 1_000:
            msg = "Coverage low: only verified up to %d (recommend ≥ 10 000)." % limit
            alerts.append(msg)
            self.post(MessageType.ALERT, msg)

        # ----------------------------------------------------------------
        # 3. Rigour
        # ----------------------------------------------------------------
        logic = self.fetch("logical_conclusion") or {}
        gaps = logic.get("logical_gaps", [])
        chain = logic.get("inference_chain", [])
        rigour_score = 1.0
        if not chain:
            rigour_score -= 0.4
            alerts.append("No inference chain produced by LogicalThinkingAgent.")
        if not gaps:
            rigour_score -= 0.2
            alerts.append("No logical gaps identified — investigation may lack self-criticism.")
        scores["rigour"] = round(max(rigour_score, 0.0), 2)

        # ----------------------------------------------------------------
        # 4. Consistency
        # ----------------------------------------------------------------
        math = self.fetch("math_analysis") or {}
        hl_err = math.get("mean_relative_error_hl")
        if hl_err is not None:
            consistency_score = max(0.0, 1.0 - hl_err)
        else:
            consistency_score = 0.5
            alerts.append("H-L comparison not available; consistency partially assessed.")
        scores["consistency"] = round(consistency_score, 2)

        # ----------------------------------------------------------------
        # Overall
        # ----------------------------------------------------------------
        overall = round(sum(scores.values()) / len(scores), 2)
        scores["overall"] = overall

        evaluation: Dict[str, Any] = {
            "scores": scores,
            "alerts": alerts,
            "produced_outputs": produced,
            "missing_outputs": missing,
            "recommendation": (
                "Increase verification range and add formal proof attempts."
                if overall < 0.7
                else "Investigation is thorough at current computational scale."
            ),
        }

        self.store("evaluation", evaluation)
        self.post(MessageType.RESULT, evaluation)
        self.set_status("Evaluation complete — overall score: %.2f" % overall)
        return evaluation
