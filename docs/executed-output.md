# Capstone executed output

- Executed 2026-12-10 11:57:28 EST with Python 3.13.15.
- Git commit `3fa6fb03a6f647deab1c52f8acbed81d3cc97332`.
- Bundled `prices.csv` SHA-256 `36b8ac5e466fd752d58093b7f98c78d51c234b410a1d3b755c8dc74298e27c03`.
- The run called the local capstone models. No live Purdue GenAI Studio API call was made.

## ETF portfolio and stresses

The app defaults to full history, a 25 bp incremental annual cost, a 50 bp buffer above the 7.00% net objective, and a 10% minimum BIL allocation. The optimizer uses a 5 percentage-point weight grid. The mandate requires a 7.50% net return (7.75% gross). Returns are annualized arithmetic estimates and volatility is annualized. The alternate 36-month window uses the same settings.

The volatility stress multiplies asset volatility by 1.25. The correlation stress moves correlations 25% toward +1. The combined stress applies both. These three stresses hold return estimates fixed. The QQQ downside cuts its annual return assumption by 5 percentage points and holds covariance fixed.

### Full history (default)

59 monthly returns from 2021-11 through 2026-09. The QQQ downside changes its annual return assumption from 16.0396% to 11.0396%.

| Portfolio | VT | BIL | QQQ | IEF | Gross return | Net return | Volatility | Mandate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Equal weight | 25% | 25% | 25% | 25% | 7.2546% | 7.0046% | 9.9074% | Fail |
| Custom 60/40 policy | 40% | 10% | 20% | 30% | 7.4751% | 7.2251% | 11.3476% | Fail |
| Lowest-volatility feasible mix | 15% | 60% | 25% | 0% | 7.8619% | 7.6119% | 7.3165% | Pass |
| Volatility stress · fixed weights | 15% | 60% | 25% | 0% | 7.8619% | 7.6119% | 9.1457% | Pass |
| Volatility stress · reoptimized | 15% | 60% | 25% | 0% | 7.8619% | 7.6119% | 9.1457% | Pass |
| Correlation stress · fixed weights | 15% | 60% | 25% | 0% | 7.8619% | 7.6119% | 7.4255% | Pass |
| Correlation stress · reoptimized | 15% | 60% | 25% | 0% | 7.8619% | 7.6119% | 7.4255% | Pass |
| Combined stress · fixed weights | 15% | 60% | 25% | 0% | 7.8619% | 7.6119% | 9.2818% | Pass |
| Combined stress · reoptimized | 15% | 60% | 25% | 0% | 7.8619% | 7.6119% | 9.2818% | Pass |
| QQQ downside · fixed weights | 15% | 60% | 25% | 0% | 6.6119% | 6.3619% | 7.3165% | Fail |
| QQQ downside · reoptimized | 60% | 40% | 0% | 0% | 8.0931% | 7.8431% | 9.0068% | Pass |

The fixed-weight QQQ downside falls below the 7.50% hurdle. Reoptimization clears the hurdle and moves VT by 45 percentage points, reaching the 10-point committee review threshold.

### Last 36 months (alternate)

36 monthly returns from 2023-10 through 2026-09. The QQQ downside changes its annual return assumption from 26.3915% to 21.3915%.

| Portfolio | VT | BIL | QQQ | IEF | Gross return | Net return | Volatility | Mandate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Equal weight | 25% | 25% | 25% | 25% | 13.5186% | 13.2686% | 7.7627% | Pass |
| Custom 60/40 policy | 40% | 10% | 20% | 30% | 14.7346% | 14.4846% | 8.8787% | Pass |
| Lowest-volatility feasible mix | 15% | 80% | 5% | 0% | 7.8494% | 7.5994% | 2.5547% | Pass |
| Volatility stress · fixed weights | 15% | 80% | 5% | 0% | 7.8494% | 7.5994% | 3.1933% | Pass |
| Volatility stress · reoptimized | 15% | 80% | 5% | 0% | 7.8494% | 7.5994% | 3.1933% | Pass |
| Correlation stress · fixed weights | 15% | 80% | 5% | 0% | 7.8494% | 7.5994% | 2.6155% | Pass |
| Correlation stress · reoptimized | 15% | 80% | 5% | 0% | 7.8494% | 7.5994% | 2.6155% | Pass |
| Combined stress · fixed weights | 15% | 80% | 5% | 0% | 7.8494% | 7.5994% | 3.2693% | Pass |
| Combined stress · reoptimized | 15% | 80% | 5% | 0% | 7.8494% | 7.5994% | 3.2693% | Pass |
| QQQ downside · fixed weights | 15% | 80% | 5% | 0% | 7.5994% | 7.3494% | 2.5547% | Fail |
| QQQ downside · reoptimized | 25% | 75% | 0% | 0% | 8.3363% | 8.0863% | 2.9551% | Pass |

The fixed-weight QQQ downside falls below the 7.50% hurdle. Reoptimization clears the hurdle and moves VT by 10 percentage points, reaching the 10-point committee review threshold.

## MP Materials liquidity

Cash and financing figures are in USD millions. The FY2026–FY2030 forecast uses December 31, 2025 opening balances and a $25 million year-end cash floor. The Project 1 base governs the default MP screen.

| Scenario | Maximum cash-floor shortfall | First breach |
| --- | ---: | --- |
| Project 1 base | 0.000 | None |
| Downside without price support | 324.145 | FY2030 |
| Downside with price support | 146.383 | FY2030 |

### Project 1 base

| Fiscal year | Support receipts | Cash before financing | Funding need before borrowing | New term borrowing | Cash before revolver | Net revolver draw | Closing liquidity | Cash-floor shortfall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| FY2026 | 0.000 | 1140.595 | 0.000 | 0.000 | 1140.595 | 0.000 | 1140.595 | 0.000 |
| FY2027 | 0.000 | 769.774 | 0.000 | 0.000 | 769.774 | 0.000 | 769.774 | 0.000 |
| FY2028 | 0.000 | 401.130 | 0.000 | 0.000 | 401.130 | 0.000 | 401.130 | 0.000 |
| FY2029 | 0.000 | 34.559 | 0.000 | 0.000 | 34.559 | 0.000 | 34.559 | 0.000 |
| FY2030 | 0.000 | -330.046 | 355.046 | 300.000 | -30.046 | 55.046 | 25.000 | 0.000 |

### Downside without price support

| Fiscal year | Support receipts | Cash before financing | Funding need before borrowing | New term borrowing | Cash before revolver | Net revolver draw | Closing liquidity | Cash-floor shortfall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| FY2026 | 0.000 | 1107.012 | 0.000 | 0.000 | 1107.012 | 0.000 | 1107.012 | 0.000 |
| FY2027 | 0.000 | 730.563 | 0.000 | 0.000 | 730.563 | 0.000 | 730.563 | 0.000 |
| FY2028 | 0.000 | 354.584 | 0.000 | 0.000 | 354.584 | 0.000 | 354.584 | 0.000 |
| FY2029 | 0.000 | -21.029 | 46.029 | 0.000 | -21.029 | 46.029 | 25.000 | 0.000 |
| FY2030 | 0.000 | -353.116 | 378.116 | 0.000 | -353.116 | 53.971 | -299.145 | 324.145 |

### Downside with price support

| Fiscal year | Support receipts | Cash before financing | Funding need before borrowing | New term borrowing | Cash before revolver | Net revolver draw | Closing liquidity | Cash-floor shortfall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| FY2026 | 25.000 | 1132.012 | 0.000 | 0.000 | 1132.012 | 0.000 | 1132.012 | 0.000 |
| FY2027 | 30.000 | 785.563 | 0.000 | 0.000 | 785.563 | 0.000 | 785.563 | 0.000 |
| FY2028 | 35.000 | 444.584 | 0.000 | 0.000 | 444.584 | 0.000 | 444.584 | 0.000 |
| FY2029 | 40.000 | 108.971 | 0.000 | 0.000 | 108.971 | 0.000 | 108.971 | 0.000 |
| FY2030 | 45.000 | -221.383 | 246.383 | 0.000 | -221.383 | 100.000 | -121.383 | 146.383 |

### Base financing sensitivities

These runs retain the base operating inputs and existing term debt rollover assumption.

| Financing sensitivity | FY2030 net revolver draw | FY2030 closing liquidity | Maximum cash-floor shortfall | First breach |
| --- | ---: | ---: | ---: | --- |
| Zero incremental term borrowing | 235.000 | -95.046 | 120.046 | FY2030 |
| Zero incremental term borrowing and zero revolver ceiling | 0.000 | -330.046 | 355.046 | FY2030 |

## Deterministic committee recommendations

The default uses the full-history ETF window, the Project 1 base and no MP satellite request.

- Advance the four-ETF core to committee review.
- Keep MP off the agenda. It is eligible for due diligence.

| Governing scenario if MP is requested | MP eligible | Model recommendation |
| --- | --- | --- |
| Project 1 base | Yes | Advance MP to due diligence only. Purchase approval remains pending. |
| Downside without price support | No | Block the MP investment request. |
| Downside with price support | No | Block the MP investment request. |

## Execution command

Run from the repository root using the existing virtual environment. The command prints the raw model results. The tables display rates to four decimal places and cash amounts to three decimal places.

```sh
.venv/bin/python - <<'PY'
import json
from hashlib import sha256
from pathlib import Path

from capstone import BASE, committee_decision, corporate_scenarios, portfolio_analysis
from corporate.liquidity import analyze_liquidity
from project2_portfolio import MINIMUM_BIL, TICKERS, load_monthly_returns

prices = Path("prices.csv").read_bytes()
monthly = load_monthly_returns(prices.decode("utf-8"))
scenarios = corporate_scenarios()
windows = {}
for label, sample in (("Full history", monthly), ("Last 36 months", monthly.tail(36))):
    portfolio = portfolio_analysis(
        sample, cost_bps=25, buffer_bps=50, minimum_bil=MINIMUM_BIL,
        volatility_multiplier=1.25, correlation_blend=0.25,
    )
    windows[label] = {
        "months": len(sample),
        "first": sample.index[0].strftime("%Y-%m"),
        "last": sample.index[-1].strftime("%Y-%m"),
        "portfolio": portfolio,
    }
core_feasible = windows["Full history"]["portfolio"]["optimized"] is not None
print(json.dumps({
    "price_sha256": sha256(prices).hexdigest(),
    "tickers": TICKERS,
    "windows": windows,
    "scenarios": scenarios,
    "decision": committee_decision(
        scenarios[BASE]["maximum_cash_floor_shortfall"],
        request_mp=False, core_feasible=core_feasible,
    ),
    "if_mp_requested": {
        label: committee_decision(
            result["maximum_cash_floor_shortfall"],
            request_mp=True, core_feasible=core_feasible,
        )
        for label, result in scenarios.items()
    },
    "financing_sensitivities": {
        "Zero incremental term borrowing": analyze_liquidity(fy2030_borrowing=0),
        "Zero incremental term borrowing and zero revolver ceiling": analyze_liquidity(
            fy2030_borrowing=0, revolver_availability=0,
        ),
    },
}))
PY
```

## Analyst-reported live Purdue API execution

On December 10, 2026, the analyst ran the live Purdue GenAI Studio API review in the application. Automated evidence validation passed, and the analyst selected **Qualify the review**. The application displayed the following readiness status.

> Qualified readiness only. Committee follow-up required.

This record reflects the analyst’s report. Codex executed the local model run documented above.
