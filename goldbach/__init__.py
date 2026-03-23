"""
Goldbach Multi-Agent System
===========================
A team of specialised agents that collaboratively approach the Goldbach
conjecture: every even integer > 2 is expressible as the sum of two primes.

The system does not claim to prove or disprove an unsolved conjecture; its
purpose is to provide a rigorous, extensible computational and logical
framework for investigating the problem at scale.
"""

from goldbach.orchestrator import GoldbachOrchestrator

__all__ = ["GoldbachOrchestrator"]
