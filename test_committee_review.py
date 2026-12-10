"""Evidence review tests using mocked Purdue completions and real capstone results."""

import json
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

import requests
from streamlit.testing.v1 import AppTest

from committee_review import (
    ENDPOINT, RejectedCompletion, ReviewError, request_review, review_id, system_readiness,
    validate_review,
)

ROOT = Path(__file__).resolve().parent
ENV = {"GENAI_API_KEY": "test-key", "GENAI_MODEL": "test-model"}


def output(evidence, *, severity="clear"):
    def cite(ref):
        return {"ref": ref, "value": evidence[ref]}

    corporate = "corporate.Project 1 base.maximum_cash_floor_shortfall"
    return {
        "review_id": review_id(evidence),
        "findings": [
            {"topic": topic, "severity": severity, "assessment": "Assess the cited evidence.",
             "evidence": [cite(ref) for ref in refs]}
            for topic, refs in (
                ("contradictions", ("decision.mp_eligible", corporate)),
                ("unsupported_assumptions", ("assumptions.annual_cost_bps",)),
                ("corporate_financing", (corporate,)),
                ("portfolio_limitations", ("portfolio.optimized.net_return",)),
            )
        ],
    }


def completion(review, finish_reason="stop"):
    response = Mock(status_code=200)
    response.json.return_value = {
        "choices": [{"finish_reason": finish_reason, "message": {"content": json.dumps(review)}}]
    }
    return response


class CommitteeReviewTests(unittest.TestCase):
    def setUp(self):
        self.evidence = {
            "decision.mp_eligible": True,
            "corporate.Project 1 base.maximum_cash_floor_shortfall": 0.0,
            "assumptions.annual_cost_bps": 25,
            "portfolio.optimized.net_return": 0.075,
        }

    @patch.dict("os.environ", ENV)
    @patch("committee_review.requests.post")
    def test_purdue_request_and_validation(self, post):
        review = output(self.evidence)
        post.return_value = completion(review)
        self.assertEqual(request_review(self.evidence), review)
        self.assertEqual(post.call_args.args, (ENDPOINT,))
        self.assertEqual(post.call_args.kwargs["headers"]["Authorization"], "Bearer test-key")
        payload = post.call_args.kwargs["json"]
        self.assertEqual(payload["model"], "test-model")
        self.assertFalse(payload["stream"])
        self.assertIn(json.dumps(self.evidence, sort_keys=True), payload["messages"][0]["content"])

    @patch("committee_review.requests.post")
    def test_unavailable_or_incomplete_provider(self, post):
        with patch.dict("os.environ", {}, clear=True), self.assertRaises(ReviewError):
            request_review(self.evidence)
        post.assert_not_called()
        with patch.dict("os.environ", ENV):
            post.side_effect = requests.Timeout("internal details")
            with self.assertRaisesRegex(ReviewError, "request failed"):
                request_review(self.evidence)
            post.side_effect = None
            post.return_value = completion(output(self.evidence), finish_reason="length")
            with self.assertRaisesRegex(ReviewError, "complete review"):
                request_review(self.evidence)
            post.return_value = completion(output(self.evidence))
            post.return_value.json.return_value = {"choices": []}
            with self.assertRaisesRegex(ReviewError, "invalid completion"):
                request_review(self.evidence)

    @patch.dict("os.environ", ENV)
    @patch("committee_review.requests.post")
    def test_provider_cannot_supply_an_incorrect_numerical_claim(self, post):
        review = output(self.evidence)
        review["findings"][3]["evidence"][0]["value"] = 0.08
        post.return_value = completion(review)
        with self.assertRaisesRegex(ReviewError, "deterministic evidence"):
            request_review(self.evidence)

    @patch.dict("os.environ", ENV)
    @patch("committee_review.requests.post")
    def test_decision_only_completion_is_rejected_and_content_is_redacted(self, post):
        review = output(self.evidence)
        review["findings"][0]["evidence"].pop()
        review["findings"][0]["assessment"] = "Assess the cited evidence. test-key"
        post.return_value = completion(review)
        with self.assertRaisesRegex(
            RejectedCompletion, "Contradictions must compare a decision with calculated results"
        ) as caught:
            request_review(self.evidence)
        self.assertEqual(caught.exception.content, json.dumps(review).replace("test-key", "[REDACTED]"))

    def test_clear_review_cannot_override_deterministic_blocks(self):
        review = validate_review(json.dumps(output(self.evidence)), self.evidence)
        for core_feasible, request_mp, eligible in ((False, False, True), (True, True, False)):
            with self.subTest(core_feasible=core_feasible, request_mp=request_mp):
                self.assertIn("deterministic committee checks", system_readiness(
                    review, "Purdue API", core_feasible=core_feasible,
                    request_mp=request_mp, mp_eligible=eligible,
                ))

    def test_rejects_stale_missing_invented_and_wrong_evidence(self):
        review = output(self.evidence)
        with self.assertRaisesRegex(ReviewError, "snapshot"):
            validate_review(json.dumps(review), self.evidence | {"assumptions.annual_cost_bps": 50})
        for changes in ({"ref": "unknown"}, {"value": False}, {"value": 100}):
            with self.subTest(changes=changes):
                review = output(self.evidence)
                review["findings"][2]["evidence"][0].update(changes)
                with self.assertRaises(ReviewError):
                    validate_review(json.dumps(review), self.evidence)
        review = output(self.evidence)
        review["findings"].pop()
        with self.assertRaisesRegex(ReviewError, "required topic"):
            validate_review(json.dumps(review), self.evidence)
        review = output(self.evidence)
        review["findings"][0]["assessment"] = "Expected gain is 10%."
        with self.assertRaisesRegex(ReviewError, "qualitative"):
            validate_review(json.dumps(review), self.evidence)

    def test_analyst_confirmation_cannot_override_review_findings(self):
        for severity, expected in (
            ("caveat", "Qualified readiness only"),
            ("blocker", "Readiness blocked by the evidence review"),
        ):
            with self.subTest(severity=severity):
                review = output(self.evidence)
                review["findings"][1]["severity"] = severity
                self.assertIn(expected, system_readiness(
                    review, "Purdue API", core_feasible=True, request_mp=False,
                    mp_eligible=True, analyst_decision="confirm",
                ))

    @patch.dict("os.environ", ENV)
    @patch("committee_review.requests.post")
    def test_app_readiness_gate_and_manual_fallback(self, post):
        app = AppTest.from_file(str(ROOT / "capstone_app.py")).run()
        self.assertFalse(app.exception)
        self.assertIn("Readiness pending a validated evidence review.", app.warning[0].value)
        post.assert_not_called()

        def reply(*args, **kwargs):
            prompt = kwargs["json"]["messages"][0]["content"]
            evidence = json.loads(prompt.split("\nEvidence:\n", 1)[1])
            self.assertEqual(evidence["assumptions.monthly_observations"], 59)
            self.assertGreater(evidence["corporate.Downside without price support.maximum_cash_floor_shortfall"], 0)
            return completion(output(evidence))

        post.side_effect = reply
        app.button[0].click().run()
        self.assertFalse(app.success)
        self.assertIn("pending analyst confirmation", app.warning[0].value)
        app.radio[0].set_value("qualify")
        app.button[2].click().run()
        self.assertIn("explain any qualification", app.error[0].value)
        app.text_area[1].set_value("The review omits assumed FY2030 term borrowing.")
        app.button[2].click().run()
        self.assertFalse(app.success)
        self.assertIn("Qualified readiness only", app.warning[0].value)
        app.radio[0].set_value("reject")
        app.button[2].click().run()
        self.assertIn("analyst rejection", app.warning[0].value)
        app.radio[0].set_value("confirm")
        app.text_area[1].set_value("")
        app.button[2].click().run()
        self.assertEqual(app.success[0].value, "System readiness approved.")
        manual = app.session_state.review_result[0]

        rejected = json.loads(json.dumps(manual))
        rejected["findings"][0]["evidence"].pop()
        post.side_effect = None
        post.return_value = completion(rejected)
        app.button[0].click().run()
        self.assertFalse(app.success)
        self.assertIn("Contradictions must compare", app.error[0].value)
        self.assertIn(json.dumps(rejected), [block.value for block in app.code])
        post.side_effect = reply

        app.text_area[0].set_value(json.dumps(manual))
        app.button[1].click().run()
        self.assertFalse(app.success)
        self.assertIn("pending analyst confirmation", app.warning[0].value)
        app.radio[0].set_value("confirm")
        app.button[2].click().run()
        self.assertIn("Qualified readiness only", app.warning[0].value)

        manual["findings"][2]["severity"] = "blocker"
        app.text_area[0].set_value(json.dumps(manual))
        app.button[1].click().run()
        self.assertIn("blocked by the evidence review", app.warning[0].value)

        app.button[0].click().run()
        app.radio[0].set_value("confirm")
        app.button[2].click().run()
        self.assertTrue(app.success)
        app.button[0].click().run()
        self.assertFalse(app.success)
        self.assertIsNone(app.radio[0].value)
        self.assertIn("pending analyst confirmation", app.warning[0].value)
        post.side_effect = requests.Timeout()
        app.button[0].click().run()
        self.assertFalse(app.success)
        self.assertIn("request failed", app.error[0].value)

        post.side_effect = reply
        app.button[0].click().run()
        app.radio[0].set_value("confirm")
        app.button[2].click().run()
        self.assertTrue(app.success)
        app.sidebar.number_input[0].set_value(26).run()
        self.assertFalse(app.success)
        self.assertIn("pending", app.warning[0].value)
        app.text_area[0].set_value(json.dumps(manual))
        app.button[1].click().run()
        self.assertIn("current evidence snapshot", app.error[0].value)
