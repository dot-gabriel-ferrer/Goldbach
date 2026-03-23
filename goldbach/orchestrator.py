"""
GoldbachOrchestrator
====================
Coordinates all specialised agents in the correct execution order, manages
the investigation lifecycle, and enforces the plan-resurrection loop.

Execution phases
----------------
Phase 0 — Plan:          PlanningAgent sets up the investigation plan.
Phase 1 — Knowledge:     ResearchAgent loads the theoretical knowledge base.
Phase 2 — Primes:        PrimalityAgent builds the prime sieve.
Phase 3 — Simulation:    SimulationAgent verifies Goldbach computationally.
Phase 4 — Pattern:       PatternAnalysisAgent analyses decomposition patterns.
Phase 5 — Math:          MathematicalProcessAgent applies analytic methods.
Phase 6 — Logic:         LogicalThinkingAgent builds the inference chain.
Phase 7 — Synthesis:     SynthesisAgent composes the final report.
Phase 8 — Evaluation:    EvaluationAgent scores the investigation.
Phase 9 — Resurrection:  ResurrectionAgent re-orients if score is too low.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, Optional

from goldbach.agents.evaluation_agent import EvaluationAgent
from goldbach.agents.logical_agent import LogicalThinkingAgent
from goldbach.agents.mathematical_agent import MathematicalProcessAgent
from goldbach.agents.pattern_agent import PatternAnalysisAgent
from goldbach.agents.planning_agent import PlanningAgent
from goldbach.agents.primality_agent import PrimalityAgent
from goldbach.agents.research_agent import ResearchAgent
from goldbach.agents.resurrection_agent import ResurrectionAgent
from goldbach.agents.simulation_agent import SimulationAgent
from goldbach.agents.synthesis_agent import SynthesisAgent
from goldbach.shared_state import SharedState

logger = logging.getLogger(__name__)


class GoldbachOrchestrator:
    """
    High-level coordinator for the multi-agent Goldbach investigation.

    Parameters
    ----------
    upper_bound:
        The highest even number to verify computationally (default: 10 000).
    resurrection_threshold:
        Minimum acceptable quality score from EvaluationAgent before
        ResurrectionAgent is triggered (default: 0.65).
    verbose:
        When True, sets up basic logging to stdout.
    """

    def __init__(
        self,
        upper_bound: int = 10_000,
        resurrection_threshold: float = 0.65,
        verbose: bool = True,
    ) -> None:
        if verbose:
            logging.basicConfig(
                level=logging.INFO,
                format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
                datefmt="%H:%M:%S",
            )

        self.upper_bound = upper_bound
        self.state = SharedState()

        # Instantiate all agents
        self.planning = PlanningAgent(self.state)
        self.research = ResearchAgent(self.state)
        self.primality = PrimalityAgent(self.state, limit=upper_bound + 1)
        self.simulation = SimulationAgent(self.state, upper_bound=upper_bound)
        self.pattern = PatternAnalysisAgent(self.state)
        self.math = MathematicalProcessAgent(self.state)
        self.logic = LogicalThinkingAgent(self.state)
        self.synthesis = SynthesisAgent(self.state)
        self.evaluation = EvaluationAgent(self.state)
        self.resurrection = ResurrectionAgent(self.state, threshold=resurrection_threshold)

    def run(self) -> Dict[str, Any]:
        """
        Execute all investigation phases in order and return the final report.
        """
        logger.info("=" * 60)
        logger.info("  Goldbach Multi-Agent Investigation Starting")
        logger.info("  Verification range: [4, %d]", self.upper_bound)
        logger.info("=" * 60)

        # Phase 0 — Plan
        logger.info("Phase 0: Establishing investigation plan")
        plan_result = self.planning.run()
        for step in plan_result["plan"]:
            logger.info("  %s", step)

        # Phase 1 — Research
        logger.info("Phase 1: Loading theoretical knowledge base")
        self.research.run()

        # Phase 2 — Primes
        logger.info("Phase 2: Building prime sieve")
        prime_result = self.primality.run()
        logger.info("  %d primes found up to %d", prime_result["prime_count"], prime_result["limit"])

        # Phase 3 — Simulation
        logger.info("Phase 3: Computational verification")
        sim_result = self.simulation.run()
        logger.info(
            "  Checked: %d even numbers | Counterexample: %s",
            sim_result["even_numbers_checked"],
            sim_result.get("counterexample", "None"),
        )

        # Phase 4 — Pattern analysis
        logger.info("Phase 4: Pattern analysis")
        self.pattern.run()

        # Phase 5 — Mathematical analysis
        logger.info("Phase 5: Mathematical / analytic methods")
        self.math.run()

        # Phase 6 — Logical reasoning
        logger.info("Phase 6: Logical inference")
        logic_result = self.logic.run()
        logger.info("  Logical status: %s", logic_result.get("status"))

        # Phase 7 — Synthesis
        logger.info("Phase 7: Synthesising report")
        report = self.synthesis.run()

        # Phase 8 — Evaluation
        logger.info("Phase 8: Evaluation")
        eval_result = self.evaluation.run()
        scores = eval_result.get("scores", {})
        logger.info(
            "  Scores — completeness: %.2f | coverage: %.2f | rigour: %.2f | "
            "consistency: %.2f | overall: %.2f",
            scores.get("completeness", 0),
            scores.get("coverage", 0),
            scores.get("rigour", 0),
            scores.get("consistency", 0),
            scores.get("overall", 0),
        )

        # Phase 9 — Resurrection (if needed)
        logger.info("Phase 9: Resurrection check")
        resurrection_result = self.resurrection.run()
        if resurrection_result.get("action") not in ("none_needed", "skipped"):
            logger.info("  Resurrection triggered!")
            for step in resurrection_result.get("remediation_steps", []):
                logger.info("    %s", step)
            # Revise plan with remediation steps
            self.planning.revise_plan(resurrection_result.get("remediation_steps", []))

        logger.info("=" * 60)
        logger.info("  Investigation complete")
        logger.info("  Conjecture status: %s", report.get("logical_status", "OPEN"))
        logger.info("=" * 60)

        return self.state.all_results()

    def get_report(self) -> Optional[Dict[str, Any]]:
        """Return the synthesised final report from shared state."""
        return self.state.get_result("final_report")
