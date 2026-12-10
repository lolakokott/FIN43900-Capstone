"""Cross-component regression tests for the integrated capstone."""

from pathlib import Path
import unittest

from streamlit.testing.v1 import AppTest

from capstone import BASE, DOWNSIDE, SUPPORTED, committee_decision, corporate_scenarios, portfolio_analysis
from project2_portfolio import EQUAL_WEIGHTS, POLICY_WEIGHTS, TICKERS, load_monthly_returns

ROOT = Path(__file__).resolve().parent


class CapstoneTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.monthly = load_monthly_returns((ROOT / "prices.csv").read_text())
        cls.portfolio = cls.analyze()
        cls.scenarios = corporate_scenarios()

    @classmethod
    def analyze(cls, buffer_bps=50):
        return portfolio_analysis(
            cls.monthly, cost_bps=25, buffer_bps=buffer_bps, minimum_bil=0.10,
            volatility_multiplier=1.25, correlation_blend=0.25,
        )

    def test_breach_blocks_requested_mp_even_with_feasible_core(self):
        self.assertIsNotNone(self.portfolio["optimized"])
        for scenario in (DOWNSIDE, SUPPORTED):
            with self.subTest(scenario=scenario):
                result = self.scenarios[scenario]
                self.assertGreater(result["maximum_cash_floor_shortfall"], 0)
                self.assertEqual(result["first_breach_year"], 2030)
                decision = committee_decision(
                    result["maximum_cash_floor_shortfall"], request_mp=True, core_feasible=True,
                )
                self.assertFalse(decision["mp_eligible"])
                self.assertIn("Block", decision["mp_action"])
                self.assertIn("Advance", decision["core_action"])

    def test_no_breach_means_due_diligence_even_when_core_is_infeasible(self):
        portfolio = self.analyze(buffer_bps=10_000)
        self.assertIsNone(portfolio["optimized"])
        decision = committee_decision(
            self.scenarios[BASE]["maximum_cash_floor_shortfall"], request_mp=True,
            core_feasible=portfolio["optimized"] is not None,
        )
        self.assertTrue(decision["mp_eligible"])
        self.assertIn("due diligence only", decision["mp_action"])
        self.assertIn("Defer", decision["core_action"])

    def test_benchmarks_mandate_cost_and_risk_stresses(self):
        benchmarks = self.portfolio["benchmarks"]
        self.assertEqual(benchmarks["Equal weight"]["weights"], EQUAL_WEIGHTS)
        self.assertEqual(benchmarks["Custom 60/40 policy"]["weights"], POLICY_WEIGHTS)
        core = self.portfolio["optimized"]
        self.assertEqual(len(core["weights"]), len(TICKERS))
        self.assertEqual(TICKERS, ("VT", "BIL", "QQQ", "IEF"))
        self.assertGreaterEqual(core["net_return"], 0.075)
        self.assertGreaterEqual(core["reserve"], 0.10)
        stresses = self.portfolio["stresses"]
        self.assertAlmostEqual(stresses["Volatility"]["fixed"]["volatility"], 1.25 * core["volatility"])
        self.assertGreater(stresses["Correlation"]["fixed"]["volatility"], core["volatility"])
        self.assertAlmostEqual(
            stresses["Combined"]["fixed"]["volatility"],
            1.25 * stresses["Correlation"]["fixed"]["volatility"],
        )
        for stress in stresses.values():
            fixed, optimized = stress["fixed"], stress["optimized"]
            self.assertEqual(fixed["weights"], core["weights"])
            self.assertAlmostEqual(fixed["return"] - fixed["net_return"], 0.0025)
            self.assertEqual(fixed["net_return"], core["net_return"])
            self.assertFalse(optimized["failures"])
            self.assertLessEqual(optimized["volatility"], fixed["volatility"])

    def test_app_reruns_committee_decision_for_requested_mp(self):
        app = AppTest.from_file(str(ROOT / "capstone_app.py")).run()
        self.assertFalse(app.exception)
        app.sidebar.checkbox[0].check()
        app.sidebar.selectbox[0].select(DOWNSIDE).run()
        self.assertFalse(app.exception)
        self.assertIn("Block the MP investment request.", [item.value for item in app.markdown])
        app.sidebar.selectbox[0].select(BASE).run()
        self.assertFalse(app.exception)
        self.assertIn(
            "Advance MP to due diligence only. Purchase approval remains pending.",
            [item.value for item in app.markdown],
        )

    def test_qqq_return_downside_applies_same_mandate_and_covariance(self):
        core = self.portfolio["optimized"]
        downside = self.portfolio["return_downside"]
        fixed = downside["fixed"]
        reoptimized = downside["optimized"]
        self.assertAlmostEqual(
            downside["historical_qqq_return"] - downside["stressed_qqq_return"], 0.05
        )
        self.assertEqual(fixed["weights"], core["weights"])
        self.assertEqual(fixed["volatility"], core["volatility"])
        self.assertAlmostEqual(fixed["net_return"], 0.0636188787)
        self.assertTrue(fixed["failures"])
        self.assertEqual(reoptimized["weights"], (0.60, 0.40, 0.0, 0.0))
        self.assertAlmostEqual(reoptimized["net_return"], 0.0784310369)
        self.assertFalse(reoptimized["failures"])
        self.assertIsNone(self.analyze(buffer_bps=10_000)["return_downside"]["fixed"])


if __name__ == "__main__":
    unittest.main()
