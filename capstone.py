"""Decision logic for the hypothetical institutional investment committee."""

import math

import numpy as np

from corporate.liquidity import analyze_liquidity
from project2_portfolio import (
    EQUAL_WEIGHTS,
    MINIMUM_BIL,
    POLICY_WEIGHTS,
    TARGET_RETURN,
    TICKERS,
    estimate_inputs,
    evaluate_portfolio,
    find_lowest_risk_mix,
    validate_correlations,
)

BASE = "Project 1 base"
DOWNSIDE = "Downside without price support"
SUPPORTED = "Downside with price support"
QQQ_RETURN_CUT = 0.05
ALLOCATION_REVIEW_THRESHOLD = 0.10


def corporate_scenarios():
    downside = dict(
        ndpr_price_per_kg=45,
        gross_margin=0.121,
        capex={2026: 600},
        fy2030_borrowing=0,
        revolver_availability=100,
    )
    return {
        BASE: analyze_liquidity(),
        DOWNSIDE: analyze_liquidity(**downside),
        SUPPORTED: analyze_liquidity(
            **downside, support_available=True,
            benchmark_price_per_kg=90, eligible_volume_fraction=0.5,
        ),
    }


def portfolio_analysis(
    monthly_returns, *, cost_bps, buffer_bps, minimum_bil=MINIMUM_BIL,
    volatility_multiplier, correlation_blend,
):
    """Evaluate benchmarks, the mandate mix, and fixed-weight and reoptimized stresses."""
    for name, value in (("Annual cost", cost_bps), ("Return buffer", buffer_bps)):
        if not math.isfinite(value) or value < 0:
            raise ValueError(f"{name} must be finite and nonnegative.")
    if not 0 <= minimum_bil <= 1:
        raise ValueError("The minimum BIL allocation must be between 0% and 100%.")
    if not math.isfinite(volatility_multiplier) or volatility_multiplier < 1:
        raise ValueError("The volatility multiplier must be finite and at least 1.")
    if not 0 <= correlation_blend <= 1:
        raise ValueError("The correlation blend must be between 0% and 100%.")

    returns, covariance = estimate_inputs(monthly_returns)
    mandate = dict(
        annual_cost=cost_bps / 10_000,
        target_return=TARGET_RETURN + buffer_bps / 10_000,
        minimum_bil=minimum_bil,
    )
    benchmarks = {
        "Equal weight": evaluate_portfolio(EQUAL_WEIGHTS, returns, covariance, **mandate),
        "Custom 60/40 policy": evaluate_portfolio(POLICY_WEIGHTS, returns, covariance, **mandate),
    }
    optimized = find_lowest_risk_mix(returns, covariance, **mandate)
    # Blending with the all-ones correlation matrix keeps the stress PSD.
    vols = np.sqrt(covariance.diagonal())
    correlations = validate_correlations(monthly_returns.corr().clip(-1, 1).to_numpy())
    stressed_correlations = validate_correlations(
        (1 - correlation_blend) * correlations + correlation_blend
    )
    correlation_covariance = stressed_correlations * np.outer(vols, vols)
    volatility_scale = volatility_multiplier ** 2
    stresses = {}
    for label, stressed_covariance in {
        "Volatility": covariance * volatility_scale,
        "Correlation": correlation_covariance,
        "Combined": correlation_covariance * volatility_scale,
    }.items():
        stresses[label] = {
            "fixed": (
                evaluate_portfolio(optimized["weights"], returns, stressed_covariance, **mandate)
                if optimized is not None else None
            ),
            "optimized": find_lowest_risk_mix(returns, stressed_covariance, **mandate),
        }
    downside_returns = returns.copy()
    qqq_index = TICKERS.index("QQQ")
    downside_returns[qqq_index] -= QQQ_RETURN_CUT
    return_downside = {
        "historical_qqq_return": float(returns[qqq_index]),
        "stressed_qqq_return": float(downside_returns[qqq_index]),
        "fixed": (
            evaluate_portfolio(optimized["weights"], downside_returns, covariance, **mandate)
            if optimized is not None else None
        ),
        "optimized": find_lowest_risk_mix(downside_returns, covariance, **mandate),
    }
    return {
        "benchmarks": benchmarks,
        "optimized": optimized,
        "stresses": stresses,
        "return_downside": return_downside,
    }


def committee_decision(maximum_cash_floor_shortfall, *, request_mp, core_feasible):
    """Apply the selected corporate scenario's funding gate to a satellite request."""
    if not math.isfinite(maximum_cash_floor_shortfall) or maximum_cash_floor_shortfall < 0:
        raise ValueError("Maximum cash-floor shortfall must be finite and nonnegative.")
    eligible = maximum_cash_floor_shortfall == 0
    if not eligible:
        mp_action = "Block the MP investment request." if request_mp else "Keep MP ineligible."
    elif request_mp:
        mp_action = "Advance MP to due diligence only. Purchase approval remains pending."
    else:
        mp_action = "Keep MP off the agenda. It is eligible for due diligence."
    core_action = (
        "Advance the four-ETF core to committee review." if core_feasible
        else "Defer the four-ETF core because the mandate is infeasible."
    )
    return {
        "mp_eligible": eligible,
        "core_action": core_action,
        "mp_action": mp_action,
    }
