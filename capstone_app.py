"""Streamlit entry point for the integrated FIN43900 capstone."""

from hashlib import sha256
from pathlib import Path

import pandas as pd
import streamlit as st

from capstone import (
    ALLOCATION_REVIEW_THRESHOLD, BASE, QQQ_RETURN_CUT,
    committee_decision, corporate_scenarios, portfolio_analysis,
)
from committee_review import (
    RejectedCompletion, ReviewError, evidence_snapshot, request_review, review_id, review_prompt,
    system_readiness, validate_review,
)
from project2_portfolio import GRID_UNITS, MINIMUM_BIL, TARGET_RETURN, TICKERS, load_monthly_returns

PRICES = Path(__file__).with_name("prices.csv")
CORPORATE_COLUMNS = {
    "year": "Fiscal year",
    "price_support_cash_receipt": "Support receipts",
    "cash_before_new_financing": "Cash before financing",
    "financing_required_before_new_borrowing": "Funding need before borrowing",
    "new_term_borrowing": "New term borrowing",
    "cash_before_revolver": "Cash before revolver",
    "net_revolver_draw": "Net revolver draw",
    "closing_cash_and_short_term_investments": "Closing liquidity",
    "cash_floor": "Cash floor",
    "cash_floor_shortfall": "Cash-floor shortfall",
}


def portfolio_row(label, result):
    if result is None:
        return {"Portfolio": label, "Mandate": "No feasible allocation"}
    return {
        "Portfolio": label,
        **{ticker: f"{weight:.0%}" for ticker, weight in zip(TICKERS, result["weights"])},
        "Gross return": f"{result['return']:.2%}",
        "Net return": f"{result['net_return']:.2%}",
        "Volatility": f"{result['volatility']:.2%}",
        "Mandate": " ".join(result["failures"]) or "Pass",
    }


def render_evidence_review(evidence, *, core_feasible, request_mp, mp_eligible):
    st.header("Committee evidence review")
    snapshot = review_id(evidence)
    review_changed = st.session_state.get("review_snapshot") != snapshot
    if review_changed:
        st.session_state.review_snapshot = snapshot
        st.session_state.review_result = (None, None, None)

    if st.button("Run Purdue evidence review"):
        review_changed = True
        try:
            with st.spinner("Reviewing current committee evidence…"):
                st.session_state.review_result = (request_review(evidence), "Purdue API", None)
        except ReviewError as error:
            st.session_state.review_result = (None, None, str(error))
            if isinstance(error, RejectedCompletion) and error.content is not None:
                st.session_state.rejected_purdue_review = (snapshot, str(error), error.content)

    with st.expander("Manual prompt and output"):
        st.caption("Copy the current prompt into GenAI Studio, then paste its JSON reply below.")
        st.code(review_prompt(evidence), language=None)
        with st.form("manual_review"):
            raw = st.text_area("Review JSON", key=f"review_json_{snapshot}")
            if st.form_submit_button("Validate manual review"):
                review_changed = True
                try:
                    st.session_state.review_result = (validate_review(raw, evidence), "Manual", None)
                except ReviewError as error:
                    st.session_state.review_result = (None, None, str(error))

    review, source, error = st.session_state.review_result
    if review_changed:
        for key in ("analyst_review", "analyst_choice", "analyst_notes"):
            st.session_state.pop(key, None)
    if error:
        st.error(error)
    rejected = st.session_state.get("rejected_purdue_review")
    if rejected is not None:
        rejected_snapshot, reason, content = rejected
        with st.expander("Latest rejected Purdue response"):
            st.text(reason)
            st.caption(f"Evidence snapshot · {rejected_snapshot}")
            st.code(content, language=None)
    if review:
        st.caption(f"Automated evidence validation passed · {source}")
        st.write(
            "Automated validation checks the response structure and cited values against the "
            "current evidence. The analyst evaluates whether the citations support the "
            "financial conclusions and whether any material limitations remain."
        )
        for finding in review["findings"]:
            topic = finding["topic"].replace("_", " ").capitalize()
            with st.expander(f"{topic} · {finding['severity']}"):
                st.text(finding["assessment"])
                st.json(finding["evidence"])

        st.subheader("Analyst confirmation")
        st.write(
            "Check which material assumptions are supported and assess funding needs and "
            "assumed term borrowing across FY2026–FY2030. Qualify the review if material "
            "limitations remain, or reject it if its conclusions cannot support readiness."
        )
        choices = {
            "confirm": "Confirm the conclusions and attest that no material limitations remain",
            "qualify": "Qualify the review",
            "reject": "Reject the review",
        }
        with st.form("analyst_confirmation"):
            choice = st.radio(
                "Analyst decision", list(choices), index=None,
                format_func=choices.__getitem__, key="analyst_choice",
            )
            notes = st.text_area("Rationale (required for qualification or rejection)", key="analyst_notes")
            if st.form_submit_button("Record analyst decision"):
                st.session_state.pop("analyst_review", None)
                if choice is None or (choice != "confirm" and not notes.strip()):
                    st.error("Select a decision and explain any qualification or rejection.")
                else:
                    st.session_state.analyst_review = (choice, notes.strip())
        recorded = st.session_state.get("analyst_review")
        if recorded:
            st.caption(f"Recorded analyst decision · {choices[recorded[0]]}")
            if recorded[1]:
                st.text(recorded[1])

    recorded = st.session_state.get("analyst_review")
    status = system_readiness(
        review, source, core_feasible=core_feasible, request_mp=request_mp,
        mp_eligible=mp_eligible, analyst_decision=recorded[0] if recorded else None,
    )
    if status == "System readiness approved.":
        st.success(status)
    else:
        st.warning(status)


def main():
    st.set_page_config(page_title="FIN43900 Investment Committee", layout="wide")
    st.title("Institutional investment committee")
    st.write(
        "Frozen classroom analysis for a hypothetical university endowment. ETF prices end in "
        "September 2026. The FY2026–FY2030 MP Materials forecast starts from December 31, 2025 "
        "balances and excludes later reported results."
    )
    try:
        price_data = PRICES.read_bytes()
        monthly = load_monthly_returns(price_data.decode("utf-8"))
        scenarios = corporate_scenarios()
    except (OSError, ValueError) as error:
        st.error(f"Capstone inputs unavailable. {error}")
        return

    with st.sidebar:
        st.header("Committee assumptions")
        scenario = st.selectbox("Corporate scenario governing MP eligibility", list(scenarios))
        request_mp = st.checkbox("Request MP satellite investment")
        window = st.selectbox("ETF estimation window", ("Full history", "Last 36 months"))
        cost = st.number_input("Incremental annual portfolio cost (bps)", min_value=0, value=25)
        buffer = st.number_input("Estimation buffer above net objective (bps)", min_value=0, value=50)
        minimum_bil = st.number_input(
            "Minimum BIL allocation (%)", 0, 100, int(MINIMUM_BIL * 100)
        )
        vol = st.slider("Stress volatility multiplier", 1.0, 3.0, 1.25, step=0.05)
        corr = st.slider("Stress correlation blend toward +1 (%)", 0, 100, 25)

    if window == "Last 36 months":
        monthly = monthly.tail(36)
    try:
        portfolio = portfolio_analysis(
            monthly, cost_bps=cost, buffer_bps=buffer, minimum_bil=minimum_bil / 100,
            volatility_multiplier=vol, correlation_blend=corr / 100,
        )
    except ValueError as error:
        st.error(f"Portfolio estimates unavailable. {error}")
        return

    selected = scenarios[scenario]
    shortfall = selected["maximum_cash_floor_shortfall"]
    decision = committee_decision(
        shortfall, request_mp=request_mp, core_feasible=portfolio["optimized"] is not None,
    )
    assumptions = {
        "governing_scenario": scenario,
        "mp_requested": request_mp,
        "estimation_window": window,
        "monthly_observations": len(monthly),
        "first_return_month": monthly.index[0].strftime("%Y-%m"),
        "last_return_month": monthly.index[-1].strftime("%Y-%m"),
        "price_csv_sha256": sha256(price_data).hexdigest(),
        "input_vintages": "Frozen Yahoo Finance adjusted-price extract through September 2026. "
        "Original download response and exact retrieval time are unavailable. MP opening balances "
        "are from December 31, 2025. Later corporate results are excluded.",
        "annual_spending_rate": 0.04,
        "annual_inflation_assumption": 0.03,
        "annual_cost_bps": cost,
        "return_buffer_bps": buffer,
        "net_return_hurdle": TARGET_RETURN + buffer / 10_000,
        "minimum_bil_weight": minimum_bil / 100,
        "weight_grid_step": 1 / GRID_UNITS,
        "volatility_multiplier": vol,
        "correlation_blend": corr / 100,
        "return_method": "Annualized historical arithmetic mean of monthly adjusted-price returns.",
        "stress_scope": "Volatility and correlation shocks hold expected returns fixed.",
        "qqq_annual_return_cut": QQQ_RETURN_CUT,
        "allocation_review_threshold": ALLOCATION_REVIEW_THRESHOLD,
        "review_frequency": "Quarterly and after material input changes.",
        "revolver_maturity": "August 25, 2030. Year-end availability assumes continued financing.",
        "term_refinancing": "Existing term maturities are assumed rolled over with no net principal "
        "repayment. Incremental base-case borrowing is hypothetical.",
        "support_treatment": "Same-year support receipts. Quarterly settlement, upside sharing "
        "and incremental tax effects are omitted.",
        "liquidity_scope": "Year-end cash floors and modeled financing capacity; no intrayear test.",
    }
    st.header("Deterministic committee decision")
    st.write(decision["core_action"])
    eligibility = "Eligible for due diligence" if decision["mp_eligible"] else "Blocked by funding breach"
    st.write(f"**MP eligibility · {eligibility}**")
    st.write(decision["mp_action"])
    st.caption(f"{scenario} governs the MP decision. Maximum cash-floor shortfall is ${shortfall:,.2f} million.")
    base_final = scenarios[BASE]["annual"][-1]
    st.write(
        f"The base case reaches the ${base_final['cash_floor']:,.0f} million classroom cash floor "
        f"in FY2030 using ${base_final['new_term_borrowing']:,.0f} million in assumed incremental "
        f"term borrowing and a ${base_final['net_revolver_draw']:,.2f} million revolver draw. "
        "It assumes existing term debt rolls over. The disclosed revolver matures August 25, "
        "2030, before fiscal year-end."
    )
    st.write(
        "Before advancing MP beyond the classroom funding screen, verify current balances, "
        "debt rollover and replacement or extended revolving capacity, covenant headroom, "
        "and intrayear cash needs. Verify support eligibility and collection timing if the "
        "case relies on those receipts."
    )

    st.header("MP Materials liquidity through FY2030")
    st.caption("Cash and financing figures are in USD millions. Negative net revolver draws are repayments.")
    st.dataframe(pd.DataFrame([
        {
            "Scenario": label,
            "Maximum cash-floor shortfall": round(result["maximum_cash_floor_shortfall"], 2),
            "First breach": f"FY{result['first_breach_year']}" if result["first_breach_year"] else "None",
        }
        for label, result in scenarios.items()
    ]), hide_index=True)
    for label, result in scenarios.items():
        with st.expander(label, expanded=label == scenario):
            annual = pd.DataFrame(result["annual"])
            st.dataframe(
                annual[list(CORPORATE_COLUMNS)].rename(columns=CORPORATE_COLUMNS).round(2),
                hide_index=True,
            )
    with st.expander("Scenario and government support assumptions"):
        st.write(
            f"{BASE} uses Project 1 financing and operating inputs with price support off. "
            "Both downside cases use $45/kg realized NdPr, 12.1% pre-DD&A gross margin, "
            "$600 million FY2026 capex, zero incremental FY2030 term borrowing, "
            "and a $100 million revolver ceiling."
        )
        st.write(
            "The supported downside uses a $90/kg benchmark, a $110/kg floor, and 50% of annual "
            "NdPr sales volume as an eligibility proxy. The model adds same-year support receipts "
            "to cash flow and makes a matching direct increase in common equity. It excludes "
            "support from operating revenue and taxable income and omits incremental tax effects, "
            "quarterly settlement timing, and upside sharing."
        )

    st.header("Four-ETF core")
    st.caption(
        f"{len(monthly)} monthly price returns from {monthly.index[0]:%b %Y} "
        f"through {monthly.index[-1]:%b %Y}. MP remains outside the core."
    )
    st.write(
        "The hypothetical endowment uses 4% annual spending and 3% inflation to set an "
        "approximate 7% nominal net return objective. The default 10% BIL reserve provides "
        "a source of near-term spending liquidity. VT supplies global equity exposure, "
        "QQQ tilts toward Nasdaq-100 companies that can overlap with VT, and IEF adds "
        "intermediate Treasury duration."
    )
    st.write(
        f"Long-only VT, BIL, QQQ, and IEF weights total 100% with at least {minimum_bil}% BIL. "
        f"The minimum modeled net annual return is {TARGET_RETURN + buffer / 10_000:.2%}, "
        f"including a {buffer} bps buffer above the {TARGET_RETURN:.0%} objective. "
        f"Net return deducts {cost} bps in incremental annual costs. The optimizer minimizes annualized "
        f"volatility on a {1 / GRID_UNITS:.0%} weight grid."
    )
    st.dataframe(pd.DataFrame([
        *(portfolio_row(label, result) for label, result in portfolio["benchmarks"].items()),
        portfolio_row("Lowest-volatility feasible mix", portfolio["optimized"]),
    ]), hide_index=True)

    st.header("Illustrative QQQ return downside")
    downside = portfolio["return_downside"]
    st.caption(
        f"QQQ's annual return assumption falls by {QQQ_RETURN_CUT * 100:g} percentage points, "
        f"from {downside['historical_qqq_return']:.2%} to {downside['stressed_qqq_return']:.2%}. "
        "The other return assumptions, covariance, costs, buffer, and reserve floor stay fixed."
    )
    fixed, reoptimized = downside["fixed"], downside["optimized"]
    st.dataframe(pd.DataFrame([
        portfolio_row("Original core at fixed weights", fixed)
        if fixed is not None else {
            "Portfolio": "Original core at fixed weights", "Mandate": "No feasible original core"
        },
        portfolio_row("Reoptimized under QQQ downside", reoptimized),
    ]), hide_index=True)
    if fixed is not None and reoptimized is not None:
        changes = [abs(new - old) for new, old in zip(reoptimized["weights"], fixed["weights"])]
        largest_change = max(changes)
        tickers = ", ".join(
            ticker for ticker, change in zip(TICKERS, changes)
            if abs(change - largest_change) < 1e-9
        )
        st.write(
            f"Largest absolute change from the original core is "
            f"{largest_change * 100:g} percentage points ({tickers})."
        )
        if largest_change + 1e-9 >= ALLOCATION_REVIEW_THRESHOLD:
            st.info("Allocation-change review threshold reached.")
    st.write(
        "Review quarterly and after material input changes. Bring any ETF weight change of "
        f"{ALLOCATION_REVIEW_THRESHOLD * 100:g} percentage points or more versus the pilot "
        "reference to committee review. Escalate a return-objective or reserve breach immediately "
        "and defer implementation when the agreed downside has no feasible allocation."
    )
    st.header("ETF risk stresses")
    st.caption(
        f"The volatility stress multiplies each ETF's annualized volatility by {vol:g}. "
        f"The correlation stress moves each pairwise correlation {corr}% of the way toward +1. "
        "The combined case applies both shocks. Expected returns and mandate inputs stay fixed. "
        "Each case shows the original core weights and the reoptimized weights."
    )
    if portfolio["optimized"] is None:
        st.info("Risk stress allocations are unavailable because the core mandate is infeasible.")
    else:
        st.dataframe(pd.DataFrame([
            portfolio_row(f"{label} · {allocation}", result)
            for label, results in portfolio["stresses"].items()
            for allocation, result in (
                ("Fixed weights", results["fixed"]), ("Reoptimized", results["optimized"]),
            )
        ]), hide_index=True)

    render_evidence_review(
        evidence_snapshot(scenarios, portfolio, decision, assumptions),
        core_feasible=portfolio["optimized"] is not None,
        request_mp=request_mp,
        mp_eligible=decision["mp_eligible"],
    )


if __name__ == "__main__":
    main()
