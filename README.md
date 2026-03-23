# Goldbach

A **multi-agent Python system** for rigorously investigating the Goldbach
conjecture:

> *Every even integer greater than 2 can be expressed as the sum of two prime numbers.*
>
> — Christian Goldbach, letter to Euler, 1742

---

## Agent Architecture

The system is composed of ten specialised agents coordinated by a central
orchestrator:

| Agent | Role |
|---|---|
| `PlanningAgent` | Establishes and revises the investigation plan |
| `ResearchAgent` | Loads the theoretical knowledge base (Chen, Vinogradov, Hardy-Littlewood, …) |
| `PrimalityAgent` | Builds a prime sieve (Eratosthenes) and provides Miller-Rabin tests |
| `SimulationAgent` | Computationally verifies Goldbach for all even n in [4, limit] |
| `PatternAnalysisAgent` | Analyses the Goldbach comet and pair-count statistics |
| `MathematicalProcessAgent` | Applies Hardy-Littlewood heuristics, Brun's constant, analytic comparisons |
| `LogicalThinkingAgent` | Builds a formal inference chain and identifies logical gaps |
| `SynthesisAgent` | Composes the unified final report |
| `EvaluationAgent` | Scores the investigation (coverage, rigour, consistency, completeness) |
| `ResurrectionAgent` | Re-orients the team with remediation steps when quality is below threshold |

All agents communicate exclusively through a thread-safe **SharedState** bus
(post/read messages, store/fetch results, shared plan).

### Execution phases

```
Phase 0  — Plan:          PlanningAgent
Phase 1  — Knowledge:     ResearchAgent
Phase 2  — Primes:        PrimalityAgent
Phase 3  — Simulation:    SimulationAgent
Phase 4  — Pattern:       PatternAnalysisAgent
Phase 5  — Math:          MathematicalProcessAgent
Phase 6  — Logic:         LogicalThinkingAgent
Phase 7  — Synthesis:     SynthesisAgent
Phase 8  — Evaluation:    EvaluationAgent
Phase 9  — Resurrection:  ResurrectionAgent  (if score < threshold)
```

---

## Quick Start

```bash
# Install
pip install -e ".[dev]"

# Run with default settings (verify up to 10 000)
python main.py

# Custom range
python main.py --limit 100000

# Adjust resurrection threshold
python main.py --limit 50000 --threshold 0.75
```

---

## Project Structure

```
goldbach/
  __init__.py
  shared_state.py           # Thread-safe message bus and result store
  orchestrator.py           # GoldbachOrchestrator — coordinates all agents
  agents/
    __init__.py
    base_agent.py           # Abstract BaseAgent
    primality_agent.py      # Sieve + Miller-Rabin
    simulation_agent.py     # Computational verification
    pattern_agent.py        # Statistical pattern analysis
    mathematical_agent.py   # Analytic methods (Hardy-Littlewood, Brun)
    logical_agent.py        # Formal inference chain
    research_agent.py       # Theoretical knowledge base
    synthesis_agent.py      # Final report composition
    evaluation_agent.py     # Quality scoring
    planning_agent.py       # Plan management
    resurrection_agent.py   # Plan re-orientation
main.py                     # CLI entry point
tests/
  test_shared_state.py
  test_primality_agent.py
  test_simulation_agent.py
  test_agents.py
  test_orchestrator.py
```

---

## Running Tests

```bash
pytest tests/ -v
```

---

## Mathematical Notes

This system does **not** claim to prove or disprove the Goldbach conjecture —
it is an unsolved problem as of 2025.  The framework:

* **Computationally verifies** the conjecture for all even numbers up to the
  chosen limit (the external record is ~4 × 10¹⁸, Oliveira e Silva et al. 2014).
* **Applies the Hardy-Littlewood** heuristic estimate
  `g(n) ≈ 2C₂ · n / (log n)² · ∏ (p-1)/(p-2)` and compares it with empirical
  pair counts.
* **Documents logical gaps** between what is computationally verified and what
  a complete proof would require.
* **Triggers a resurrection cycle** when the investigation quality score falls
  below the configured threshold, appending targeted remediation steps to the
  plan.
