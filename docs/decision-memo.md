# Capstone — Integrated Financial Analysis System

**Decision Memorandum**

**Prepared by:** Lola Kokott  
**Course:** FIN 43900 — AI in Finance  
**Date:** December 10, 2026  
**To:** Hypothetical University Endowment Investment Committee

**AI-use disclosure:** I used ChatGPT and Codex to assist with application development, debugging, financial analysis, validation and documentation. I used Gemini for an independent comparison of financial recommendations and Purdue GenAI Studio for the integrated committee evidence reviewer.

**Statement of ownership:** The analysis and final financial decisions are my own. This system was developed for educational purposes and does not constitute investment advice.

## 1. Executive Recommendation

My financial recommendation is to advance the ETF core portfolio to committee review for consideration of a monitored pilot while keeping MP Materials off the investment agenda.

The optimized ETF allocation satisfies the modeled return and liquidity requirements and exhibits lower annualized volatility than either benchmark. However, its narrow return cushion and sensitivity to changes in expected returns prevent me from recommending immediate capital deployment.

Although MP Materials satisfies the minimum cash requirement under the selected base scenario, this outcome depends on hypothetical financing and refinancing assumptions. Both downside scenarios produce substantial funding shortfalls, including the scenario incorporating government price support.

My separate system recommendation is **revise before institutional decision use**. I support qualified readiness for classroom decision support because the system produces reproducible financial results, integrates corporate and portfolio analysis, and incorporates safeguards against unreliable AI-generated conclusions. However, material limitations require further committee review.

## 2. Investment Mandate and Decision Framework

The system evaluates a hypothetical university endowment over an analytical horizon extending through FY2030. Its objective is to identify a portfolio that satisfies an annual net return objective and minimum liquidity requirement while minimizing estimated volatility.

| Policy parameter | Assumption |
|---|---:|
| Annual spending rate | 4.00% |
| Annual inflation | 3.00% |
| Annual net return objective | 7.00% |
| Minimum Treasury bill allocation | 10.00% |
| Incremental annual portfolio costs | 0.25% |
| Estimation buffer | 0.50% |
| Buffered net return hurdle | 7.50% |
| Required gross return | 7.75% |

The nominal return objective approximates the combination of annual spending and inflation, reflecting the endowment's goal of preserving purchasing power while meeting distribution needs. The minimum Treasury bill allocation represents approximately two and a half years of assumed annual spending, holding spending and asset values constant.

The incremental cost assumption represents portfolio-level implementation and administrative costs rather than fund expenses already reflected in historical adjusted-price returns. The estimation buffer provides an additional margin for uncertainty, although it is a policy assumption rather than a statistically calibrated confidence interval.

These parameters represent hypothetical classroom policy assumptions, not Purdue University's actual endowment policies.

The eligible ETF universe consists of VT for global equity exposure, BIL for short-term Treasury bill exposure, QQQ for additional growth-oriented equity exposure and IEF for intermediate-term Treasury exposure. QQQ overlaps with portions of VT's equity exposure, creating an additional concentration consideration.

## 3. Investment Management Analysis

The portfolio component builds on my Project 2 investment management application. It uses annualized historical arithmetic returns and covariance estimates derived from monthly adjusted-price returns.

The full estimation window includes 59 monthly return observations from November 2021 through September 2026. The optimizer evaluates allocations in five-percentage-point increments and selects the lowest-volatility feasible portfolio within the modeled search grid.

### Baseline Portfolio Results

| Asset | Optimized allocation |
|---|---:|
| VT | 15% |
| BIL | 60% |
| QQQ | 25% |
| IEF | 0% |
| Total | 100% |

| Portfolio | Gross return | Net return | Volatility | Buffered mandate |
|---|---:|---:|---:|---|
| Equal weight | 7.25% | 7.00% | 9.91% | Fail |
| Custom 60/40 policy | 7.48% | 7.23% | 11.35% | Fail |
| Optimized portfolio | 7.86% | 7.61% | 7.32% | Pass |

The optimized portfolio provides an estimated net annual return of 7.6119%, exceeding the buffered hurdle by approximately 11.19 basis points. Its annualized volatility of 7.3165% is lower than either benchmark.

However, the narrow return margin reduces my confidence in the portfolio's ability to satisfy the mandate under alternative economic conditions.

Although the investment universe contains four ETFs, the optimized portfolio holds only three. Its substantial Treasury bill allocation limits modeled volatility but introduces reinvestment risk if short-term interest rates decline.

### Sensitivity and Stress Analysis

| Scenario | Estimated net return | Annualized volatility |
|---|---:|---:|
| Baseline | 7.61% | 7.32% |
| Correlation stress | 7.61% | 7.43% |
| Volatility stress | 7.61% | 9.15% |
| Combined risk stress | 7.61% | 9.28% |
| QQQ return downside, fixed weights | 6.36% | 7.32% |
| QQQ return downside, reoptimized | 7.84% | 9.01% |

The covariance-based stresses increase estimated portfolio risk while holding expected returns constant. Consequently, continued return feasibility under these scenarios should not be interpreted as evidence that the portfolio is protected against economic losses.

Reducing the expected annual QQQ return by five percentage points decreases the original portfolio's estimated net return to 6.3619%, below both the buffered hurdle and the underlying return objective.

Reoptimization restores modeled feasibility by allocating 60% to VT and 40% to BIL. However, this requires a substantial change in investment exposure and increases estimated volatility.

Changing the estimation window to the most recent 36 months also materially affects the optimized allocation. BIL increases from 60% to 80%, while QQQ decreases from 25% to 5%.

These results demonstrate that mathematical feasibility does not necessarily establish economic robustness. I therefore recommend committee review rather than immediate implementation.

## 4. Corporate Finance Analysis — MP Materials

The corporate component builds on my Project 1 financial forecasting model for MP Materials. Rather than treating the earlier valuation as sufficient evidence for an investment decision, I adapted the corporate analysis into a liquidity-based eligibility screen.

The model evaluates projected liquidity through FY2030 against a hypothetical minimum cash floor of $25 million.

### Corporate Liquidity Results

| Scenario | Maximum cash-floor shortfall | Funding gate |
|---|---:|---|
| Project 1 base | $0.00M | Pass |
| Downside without price support | $324.14M | Fail |
| Downside with price support | $146.38M | Fail |

The base scenario requires approximately $355.05 million in additional FY2030 financing to satisfy the cash floor. The model meets this requirement through $300 million in hypothetical incremental term borrowing and a $55.05 million revolver draw.

The model also assumes that existing term debt rolls over. Removing the incremental borrowing produces a modeled funding shortfall of approximately $120.05 million even after using available revolving capacity.

Furthermore, the disclosed revolving credit facility matures on August 25, 2030, before the end of the final forecast year. The modeled year-end financing availability therefore depends on replacement or extended financing.

These assumptions materially limit the credibility of the base-case liquidity pass as evidence supporting an actual investment.

### Government Price Support

The supported downside scenario incorporates a modeled government price-support mechanism based on the disclosed $110/kg NdPr price floor for designated production.

However, the modeled benchmark price, eligible production fraction and timing of cash collection are scenario assumptions. The treatment of support receipts is also simplified and does not represent a complete accounting or tax analysis.

Government price support reduces the modeled downside funding shortfall by approximately $177.76 million but does not eliminate it.

I recommend keeping MP Materials off the investment agenda until the financing requirements, current liquidity position and downside funding risks are resolved. Passing the liquidity screen would justify further due diligence, not automatic investment approval or a conclusion that the company's shares are attractively valued.

## 5. Integration of Corporate and Investment Analysis

The system connects the corporate finance and investment management components through a funding-based eligibility gate for a potential direct MP Materials investment.

The maximum projected cash-floor shortfall from the selected corporate scenario is passed into the committee decision framework. A positive shortfall prevents MP Materials from advancing as an eligible investment candidate.

During cross-component validation, I changed the governing corporate scenario from the base case to the downside without price support. The maximum funding shortfall increased from zero to $324.14 million, and MP's eligibility changed from eligible for due diligence to blocked by a funding breach.

The ETF core recommendation remained unchanged. This demonstrates that corporate financial results materially influence the direct investment decision without unnecessarily altering the independently optimized ETF allocation.

MP Materials remains outside the ETF optimization universe because the system does not establish a sufficiently supported expected equity return, valuation or covariance estimate for the company.

## 6. Generative AI and Analyst Oversight

The system incorporates a Purdue GenAI Studio committee evidence reviewer that evaluates potential contradictions, unsupported assumptions, corporate financing concerns and portfolio limitations.

The AI receives calculated financial evidence and provides structured qualitative findings. Automated safeguards verify the response structure and cited evidence values before the findings are presented for analyst confirmation.

During development, multiple live AI responses were rejected because they failed formatting or evidence requirements. I also identified financially misleading conclusions in responses that passed automated validation.

For example, an earlier AI response inferred that the base scenario did not require term borrowing based on an early forecast year, despite substantial borrowing being assumed later in the forecast period.

These findings demonstrated that accurate numerical citations do not necessarily establish accurate financial interpretation.

I therefore incorporated an explicit analyst confirmation requirement. The analyst may confirm, qualify or reject the AI review, and the AI cannot override deterministic investment restrictions.

During the final live verification, the Purdue API response passed automated validation. However, I qualified the review because it understated material corporate financing and portfolio sensitivity concerns.

The resulting system status was:

**Qualified readiness only. Committee follow-up required.**

I also compared independent ChatGPT and Gemini responses to an identical financial committee prompt. Both identified material financial risks and opposed immediate capital deployment, although they differed regarding ETF advancement. This reinforced the importance of distinguishing committee discussion from investment authorization.

## 7. Data Integrity and Limitations

The system uses frozen classroom inputs rather than a current investment forecast.

The ETF dataset consists of historical Yahoo Finance adjusted prices through September 2026. The bundled dataset is reproducible and its checksum is documented, but the original retrieval response and exact retrieval timestamp are unavailable.

The corporate model uses opening financial balances from December 31, 2025. Subsequent corporate financial developments are not incorporated into the forecast.

The principal limitations include:

- Historical return and covariance estimates may not represent future investment conditions.
- The optimized portfolio clears its buffered return hurdle by a narrow margin.
- Allocation weights are sensitive to the estimation window and expected return assumptions.
- Annualized volatility does not capture every relevant measure of investment risk.
- The corporate liquidity model evaluates annual cash positions rather than intrayear liquidity.
- Financing availability, refinancing and government support assumptions remain uncertain.
- The corporate liquidity screen does not independently establish equity valuation or investment attractiveness.
- Automated AI evidence validation cannot guarantee financially sound qualitative conclusions.

These limitations restrict the system's appropriate use to classroom analysis and preliminary decision support.

## 8. Monitoring and Reversal Conditions

I recommend quarterly monitoring and additional review whenever material financial inputs change.

For the ETF portfolio, a change of ten percentage points or more in any individual ETF allocation relative to the pilot reference should trigger committee reassessment. A breach of the underlying return objective or minimum liquidity requirement should trigger immediate review.

I would reverse the ETF advancement recommendation if updated estimates or agreed downside scenarios demonstrated that no acceptable feasible allocation existed, or if additional risk analysis identified exposures inconsistent with the endowment's obligations.

Before authorizing implementation, the committee should establish forward-looking return assumptions and explicit risk tolerances.

I would reconsider MP Materials if updated financial statements, verified financing arrangements, covenant headroom and intrayear liquidity analysis demonstrated sufficient funding capacity under credible downside conditions. A separate valuation and expected-return assessment would also be necessary before recommending a direct investment.

## 9. Final Committee Determination

**Financial recommendation:** Advance the ETF core to committee review for consideration of a monitored pilot. Do not authorize immediate capital deployment. Keep MP Materials off the investment agenda pending additional due diligence.

**System recommendation:** Revise before institutional decision use. Recognize qualified readiness for classroom decision support, subject to the documented limitations and monitoring requirements.

The system's principal value is its ability to expose financial weaknesses and connect them to actionable decision restrictions. Its outputs provide a structured basis for committee discussion but do not replace independent financial judgment.

## Supporting Documentation

- [Repository README](../README.md)
- [Executed financial output](executed-output.md)
- [Validation and AI-use record](validation-and-ai-use.md)
- [Locked Changed-Input Record](locked-changed-input.md)

**Primary data sources:** Bundled Yahoo Finance adjusted-price data and MP Materials' FY2025 Form 10-K. Detailed source assumptions, data vintages and reproduction instructions are documented in the repository README.