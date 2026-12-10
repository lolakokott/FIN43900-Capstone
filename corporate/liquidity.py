"""FY2026–FY2030 classroom liquidity scenarios for MP Materials."""

from collections.abc import Mapping
from math import isfinite

from . import project1_model as model


PROJECT1_NDPR_PRICE_PER_KG = 60.0  # Hard-coded inside the imported revenue calculation.
DOW_PRICE_FLOOR_PER_KG = 110.0
ILLUSTRATIVE_BENCHMARK_PRICE_PER_KG = 60.0


def _number(name, value, upper=None):
    try:
        valid = (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and isfinite(value)
            and value >= 0
            and (upper is None or value <= upper)
        )
    except OverflowError:
        valid = False
    if not valid:
        bounds = "nonnegative" if upper is None else f"between 0 and {upper}"
        raise ValueError(f"{name} must be a finite number {bounds}.")
    return float(value)


def _annual_values(name, override, defaults, upper=None):
    if override is None:
        return defaults
    if isinstance(override, Mapping):
        if any(type(year) is not int or year not in defaults for year in override):
            raise ValueError(f"{name} keys must be integer forecast years (2026–2030).")
        return defaults | {
            year: _number(f"{name}[{year}]", value, upper)
            for year, value in override.items()
        }
    value = _number(name, override, upper)
    return dict.fromkeys(defaults, value)


def analyze_liquidity(
    *,
    ndpr_price_per_kg=None,
    benchmark_price_per_kg=None,
    eligible_volume_fraction=None,
    support_available=False,
    gross_margin=None,
    capex=None,
    fy2030_borrowing=None,
    revolver_availability=None,
):
    """Return annual cash and financing needs and the post-financing breach summary.

    Realized and benchmark prices (USD/kg), eligible volume fraction, gross
    margin, and capex accept a scalar or a mapping of fiscal years to overrides.
    Support is off by default. When enabled, the illustrative defaults are a
    $60/kg benchmark and 100% eligibility. Receipts are collected in the modeled
    year. Cash and financing amounts are in USD millions.
    """
    if type(support_available) is not bool:
        raise ValueError("support_available must be a boolean.")
    inputs = model.fresh_base_inputs()
    annual = inputs["annual"]
    prices = _annual_values(
        "ndpr_price_per_kg", ndpr_price_per_kg,
        dict.fromkeys(annual, PROJECT1_NDPR_PRICE_PER_KG),
    )
    benchmarks = _annual_values(
        "benchmark_price_per_kg", benchmark_price_per_kg,
        dict.fromkeys(annual, ILLUSTRATIVE_BENCHMARK_PRICE_PER_KG),
    )
    eligible_fractions = _annual_values(
        "eligible_volume_fraction", eligible_volume_fraction,
        dict.fromkeys(annual, 1.0), upper=1,
    )
    margins = _annual_values(
        "gross_margin", gross_margin,
        {year: settings["GROSS_MARGIN"] for year, settings in annual.items()}, upper=1,
    )
    spending = _annual_values(
        "capex", capex, {year: settings["CAPEX"] for year, settings in annual.items()},
    )
    if fy2030_borrowing is not None:
        annual[2030]["NEW_DEBT"] = _number("fy2030_borrowing", fy2030_borrowing)
    if revolver_availability is not None:
        ceiling = _number("revolver_availability", revolver_availability)
        for settings in annual.values():
            settings["REVOLVER_LIMIT"] = ceiling

    volumes = {year: settings["NDPR_SALES_VOLUME"] for year, settings in annual.items()}
    receipts = dict.fromkeys(annual, 0.0)
    for year, settings in annual.items():
        if support_available:
            receipts[year] = (
                max(0.0, DOW_PRICE_FLOOR_PER_KG - benchmarks[year])
                * eligible_fractions[year] * volumes[year] / 1000
            )
        settings["PRICE_SUPPORT_CASH_RECEIPT"] = receipts[year]
        # The imported engine uses volume exclusively in the fixed-price
        # revenue term. Pass a revenue-equivalent quantity to that calculation
        # and report the original physical volume in the liquidity results.
        settings["NDPR_SALES_VOLUME"] = volumes[year] * (
            prices[year] / PROJECT1_NDPR_PRICE_PER_KG
        )
        settings["GROSS_MARGIN"] = margins[year]
        settings["CAPEX"] = spending[year]

    rows = []
    for forecast in model.project(inputs):
        year = forecast["year"]
        if not all(isfinite(value) for value in forecast.values()):
            raise ValueError(f"FY{year} inputs produce a nonfinite forecast.")
        if abs(forecast["balance_gap"]) > model.TOLERANCE:
            raise ValueError(f"FY{year} balance sheet does not reconcile.")

        # FCFE includes support receipts and new term borrowing and precedes
        # the buyback and revolver. Expose funding needs before and after borrowing.
        cash_flow_before_new_financing = (
            forecast["fcfe"] - forecast["buyback"] - forecast["new_debt"]
        )
        cash_before_new_financing = forecast["opening_cash"] + cash_flow_before_new_financing
        cash_before_revolver = cash_before_new_financing + forecast["new_debt"]
        floor = forecast["minimum_cash"]
        shortfall = -forecast["cash_headroom"] if not forecast["cash_ok"] else 0.0
        rows.append({
            "year": year,
            "ndpr_price_per_kg": prices[year],
            "ndpr_volume_metric_tons": volumes[year],
            "benchmark_price_per_kg": benchmarks[year],
            "eligible_volume_fraction": eligible_fractions[year],
            "support_available": support_available,
            "price_support_cash_receipt": receipts[year],
            "revenue": forecast["revenue"],
            "pre_dda_gross_margin": margins[year],
            "capex": spending[year],
            "opening_cash_and_short_term_investments": forecast["opening_cash"],
            "cash_flow_before_new_financing": cash_flow_before_new_financing,
            "cash_before_new_financing": cash_before_new_financing,
            "financing_required_before_new_borrowing": max(0.0, floor - cash_before_new_financing),
            "new_term_borrowing": forecast["new_debt"],
            "cash_before_revolver": cash_before_revolver,
            "financing_required_before_revolver": max(0.0, floor - cash_before_revolver),
            "net_revolver_draw": forecast["change_revolver"],
            "closing_revolver_balance": forecast["revolver"],
            "revolver_balance_ceiling": forecast["revolver_limit"],
            "remaining_revolver_capacity": forecast["revolver_limit"] - forecast["revolver"],
            "closing_cash_and_short_term_investments": forecast["cash"],
            "cash_floor": floor,
            "cash_floor_shortfall": shortfall,
        })

    return {
        "annual": rows,
        "maximum_cash_floor_shortfall": max(row["cash_floor_shortfall"] for row in rows),
        "first_breach_year": next((row["year"] for row in rows if row["cash_floor_shortfall"] > 0), None),
    }
