"""
goldbach.agents package
"""

from goldbach.agents.base_agent import BaseAgent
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

__all__ = [
    "BaseAgent",
    "EvaluationAgent",
    "LogicalThinkingAgent",
    "MathematicalProcessAgent",
    "PatternAnalysisAgent",
    "PlanningAgent",
    "PrimalityAgent",
    "ResearchAgent",
    "ResurrectionAgent",
    "SimulationAgent",
    "SynthesisAgent",
]
