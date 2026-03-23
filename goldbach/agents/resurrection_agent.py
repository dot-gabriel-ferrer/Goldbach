"""
ResurrectionAgent
=================
Re-orients the investigation when the EvaluationAgent determines that the
overall quality score is below an acceptable threshold.

The resurrection cycle:
  1. Reads the evaluation report and identifies weak dimensions.
  2. Posts RESURRECTION messages with targeted improvement actions.
  3. Instructs the PlanningAgent to append remediation steps.
  4. Optionally triggers re-execution of specific agents.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from goldbach.agents.base_agent import BaseAgent
from goldbach.shared_state import MessageType, SharedState

_RESURRECTION_THRESHOLD = 0.65


class ResurrectionAgent(BaseAgent):
    """
    Monitors evaluation results and drives plan resurrection when needed.
    """

    def __init__(self, state: SharedState, threshold: float = _RESURRECTION_THRESHOLD) -> None:
        super().__init__(state)
        self.threshold = threshold

    @property
    def name(self) -> str:
        return "ResurrectionAgent"

    def run(self) -> dict:
        self.set_status("Checking evaluation for resurrection need")
        evaluation: Optional[Dict[str, Any]] = self.fetch("evaluation")

        if evaluation is None:
            self.set_status("No evaluation available — skipping resurrection")
            return {"action": "skipped", "reason": "no evaluation data"}

        scores = evaluation.get("scores", {})
        overall = scores.get("overall", 1.0)

        if overall >= self.threshold:
            self.set_status(
                "Score %.2f ≥ threshold %.2f — no resurrection needed"
                % (overall, self.threshold)
            )
            return {"action": "none_needed", "overall_score": overall}

        # Build targeted remediation steps
        remediation: List[str] = []
        alerts = evaluation.get("alerts", [])
        missing = evaluation.get("missing_outputs", [])

        if scores.get("coverage", 1.0) < 0.5:
            remediation.append(
                "R1: Increase SimulationAgent verification range to ≥ 100 000."
            )
        if scores.get("rigour", 1.0) < 0.7:
            remediation.append(
                "R2: Re-run LogicalThinkingAgent with extended inference rules."
            )
        if scores.get("consistency", 1.0) < 0.7:
            remediation.append(
                "R3: Re-run MathematicalProcessAgent with larger prime sample."
            )
        if missing:
            remediation.append(
                "R4: Re-run missing agents to produce: %s." % ", ".join(missing)
            )
        if not remediation:
            remediation.append(
                "R0: General quality improvement — expand analysis depth."
            )

        payload = {
            "overall_score": overall,
            "threshold": self.threshold,
            "remediation_steps": remediation,
            "alerts": alerts,
        }
        self.post(MessageType.RESURRECTION, payload)
        self.store("resurrection_plan", payload)
        self.set_status(
            "Resurrection triggered — %d remediation steps" % len(remediation)
        )
        return payload
