"""FY2026–FY2030 classroom liquidity scenarios for MP Materials."""

from collections.abc import Mapping
from math import isfinite

from . import project1_model as model


PROJECT1_NDPR_PRICE_PER_KG = 60.0  # Hard-coded inside the imported revenue calculation.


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
    gross_margin=None,
    capex=None,
    fy2030_borrowing=None,
    revolver_availability=None,
):
    """Return annual cash and financing needs and the post-financing breach summary.

    Price (USD/kg), pre-DD&A gross margin (fraction), and capex accept a scalar
    or a mapping of fiscal years to overrides. Omitted years use Project 1
    defaults. Borrowing and the constant revolver balance ceiling are scalars.
    Cash and financing amounts are in USD millions.
    """
    inputs = model.fresh_base_inputs()
    annual = inputs["annual"]
    prices = _annual_values(
        "ndpr_price_per_kg", ndpr_price_per_kg,
        dict.fromkeys(annual, PROJECT1_NDPR_PRICE_PER_KG),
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
    for year, settings in annual.items():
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

        # Project 1 FCFE includes new term borrowing and precedes the buyback
        # and revolver. Expose funding needs before and after the new borrowing.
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
