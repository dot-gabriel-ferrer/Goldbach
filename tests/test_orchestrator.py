"""
Integration test for the full GoldbachOrchestrator pipeline.
"""

from goldbach.orchestrator import GoldbachOrchestrator


def test_orchestrator_runs_and_produces_report():
    orch = GoldbachOrchestrator(upper_bound=200, verbose=False)
    all_results = orch.run()

    assert "final_report" in all_results
    report = all_results["final_report"]
    assert report["conjecture_holds_this_run"] is True
    assert report["logical_status"] in ("PARTIAL", "OPEN", "DISPROVED")


def test_orchestrator_no_counterexample():
    orch = GoldbachOrchestrator(upper_bound=500, verbose=False)
    orch.run()
    assert orch.state.get_result("goldbach_counterexample") is None


def test_orchestrator_evaluation_scores():
    orch = GoldbachOrchestrator(upper_bound=200, verbose=False)
    orch.run()
    evaluation = orch.state.get_result("evaluation")
    assert evaluation is not None
    assert evaluation["scores"]["overall"] > 0.5


def test_orchestrator_get_report():
    orch = GoldbachOrchestrator(upper_bound=100, verbose=False)
    orch.run()
    report = orch.get_report()
    assert report is not None
    assert "inference_chain" in report
    assert len(report["inference_chain"]) >= 1


def test_orchestrator_resurrection_plan_on_tiny_range():
    """With a very small range, coverage score will be low and resurrection should trigger."""
    orch = GoldbachOrchestrator(upper_bound=10, resurrection_threshold=0.99, verbose=False)
    orch.run()
    # The resurrection agent should have fired; resurrection plan should exist
    resurrection = orch.state.get_result("resurrection_plan")
    assert resurrection is not None
    assert len(resurrection.get("remediation_steps", [])) >= 1
