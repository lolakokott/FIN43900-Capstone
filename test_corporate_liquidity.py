import unittest

from corporate import project1_model
from corporate.liquidity import analyze_liquidity


class LiquidityTests(unittest.TestCase):
    def test_defaults_reuse_project1_and_roll_cash_forward(self):
        report = analyze_liquidity()
        legacy = project1_model.project()
        prior_cash = 1830.286
        for row, original in zip(report["annual"], legacy, strict=True):
            with self.subTest(year=row["year"]):
                self.assertEqual(row["year"], original["year"])
                self.assertAlmostEqual(row["opening_cash_and_short_term_investments"], prior_cash)
                expected_cash = (
                    prior_cash + row["cash_flow_before_new_financing"]
                    + row["new_term_borrowing"] + row["net_revolver_draw"]
                )
                closing_cash = row["closing_cash_and_short_term_investments"]
                self.assertAlmostEqual(closing_cash, expected_cash)
                self.assertAlmostEqual(closing_cash, original["cash"])
                self.assertAlmostEqual(row["revenue"], original["revenue"])
                self.assertEqual(row["price_support_cash_receipt"], 0)
                prior_cash = closing_cash
        self.assertAlmostEqual(
            report["annual"][0]["closing_cash_and_short_term_investments"], 1140.595236, places=6,
        )
        self.assertAlmostEqual(report["annual"][-1]["net_revolver_draw"], 55.045653)
        self.assertEqual(report["maximum_cash_floor_shortfall"], 0)
        self.assertIsNone(report["first_breach_year"])

    def test_support_uses_benchmark_and_eligible_physical_volume(self):
        assumptions = dict(
            ndpr_price_per_kg=40,
            benchmark_price_per_kg={2026: 80, 2027: 110, 2028: 120},
            eligible_volume_fraction={2026: 0.5, 2029: 0},
        )
        supported = analyze_liquidity(**assumptions, support_available=True)["annual"]
        unsupported = analyze_liquidity(**assumptions, support_available=False)["annual"]

        self.assertEqual(
            [row["price_support_cash_receipt"] for row in supported],
            [37.5, 0, 0, 0, 225],
        )
        self.assertTrue(all(row["price_support_cash_receipt"] == 0 for row in unsupported))
        self.assertAlmostEqual(supported[0]["revenue"], 180)
        for row, base in zip(supported, unsupported, strict=True):
            self.assertEqual(row["revenue"], base["revenue"])
        self.assertAlmostEqual(
            supported[0]["cash_flow_before_new_financing"]
            - unsupported[0]["cash_flow_before_new_financing"],
            37.5,
        )
        self.assertAlmostEqual(
            supported[1]["opening_cash_and_short_term_investments"]
            - unsupported[1]["opening_cash_and_short_term_investments"],
            37.5,
        )

    def test_support_with_failed_borrowing_and_revolver_limits(self):
        for ceiling, draw, shortfall in (
            (235, 180.045653, 0),
            (100, 100, 80.045653),
            (0, 0, 180.045653),
        ):
            with self.subTest(ceiling=ceiling):
                report = analyze_liquidity(
                    support_available=True, benchmark_price_per_kg=90,
                    eligible_volume_fraction=0.5, fy2030_borrowing=0,
                    revolver_availability=ceiling,
                )
                last = report["annual"][-1]
                self.assertEqual(last["new_term_borrowing"], 0)
                self.assertAlmostEqual(last["financing_required_before_revolver"], 180.045653)
                self.assertAlmostEqual(last["net_revolver_draw"], draw)
                self.assertAlmostEqual(last["closing_cash_and_short_term_investments"], 25 - shortfall)
                self.assertAlmostEqual(report["maximum_cash_floor_shortfall"], shortfall)
                self.assertEqual(report["first_breach_year"], 2030 if shortfall else None)

    def test_financing_limit_and_unfunded_cash_floor(self):
        report = analyze_liquidity(fy2030_borrowing=0, revolver_availability=100)
        last = report["annual"][-1]
        self.assertAlmostEqual(last["financing_required_before_new_borrowing"], 355.045653)
        self.assertAlmostEqual(last["financing_required_before_revolver"], 355.045653)
        self.assertEqual(last["net_revolver_draw"], 100)
        self.assertEqual(last["remaining_revolver_capacity"], 0)
        self.assertAlmostEqual(last["closing_cash_and_short_term_investments"], -230.045653)
        self.assertAlmostEqual(last["cash_floor_shortfall"], 255.045653)
        self.assertEqual(report["first_breach_year"], 2030)
        self.assertEqual(report["maximum_cash_floor_shortfall"], last["cash_floor_shortfall"])

    def test_revolver_ceiling_is_cumulative_and_first_breach_can_precede_peak(self):
        report = analyze_liquidity(capex=600, fy2030_borrowing=0, revolver_availability=100)
        rows = report["annual"]
        self.assertEqual(rows[2]["closing_revolver_balance"], 100)
        self.assertEqual(rows[3]["net_revolver_draw"], 0)
        self.assertEqual(rows[4]["net_revolver_draw"], 0)
        self.assertEqual(report["first_breach_year"], 2028)
        self.assertEqual(report["maximum_cash_floor_shortfall"], rows[-1]["cash_floor_shortfall"])

    def test_later_borrowing_repays_revolver(self):
        rows = analyze_liquidity(capex={2029: 300}, fy2030_borrowing=650)["annual"]
        self.assertGreater(rows[-2]["net_revolver_draw"], 0)
        self.assertAlmostEqual(rows[-1]["net_revolver_draw"], -rows[-2]["closing_revolver_balance"])
        self.assertEqual(rows[-1]["closing_revolver_balance"], 0)
        self.assertEqual(rows[-1]["financing_required_before_revolver"], 0)

    def test_price_uses_physical_volume_and_overrides_are_isolated(self):
        baseline = analyze_liquidity()
        rows = analyze_liquidity(
            ndpr_price_per_kg={2026: 40}, gross_margin={2026: 0.2}, capex={2026: 500},
            revolver_availability=0,
        )["annual"]
        self.assertEqual(rows[0]["ndpr_volume_metric_tons"], 2500)
        self.assertAlmostEqual(rows[0]["revenue"], 80 + 2500 * 40 / 1000)
        self.assertEqual(rows[0]["pre_dda_gross_margin"], 0.2)
        self.assertEqual(rows[0]["capex"], 500)
        self.assertEqual(rows[1]["ndpr_price_per_kg"], 60)
        self.assertEqual(rows[1]["pre_dda_gross_margin"], 0.141)
        self.assertTrue(all(row["net_revolver_draw"] == 0 for row in rows))
        self.assertEqual(analyze_liquidity(), baseline)

    def test_invalid_inputs(self):
        for kwargs in (
            {"ndpr_price_per_kg": -1}, {"ndpr_price_per_kg": "60"},
            {"benchmark_price_per_kg": -1}, {"benchmark_price_per_kg": {2035: 100}},
            {"eligible_volume_fraction": 1.01}, {"eligible_volume_fraction": -0.1},
            {"support_available": 1},
            {"gross_margin": 14.1}, {"gross_margin": -0.1},
            {"capex": float("nan")}, {"capex": {2025: 500}},
            {"capex": {2026.0: 500}}, {"capex": {2026: None}},
            {"fy2030_borrowing": True}, {"fy2030_borrowing": -1},
            {"revolver_availability": float("inf")}, {"revolver_availability": -1},
        ):
            with self.subTest(kwargs=kwargs), self.assertRaisesRegex(ValueError, next(iter(kwargs))):
                analyze_liquidity(**kwargs)


if __name__ == "__main__":
    unittest.main()
