"""
PlanningAgent
=============
Creates and maintains a structured investigation plan.  It reads the current
state of the investigation and adjusts the plan accordingly, posting
PLAN_UPDATE messages to the bus whenever the plan changes.

The plan is a prioritised list of investigation steps stored in the shared
state.
"""

from __future__ import annotations

from typing import List

from goldbach.agents.base_agent import BaseAgent
from goldbach.shared_state import MessageType

_INITIAL_PLAN: List[str] = [
    "1. Load theoretical knowledge base (ResearchAgent)",
    "2. Build prime sieve up to verification limit (PrimalityAgent)",
    "3. Computationally verify Goldbach for [4, limit] (SimulationAgent)",
    "4. Analyse statistical patterns in decompositions (PatternAnalysisAgent)",
    "5. Apply Hardy-Littlewood heuristics and compute analytic metrics (MathematicalProcessAgent)",
    "6. Build logical inference chain; identify gaps (LogicalThinkingAgent)",
    "7. Synthesise all findings into a unified report (SynthesisAgent)",
    "8. Evaluate quality and rigour of the investigation (EvaluationAgent)",
    "9. If evaluation score < threshold, trigger ResurrectionAgent for re-orientation",
]


class PlanningAgent(BaseAgent):
    """
    Establishes and optionally revises the investigation plan.
    """

    @property
    def name(self) -> str:
        return "PlanningAgent"

    def run(self) -> dict:
        self.set_status("Establishing investigation plan")
        self.state.set_plan(_INITIAL_PLAN)
        self.post(
            MessageType.PLAN_UPDATE,
            {"action": "initialise", "plan": _INITIAL_PLAN},
        )
        self.set_status("Plan established with %d steps" % len(_INITIAL_PLAN))
        return {"plan": _INITIAL_PLAN, "step_count": len(_INITIAL_PLAN)}

    def revise_plan(self, extra_steps: List[str]) -> dict:
        """
        Append extra steps to the current plan (called by ResurrectionAgent).
        """
        for step in extra_steps:
            self.state.append_plan_step(step)
        updated_plan = self.state.get_plan()
        self.post(
            MessageType.PLAN_UPDATE,
            {"action": "revise", "plan": updated_plan},
        )
        self.set_status("Plan revised — now %d steps" % len(updated_plan))
        return {"updated_plan": updated_plan}
