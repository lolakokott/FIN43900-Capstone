# FIN43900 Project 2

**AI use disclosure.** I used OpenAI ChatGPT and Codex to support application development, debugging, financial validation, and documentation. I reviewed the financial outputs, evaluated the model's limitations, and made the final investment recommendation independently.

**Educational use only.** This application and its analysis were developed for educational purposes and do not constitute investment advice.

## Portfolio mandate

The app searches for the lowest annualized volatility among long-only portfolios with weights totaling 100%, an estimated annual return of at least 7%, and a BIL reserve of at least 10%.

| Ticker | Exposure | Equal-weight baseline | Custom 60/40 policy baseline |
| --- | --- | ---: | ---: |
| VT | Global stocks | 25% | 40% |
| BIL | Short-term U.S. Treasury bills and the mandate reserve | 25% | 10% |
| QQQ | Nasdaq-100 stocks | 25% | 20% |
| IEF | Intermediate-term U.S. Treasury bonds | 25% | 30% |

The policy baseline holds 60% in stocks and 40% in Treasury bills and bonds. The app checks both baselines against the same mandate and searches allocations in 5-percentage-point increments. It reports the feasible grid allocation with the lowest estimated volatility or shows that no grid allocation meets the mandate. A finer grid or continuous optimizer could find different weights or lower volatility.

The app compares the full available return history with the last 36 monthly returns when enough prices are available. For each window, it estimates annual returns as 12 times the arithmetic mean monthly return and derives annualized covariance from monthly sample volatilities and correlations. Portfolio volatility is the square root of the weighted covariance calculation. These estimates depend on the chosen historical window. Future returns, volatilities, and correlations may differ, and the 7% threshold is a model constraint.

## Run from a fresh clone

Open a terminal in the cloned repository root. Use Python 3.13, the version family used to verify the dependency pins. Keep `prices.csv` alongside `project2_app.py` and the imported modules.

Create and activate a virtual environment on macOS or Linux.

```bash
python3.13 -m venv .venv
source .venv/bin/activate
```

On Windows PowerShell, use these commands instead.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the pinned dependencies and launch the app from the repository root.

```bash
python -m pip install -r requirements.txt
python -m streamlit run project2_app.py
```

## ETF prices and the DGS10 vintage

The app uses the bundled `prices.csv` by default. It contains 60 monthly adjusted-price rows from October 2021 through September 2026, producing 59 monthly returns. The sidebar also accepts a CSV with a `Date` column in `YYYY-MM-DD` format and columns for `VT`, `BIL`, `QQQ`, and `IEF`. Use finite, positive prices and one row per consecutive month in chronological order. The app requires at least three price rows to estimate risk and 37 rows for the 36-month comparison.

The bundled price dataset was generated using get_prices.py, which downloads Yahoo Finance adjusted closing prices through yfinance and selects the last available daily observation for each calendar month.

ETF estimates use the dates present in the bundled or uploaded CSV. The row dates identify price observations, and the CSV provides no record of when those prices first became available. Changing the DGS10 decision date leaves the ETF estimation windows unchanged.

The DGS10 panel requests the ALFRED vintage for the selected decision date, which defaults to September 30, 2026. It displays the latest measured yield on or before that date within the requested vintage, along with the observation date. The data card identifies the Federal Reserve Board's H.15 series, its units of percent per annum without seasonal adjustment, and its business-day frequency. Observations are generally published the following business day. The archive has daily resolution, release timing can vary, and later vintages may incorporate revisions.

The DGS10 panel requires internet access to ALFRED and uses a public CSV endpoint without an API key. The app reports an unavailable vintage or failed download and continues to show ETF results when valid prices are available. DGS10 provides interest-rate context for a hypothetical IEF scenario. ETF estimates and weights are calculated independently of the yield. [FRED DGS10 series](https://fred.stlouisfed.org/series/DGS10) · [ALFRED DGS10 archive](https://alfred.stlouisfed.org/series?seid=DGS10)

## Portfolio Stress Testing

The application supports sensitivity testing across expected returns, estimation windows, hypothetical annual portfolio costs, and minimum BIL reserve requirements.

Users can override individual ETF annual return assumptions, enter an annual portfolio cost in basis points, and adjust the minimum required BIL allocation. The application evaluates the original optimized portfolio under the stressed assumptions and then searches for a new feasible allocation using the existing 5% weight grid.

Annual costs are deducted from gross expected returns, and mandate compliance is assessed using net expected returns. The optimizer enforces both the 7% net return objective and the stressed BIL reserve requirement.

The application evaluates the full historical window and the last 36 months separately. If no allocation satisfies the stressed mandate, it reports INFEASIBLE rather than presenting a noncompliant portfolio as acceptable.

Return-only changes preserve the historical covariance matrix within each window. Consequently, fixed-weight volatility remains unchanged under return-only stress, although reoptimized volatility can change when portfolio weights change.

The DGS10 point-in-time signal provides interest-rate context but is not directly used to forecast ETF returns.

These stress scenarios are hypothetical sensitivity tests rather than predictions of future market performance.

## Tests

Run the existing tests from the repository root with the virtual environment active.

```bash
python -m unittest discover -p "test_project2_*.py"
```

The portfolio tests cover CSV validation, correlations, mandate checks, and grid optimization. The stress tests cover fixed weights, reoptimization, infeasibility, and the Streamlit form. The DGS10 tests cover vintage selection, date filtering, missing observations, and the app's response to a failed download. They mock the ALFRED request.

## Investment Decision and Supporting Evidence

**Committee recommendation: PILOT, not immediate adoption.**

The optimized portfolio meets the mandate under historical estimates, but allocation changes across estimation windows and return assumptions support a monitored pilot rather than unconditional adoption.

- [Executed application output](docs/executed-output.md)
- [Investment committee decision memo](docs/decision-memo.md)
- [Validation and AI-use documentation](docs/validation-and-ai-use.md)
- [Locked Changed-Input Record](docs/locked-changed-input.md)

The decision is conditional on continued mandate compliance, reliable data, and an agreed tolerance for allocation changes. The project is an educational demonstration, not investment advice.

## Integrated capstone committee app

Run from the repository root with the dependencies in `requirements.txt`.

```sh
streamlit run capstone_app.py
python -m unittest discover
```

A hypothetical university endowment committee reviews a four-ETF core and a
potential MP Materials satellite through FY2030. The app shows the Project 1
base, downside, and supported downside liquidity scenarios. The base governs
the decision by default. The committee can select another governing case and
submit a hypothetical MP request. The maximum year-end cash-floor shortfall
after modeled financing feeds the MP funding gate. Any breach blocks an MP
request, even when the ETF core is feasible. A zero shortfall makes MP eligible
for further due diligence. Purchase approval would require a separate decision.
The core decision advances a feasible mix to committee review or defers an
infeasible mandate.

The core uses Project 2's VT, BIL, QQQ, and IEF universe and preserves the
equal-weight and custom 60/40 policy benchmarks. MP stays outside the optimizer.
Select the full bundled price history or the last 36 monthly returns. The
committee assumes 25 bps of annual portfolio cost and a 50 bps forward-looking
margin of safety above its 7% net return objective by default. The buffer raises
the hurdle applied to historical arithmetic estimates. The estimates and
buffer are planning inputs for the hypothetical committee. The optimizer
minimizes annualized volatility on the original 5% grid subject to long-only
weights totaling 100%, a configurable BIL floor defaulting to 10%, and the
buffered net return hurdle.

The volatility stress scales each ETF's annualized volatility by the selected
multiplier (1.25× by default). The correlation stress blends the historical
correlation matrix toward an all-ones matrix (25% by default), preserving a
positive semidefinite matrix. The combined stress applies both changes. Each
stress compares the original optimized allocation held fixed with a new
minimum-volatility allocation under the same return and reserve constraints.

### Purdue GenAI Studio evidence review

Create an API key in GenAI Studio under **Settings → Account → API Keys**.
Use a model ID available to your account, as listed by the authenticated
`GET https://genai.rcac.purdue.edu/api/models` endpoint. Set these variables
in the environment that launches Streamlit. [.env.example](.env.example) is
empty by design. If you keep local exports in a private `.env`, load it into
your shell before launch. Streamlit does not load it automatically.
[Purdue GenAI Studio API documentation](https://docs.rcac.purdue.edu/services/genai/api/)

```sh
export GENAI_API_KEY='<your Purdue API key>'
export GENAI_MODEL='<your available model ID>'
python -m streamlit run capstone_app.py
```

Click **Run Purdue evidence review** to send the current assumptions, corporate
liquidity results, ETF benchmarks and stresses, and deterministic decisions
to Purdue. The reviewer assesses contradictions, unsupported assumptions,
corporate financing risks, and portfolio limitations. Every finding must cite
fields from the current run. The app checks the snapshot ID, required topics,
references, types, and exact numerical values. Quantitative claims belong in
the citation fields. The validator checks those fields against Python outputs.
The analyst checks whether those citations support the financial conclusions,
including which assumptions lack support and how funding needs and assumed
term borrowing change across FY2026–FY2030. Use **Record analyst decision** to
confirm the review when no material limitations remain, qualify it with a
rationale, or reject it with a rationale. The app keeps the decision in the
current session and clears it whenever the evidence changes or a review is
rerun or resubmitted.

If Purdue returns a rejected completion, open **Latest rejected Purdue
response** to inspect or copy its text for documentation. The panel includes
the validation error and evidence snapshot ID. It stays available for the
current Streamlit session, including after a successful retry, until another
rejected completion replaces it. The display redacts the configured API key
and limits the completion text to 30,000 characters. Request headers and the
provider response envelope are excluded. Copy any excerpt you need before
closing or reloading the session.

If the API is unavailable, open **Manual prompt and output**, copy the prompt
into GenAI Studio, and paste the raw JSON reply into the app. Click **Validate
manual review**. The same checks apply, and a valid manual review can support
qualified readiness. An unqualified system-readiness approval requires a
validated Purdue API review with all findings marked clear, explicit analyst
confirmation, a feasible core, and an eligible MP scenario if MP was requested.
A blocker or analyst rejection prevents approval. A caveat or analyst
qualification requires follow-up and caps readiness at qualified. System
readiness covers this capstone workflow. Investment
decisions remain governed by the deterministic committee checks above.

Run the full suite with `python -m unittest discover`. The evidence-review
tests mock the Purdue API and require no credentials.

## MP Materials corporate liquidity

Run the FY2026–FY2030 classroom forecast from the repository root.

```python
from corporate.liquidity import analyze_liquidity

base = analyze_liquidity()
stress = analyze_liquidity(
    ndpr_price_per_kg=45,
    gross_margin=0.121,
    capex={2026: 600},
    fy2030_borrowing=0,
    revolver_availability=100,
)
supported_stress = analyze_liquidity(
    ndpr_price_per_kg=45,
    benchmark_price_per_kg=90,
    eligible_volume_fraction=0.5,
    support_available=True,
    gross_margin=0.121,
    capex={2026: 600},
    fy2030_borrowing=0,
    revolver_availability=100,
)
```

NdPr price (USD/kg), pre-DD&A gross margin (a fraction from 0 to 1),
and capex accept either a scalar for all years or a dictionary of fiscal-year
overrides. Unspecified years use the Project 1 assumptions. capex is a nonnegative
spending amount, and 0 is valid for a zero-spending scenario. The FY2030 borrowing
input is incremental term borrowing in that year. Revolver availability is a
constant ceiling on total outstanding revolver borrowings across the forecast.
Cash and financing amounts are in USD millions.

**Sourced historical inputs.** The FY2025 Form 10-K reports $1,166.011 million in
cash and cash equivalents and $664.275 million in short-term investments,
combined by Project 1 into $1,830.286 million of opening liquidity. The filing
also reports zero revolver borrowings and $235 million of remaining borrowing
capacity at December 31, 2025, under a $275 million facility that matures on
August 25, 2030. [MP Materials FY2025 Form 10-K, consolidated balance sheets and Note 10](https://www.sec.gov/Archives/edgar/data/1801368/000180136826000008/mp-20251231.htm)

**Classroom assumptions.** Project 1 uses $60/kg for NdPr, forecast NdPr volume
of 2,500–4,500 metric tons, separate other-product revenue, a 14.1% pre-DD&A
gross margin proxy, and capex of $550 million in FY2026 and $206.897 million
annually thereafter. Its default FY2030 term borrowing of $300 million is
hypothetical. The $25 million cash floor is a classroom buffer. Keeping the
historical $235 million capacity available through FY2030 is a scenario
assumption. The annual model uses opening-balance interest and assumes existing
term debt maturities are fully refinanced with zero net principal repayment.
Setting `fy2030_borrowing=0` removes the incremental borrowing while retaining
that rollover assumption. The model omits intrayear liquidity, refinancing
fees, repricing, and revolver maturity and covenant mechanics.

**Illustrative DoW price support.** The Price Protection Agreement uses a
$110/kg floor against the quarterly volume-weighted benchmark for designated
NdPr, from October 1, 2025 through December 31, 2035. The agreement provides
for quarterly payments and 30% upside sharing above the floor after the 10X
Facility reaches full production capacity. [MP Materials FY2025 Form 10-K, Note 3](https://www.sec.gov/Archives/edgar/data/1801368/000180136826000008/mp-20251231.htm)

The forecast uses `max(0, 110 - benchmark_price_per_kg) × eligible_volume_fraction
× NdPr sales volume in metric tons / 1,000` to estimate annual cash receipts in
USD millions. The annual benchmark and eligibility fraction accept scalars or
fiscal-year overrides and default to $60/kg and 100% eligibility. The benchmark
is independent of the realized commodity price. `support_available` is a
scenario-wide switch and defaults to `False`, preserving the Project 1 baseline.
Sales volume is an eligibility proxy for contract designations, which can also
include stockpiled production and affiliate sales.

The model assumes collection by the end of the fiscal year in which support is
earned, before the year-end revolver calculation. It omits quarterly settlement
lags, collection of the FY2025 support receivable, upside sharing, taxes on
support, and other agreement-related accounting and cash flows. Revenue is
NdPr sales volume times realized price, plus other-product revenue. The separate
`price_support_cash_receipt` is already included in
`cash_flow_before_new_financing` and flows through the cash and revolver balances.
The classroom balance sheet records a matching direct increase in common equity.
The receipt bypasses operating revenue and taxable income, so the liquidity
benefit excludes any incremental tax expense or cash tax payments on support.

The report returns opening and closing modeled cash and short-term investments,
cash before new financing and before revolver activity, financing required at
each of those stages to reach the cash floor, and actual modeled term borrowing
and net revolver activity. Negative net revolver draws are repayments. The
post-financing shortfall is measured at each fiscal year-end, with a numerical
tolerance for rounding. A negative closing balance represents an unfunded cash
deficit and carries into the next year's calculation. The summary reports the
largest annual shortfall and the first breach year, or `None` when the cash
floor holds throughout. The module calls the imported Project 1 projection
directly and uses its signed cash flows without any valuation calculations.

```bash
python -m unittest test_corporate_liquidity
```
