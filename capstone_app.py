"""Streamlit entry point for the integrated FIN43900 capstone."""

from pathlib import Path

import pandas as pd
import streamlit as st

from capstone import BASE, committee_decision, corporate_scenarios, portfolio_analysis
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


def main():
    st.set_page_config(page_title="FIN43900 Investment Committee", layout="wide")
    st.title("Institutional investment committee")
    st.write(
        "A hypothetical university endowment committee reviews a diversified four-ETF core "
        "and a potential MP Materials satellite investment. The MP funding gate covers FY2026–FY2030."
    )
    try:
        monthly = load_monthly_returns(PRICES.read_text(encoding="utf-8"))
        scenarios = corporate_scenarios()
    except (OSError, ValueError) as error:
        st.error(f"Capstone inputs unavailable. {error}")
        return

    with st.sidebar:
        st.header("Committee assumptions")
        scenario = st.selectbox("Corporate scenario governing MP eligibility", list(scenarios))
        request_mp = st.checkbox("Request MP satellite investment")
        window = st.selectbox("ETF estimation window", ("Full history", "Last 36 months"))
        cost = st.number_input("Annual portfolio cost (bps)", min_value=0, value=25)
        buffer = st.number_input("Forward-looking net return buffer (bps)", min_value=0, value=50)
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
    st.header("Committee decision")
    st.write(decision["core_action"])
    eligibility = "Eligible for due diligence" if decision["mp_eligible"] else "Blocked by funding breach"
    st.write(f"**MP eligibility · {eligibility}**")
    st.write(decision["mp_action"])
    st.caption(f"{scenario} governs the MP decision. Maximum cash-floor shortfall is ${shortfall:,.2f} million.")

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
        f"Long-only VT, BIL, QQQ, and IEF weights total 100% with at least {minimum_bil}% BIL. "
        f"The minimum modeled net annual return is {TARGET_RETURN + buffer / 10_000:.2%}, "
        f"including a {buffer} bps buffer above the {TARGET_RETURN:.0%} objective. "
        f"Net return deducts {cost} bps in annual costs. The optimizer minimizes annualized "
        f"volatility on a {1 / GRID_UNITS:.0%} weight grid."
    )
    st.dataframe(pd.DataFrame([
        *(portfolio_row(label, result) for label, result in portfolio["benchmarks"].items()),
        portfolio_row("Lowest-volatility feasible mix", portfolio["optimized"]),
    ]), hide_index=True)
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


if __name__ == "__main__":
    main()
