# FIN43900 Investment Committee Capstone

**AI-use disclosure:** I used ChatGPT and Codex to assist with application
development, debugging, financial analysis, validation and documentation. I used
Gemini for an independent comparison of financial recommendations and Purdue
GenAI Studio for the integrated committee evidence reviewer.

**Statement of ownership:** The analysis and final financial decisions are my
own. This system was developed for educational purposes and does not constitute
investment advice.

This frozen classroom analysis evaluates an ETF core for a hypothetical university
endowment and screens MP Materials for a possible satellite investment. The
analysis uses September 2026 ETF prices and FY2025 MP opening balances. It is
for educational use. A current investment forecast would require updated data
and assumptions.

## Capstone submission

- [Submission manifest](docs/submission-manifest.md)
- [Decision memo](docs/decision-memo.md)
- [Validation and AI-use record](docs/validation-and-ai-use.md)
- [Executed financial output](docs/executed-output.md)
- [Locked changed-input record](docs/locked-changed-input.md)
- [Launch-post draft](docs/launch-post.md)
- [Streamlit application](capstone_app.py)
- [Purdue GenAI Studio evidence reviewer](committee_review.py#L242)
- [Integrated financial system tests](test_capstone.py) and [AI reviewer tests](test_committee_review.py)

| Video | Corrected transcript |
| --- | --- |
| [Video 1 — How I Built It With AI](https://youtu.be/t8fooBfWgwM) | [Video 1 transcript](docs/video-1-transcript.txt) |
| [Video 2 — Technical Overview](https://youtu.be/FtutPsjbOZU) | [Video 2 transcript](docs/video-2-transcript.txt) |
| [Video 3 — Investment Committee Presentation](https://youtu.be/BsX4sgMZu0w) | [Video 3 transcript](docs/video-3-transcript.txt) |

## Reproduce the capstone

From a fresh clone, use Python 3.13 and keep the bundled `prices.csv` in the
repository root.

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
python -m unittest discover
python -m streamlit run capstone_app.py
```

On Windows PowerShell, use `py -3.13 -m venv .venv` and
`.\.venv\Scripts\Activate.ps1` in place of the first two commands. If
activation is unavailable, invoke `.\.venv\Scripts\python.exe` directly.

The deterministic capstone runs with the bundled data and requires no network
access after installation. The automated suite mocks Purdue and ALFRED requests
and requires no credentials. The requirements pin direct dependencies,
including `yfinance` for the optional data-generation script. Transitive
dependencies are resolved by pip.

## Endowment mandate

The classroom endowment assumes **4% annual spending** and **3% inflation**.
Their sum gives a **7% nominal net return objective** as a simple planning
approximation for supporting spending and preserving purchasing power. The
**10% BIL minimum** is an illustrative liquidity reserve. At the assumed
spending rate, it represents about two and a half years of scheduled
distributions on the same asset base, before other cash needs or market
effects. BIL is a traded ETF and has price and settlement risk.

The **25 basis points of incremental annual cost** are a placeholder for
portfolio-level implementation and administration costs. The model deducts
them from the adjusted-price return estimates and does not deduct fund
expense ratios a second time. The **50 basis point estimation buffer** is a
classroom allowance for forecast error with no statistical calibration.
The default hurdle is **7.50% net**, equivalent to **7.75% before the
incremental cost**. The optimizer applies that hurdle to annualized
arithmetic historical estimates.

| ETF | Role | Equal-weight benchmark | Custom 60/40 benchmark |
| --- | --- | ---: | ---: |
| VT | Broad global equity exposure | 25% | 40% |
| BIL | Short-term U.S. Treasury-bill exposure and spending reserve | 25% | 10% |
| QQQ | Nasdaq-100 tilt with greater concentration in large growth companies | 25% | 20% |
| IEF | Intermediate U.S. Treasury duration with sensitivity to interest rates | 25% | 30% |

QQQ overlaps with some of VT's largest U.S. holdings. Holding both
increases exposure to those companies. IEF adds duration exposure distinct
from BIL's reserve role. The four funds define the eligible universe, and the
optimizer can assign any fund a zero weight. It minimizes annualized volatility
on a 5 percentage-point grid using long-only weights that sum to 100%. It uses
monthly adjusted-price returns to estimate annualized arithmetic returns and
sample covariance. MP stays outside the ETF optimizer.

## Committee decision for the frozen inputs

**Advance the core for committee review of a monitored pilot. Keep MP off the
agenda by default.** The app advances a feasible core to review and defers
an infeasible one. A request for MP is screened against the selected corporate
case. A passing screen permits due diligence only.

| Window | Optimized VT / BIL / QQQ / IEF | Net return | Annualized volatility | Benchmark results at the 7.50% hurdle |
| --- | --- | ---: | ---: | --- |
| Full history, 59 monthly returns | 15 / 60 / 25 / 0% | 7.6119% | 7.32% | Equal weight 7.0046% and custom 60/40 7.2251%, both fail |
| Last 36 monthly returns | 15 / 80 / 5 / 0% | 7.5994% | 2.55% | Equal weight 13.2686% and custom 60/40 14.4846%, both pass |

### Illustrative QQQ return downside

Reduce QQQ's annual return assumption by **5 percentage points** in each
window. Keep the other returns, historical covariance, costs, buffer and
reserve floor fixed. This sensitivity illustrates how a lower forward return
assumption can change the decision. The separate volatility and correlation
stresses keep expected returns fixed.

| Window | QQQ assumption | Fixed weights, net return and status | Reoptimized VT / BIL / QQQ / IEF | Reoptimized net return | Largest absolute change |
| --- | --- | --- | --- | ---: | --- |
| Full history | 16.04% → 11.04% | 7.6119% → 6.3619%, fail | 60 / 40 / 0 / 0% | 7.8431% | 45 percentage points, VT |
| Last 36 months | 26.39% → 21.39% | 7.5994% → 7.3494%, fail | 25 / 75 / 0 / 0% | 8.0863% | 10 percentage points, VT |

Use the default full-history mix as the classroom pilot reference. Review
quarterly and after material changes in source data, return assumptions,
costs or liquidity needs. Compare each proposed allocation with the reference
and bring any ETF weight change of **10 percentage points or more** to committee
review before rebalancing. The two unstressed windows differ by 20 points in
BIL and QQQ. Both QQQ downside reoptimizations also reach the review threshold
relative to their respective original core weights. Escalate a breach of
the 7% net objective or 10% reserve immediately. A candidate must clear the
buffered hurdle to advance, and implementation is deferred if the agreed
downside has no feasible allocation.

### MP Materials funding screen

The model checks the maximum year-end shortfall against a **$25 million
classroom cash floor** over FY2026–FY2030. Any shortfall blocks an MP request
in the governing case. The default governing case is the Project 1 base.
It assumes $60/kg realized NdPr, 2,500–4,500 metric tons of annual NdPr sales,
a 14.1% pre-DD&A margin proxy, and capex of $550 million in FY2026 and
$206.897 million in each following year.

| Corporate case | Maximum cash-floor shortfall | First breach |
| --- | ---: | --- |
| Project 1 base, price support off | $0.00 million | None |
| Downside without price support | $324.14 million | FY2030 |
| Downside with price support | $146.38 million | FY2030 |

In FY2030 the base needs **$355.05 million** before new financing. Modeled
**$300 million of hypothetical incremental term borrowing** and a **$55.05
million revolver draw** leave exactly $25 million at year-end. With zero
incremental term borrowing and the modeled revolver intact, the same base
operating assumptions produce a **$120.05 million shortfall**. With neither
source, the shortfall is **$355.05 million**. These sensitivities retain
the model's assumption that existing maturities roll over with zero net
principal repayment.

The FY2025 filing reported $235 million of remaining borrowing capacity at
December 31, 2025 under a $275 million facility that matures **August 25,
2030**, before the year-end draw modeled here. Access depends on lender terms
and covenant compliance. The forecast uses assumed capacity through year-end,
opening-balance interest and an annual cash floor. Its $25 million floor
does not test contractual covenants or intrayear liquidity. Before advancing
MP beyond the classroom screen, verify current financials, rollover or
replacement funding, revolver extension or replacement, covenant headroom,
and intrayear funding needs. [MP Materials FY2025 Form 10-K, Note 10](https://www.sec.gov/Archives/edgar/data/1801368/000180136826000008/mp-20251231.htm)

Both downside cases assume $45/kg realized NdPr, a 12.1% pre-DD&A margin,
$600 million FY2026 capex, zero incremental FY2030 term borrowing, and a
$100 million revolver ceiling. The DoW price protection agreement provides a
$110/kg floor against a quarterly benchmark for designated NdPr. The
supported downside uses a hypothetical $90/kg benchmark and 50% of modeled
sales volume as an eligibility proxy. It puts same-year receipts into cash
flow with a matching classroom equity adjustment. It omits quarterly
settlement lags, upside sharing, taxes on support and other agreement-related
cash flows. Verify eligibility, collection timing and net cash receipts
before relying on support. In this scenario, support reduces the shortfall
and the request still fails the funding screen. [MP Materials FY2025 Form 10-K, Note 3](https://www.sec.gov/Archives/edgar/data/1801368/000180136826000008/mp-20251231.htm)

## Input vintages and source limits

| Input | Frozen basis and limitations |
| --- | --- |
| ETF prices | 60 monthly adjusted-price rows from October 2021 through September 2026, yielding 59 monthly returns. The recorded method uses Yahoo Finance via `yfinance` and selects the last available daily adjusted close for each calendar month. Row labels are calendar month-ends and may differ from trading dates. Project 2 records indicate the file existed by October 22, 2026, which is the likely retrieval date. The original provider response and exact retrieval time are unavailable. The extract has no certified historical availability timestamp or independent reconciliation to the original download. |
| MP opening liquidity | $1,830.286 million of cash, cash equivalents and short-term investments as of December 31, 2025, from the FY2025 Form 10-K. Subsequent actuals are outside the model. The November 5, 2026 release reported $1,337.911 million for September 30, 2026. The classroom balances are outdated for a current funding decision. |
| DGS10 | Historical Project 2 context only. The ALFRED September 30, 2026 release shows 5.26% for September 29. The capstone ETF and MP calculations do not use this observation. |

Sources for these inputs include the [archived Project 2 provenance record](docs/archive/project-2/validation-and-ai-use.md), [MP Materials FY2025 Form 10-K](https://www.sec.gov/Archives/edgar/data/1801368/000180136826000008/mp-20251231.htm), [MP Materials Q3 2026 results](https://www.sec.gov/Archives/edgar/data/1801368/000180136826000056/mpmcq32026er.htm), and [ALFRED September 30, 2026 H.15 release](https://alfred.stlouisfed.org/release?rd=2026-09-30&rid=18).

Verify the bundled file with `shasum -a 256 prices.csv` on macOS,
`sha256sum prices.csv` on Linux, or
`Get-FileHash prices.csv -Algorithm SHA256` in PowerShell.

```text
36b8ac5e466fd752d58093b7f98c78d51c234b410a1d3b755c8dc74298e27c03
```

The checksum identifies the bundled bytes. To explore data regeneration,
run `python /path/to/FIN43900-Capstone/get_prices.py` from a scratch directory
with the capstone environment active. The script requires network access and
writes `prices.csv` in its working directory. A later provider response may
differ. Use the bundled file for the results above. Yahoo Finance access and
data use are subject to Yahoo's terms. The `yfinance` project describes the
API as intended for personal use. Check the provider's terms before reuse or
redistribution. [yfinance source and usage notice](https://pypi.org/project/yfinance/)

## Purdue GenAI Studio evidence review

For optional live review, create a key under **Settings → Account → API Keys**
and choose a model ID available to your account from the authenticated
`GET https://genai.rcac.purdue.edu/api/models` endpoint. Set `GENAI_API_KEY`
and `GENAI_MODEL` in the shell that launches Streamlit. The
[environment example](.env.example) contains empty placeholders. If you store
the variables in a local `.env`, load it into the shell before launching.
Keep the key out of source files, screenshots, and copied review evidence.
The repository ignores local `.env` files and root Streamlit secrets.
[Purdue GenAI Studio API documentation](https://docs.rcac.purdue.edu/services/genai/api/)

**Run Purdue evidence review** sends the current model assumptions, results
and decisions to Purdue. The app validates the review snapshot, required
topics, evidence references, types and numeric values. The analyst checks
whether the cited evidence supports the findings and records confirmation,
qualification or rejection. Changes to the evidence or resubmission clear
the analyst decision. The current session can display the latest rejected
completion with the configured key redacted.

If the service is unavailable, use **Manual prompt and output** to run the
prompt in GenAI Studio and validate the returned JSON in the app. Manual
review can support qualified readiness. Unqualified system readiness requires
a validated Purdue API review with clear findings, explicit analyst
confirmation, a feasible core and an eligible MP scenario if MP was requested.
The investment decision is governed by the deterministic committee screen
and the documented follow-up conditions.

## Historical Project 2 evidence

The standalone Project 2 application and tests are retained. Its
[archived submission documents](docs/archive/project-2/README.md) include
the earlier committee memo, manifest, transcripts, and original locked
changed-input record. They document the earlier assignment and its own
assumptions. The QQQ scenario above is an illustrative capstone sensitivity.
