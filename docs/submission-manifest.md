# FIN 43900 — Capstone Submission Manifest

**Student:** Lola Kokott  
**Project:** Integrated Financial Analysis System  
**Submission Date:** December 10, 2026

## Submission Artifacts

| # | Artifact | Location |
|---|---|---|
| 1 | GitHub repository and README | [FIN43900-Capstone](https://github.com/lolakokott/FIN43900-Capstone) |
| 2 | Research evolution | Not required for capstone submission |
| 3 | Decision memo | [decision-memo.md](https://github.com/lolakokott/FIN43900-Capstone/blob/main/docs/decision-memo.md) |
| 4 | Validation and AI-use record | [validation-and-ai-use.md](https://github.com/lolakokott/FIN43900-Capstone/blob/main/docs/validation-and-ai-use.md) |
| 5 | Visible executed output | [executed-output.md](https://github.com/lolakokott/FIN43900-Capstone/blob/main/docs/executed-output.md) |
| 6 | Video 1 — How I Built It With AI | [YouTube](https://youtu.be/t8fooBfWgwM) |
| 7 | Video 2 — Technical Overview | [YouTube](https://youtu.be/FtutPsjbOZU) |
| 8 | Video 3 — Investment Committee Presentation | [YouTube](https://youtu.be/BsX4sgMZu0w) |
| 9 | Corrected Video 1 transcript | [video-1-transcript.txt](https://github.com/lolakokott/FIN43900-Capstone/blob/main/docs/video-1-transcript.txt) |
| 10 | Corrected Video 2 transcript | [video-2-transcript.txt](https://github.com/lolakokott/FIN43900-Capstone/blob/main/docs/video-2-transcript.txt) |
| 11 | Corrected Video 3 transcript | [video-3-transcript.txt](https://github.com/lolakokott/FIN43900-Capstone/blob/main/docs/video-3-transcript.txt) |
| 12 | Optional deployed application | Not deployed; locally runnable through Streamlit |
| 13 | Launch-post draft | [launch-post.md](https://github.com/lolakokott/FIN43900-Capstone/blob/main/docs/launch-post.md) |
| 14 | Generative AI component | [committee_review.py — request_review(evidence), line 242](https://github.com/lolakokott/FIN43900-Capstone/blob/main/committee_review.py#L242); [Validation evidence](https://github.com/lolakokott/FIN43900-Capstone/blob/main/docs/validation-and-ai-use.md) |

## Video Information

| Video | Provider | Video ID | Duration | Maximum Duration |
|---|---|---|---|---|
| Video 1 | YouTube | t8fooBfWgwM | 5:04 | 6:00 |
| Video 2 | YouTube | FtutPsjbOZU | 5:46 | 10:00 |
| Video 3 | YouTube | BsX4sgMZu0w | 5:47 | 8:00 |

## Timestamped Evidence Index

### Video 1 — How I Built It With AI

| Timestamp | Evidence |
|---|---|
| 0:03 | Introduction, AI-use disclosure and statement of ownership |
| 0:34 | Project purpose and reuse of Projects 1 and 2 |
| 0:53 | Integration of corporate finance and investment management |
| 1:20 | AI-assisted development and independent validation |
| 1:41 | Python environment troubleshooting and regression testing |
| 2:09 | Integration of Purdue GenAI Studio |
| 2:23 | Rejected AI outputs and financial interpretation errors |
| 3:00 | Corrective action and human confirmation safeguard |
| 3:18 | Analyst qualification of the AI review |
| 3:31 | Independent ChatGPT and Gemini comparison |
| 3:54 | Challenge to Gemini's financial interpretation |
| 4:16 | Personal reflection on AI use and financial accountability |

### Video 2 — Technical Overview

| Timestamp | Evidence |
|---|---|
| 0:02 | Introduction, AI-use disclosure and statement of ownership |
| 0:35 | Repository architecture and four primary components |
| 1:09 | Corporate finance component and reuse of Project 1 |
| 1:25 | Corporate liquidity calculations and financing assumptions |
| 1:41 | Maximum cash-floor shortfall as an investment eligibility input |
| 1:57 | Investment management component and historical price data |
| 2:11 | Portfolio optimization methodology |
| 2:22 | Annual costs, estimation buffer and return constraints |
| 2:47 | Integrated financial decision framework |
| 3:16 | Generative AI reviewer and automated evidence validation |
| 3:43 | Human confirmation safeguard |
| 3:49 | Live Streamlit cross-component validation demonstration |
| 4:11 | Downside scenario and MP eligibility change |
| 4:44 | Reproducibility and README instructions |
| 5:00 | Automated testing and independent cold run |
| 5:10 | Financial and technical limitations |

### Video 3 — Investment Committee Presentation

| Timestamp | Evidence |
|---|---|
| 0:02 | Introduction, AI-use disclosure and statement of ownership |
| 0:32 | Opening financial recommendation |
| 0:49 | Endowment mandate and financial constraints |
| 1:24 | Optimized ETF allocation and benchmark comparison |
| 1:50 | Narrow return cushion and financial implications |
| 2:06 | Portfolio volatility and correlation stress tests |
| 2:25 | QQQ return downside and reoptimization |
| 2:44 | Live estimation-window sensitivity demonstration |
| 3:15 | MP Materials liquidity and financing dependency |
| 3:36 | Corporate downside scenarios and government price support |
| 4:00 | Live corporate funding gate demonstration |
| 4:20 | System readiness and analyst qualification |
| 4:49 | Material financial and data limitations |
| 5:05 | Monitoring requirements and reconsideration conditions |
| 5:25 | Final committee request and system recommendation |

## Generative AI Component

**Provider:** Purdue GenAI Studio API

**Model:** gpt-oss:120b

**Implementation:** `committee_review.py`

**Primary function:** `request_review(evidence)`, line 242

**Supporting functions:**

- `evidence_snapshot()` — collects calculated financial evidence.
- `review_prompt()` — constructs the prompt.
- `validate_review()` — validates response structure and cited evidence.
- `system_readiness()` — determines system readiness subject to financial restrictions and analyst confirmation.

**Application interface:** `capstone_app.py`

The generative AI component evaluates contradictions, unsupported assumptions, corporate financing risks, and portfolio limitations. Automated evidence validation and analyst confirmation restrict system approval. The AI cannot override deterministic financial restrictions.

Rejected AI outputs, corrective actions, successful live API execution, and the final qualified readiness determination are documented in the validation and AI-use record.

## Additional Validation Evidence

- [Locked Changed-Input Record](https://github.com/lolakokott/FIN43900-Capstone/blob/main/docs/locked-changed-input.md)
- [Integrated financial system tests](https://github.com/lolakokott/FIN43900-Capstone/blob/main/test_capstone.py)
- [Generative AI reviewer tests](https://github.com/lolakokott/FIN43900-Capstone/blob/main/test_committee_review.py)
- [Executed financial output](https://github.com/lolakokott/FIN43900-Capstone/blob/main/docs/executed-output.md)

The final application passed all 42 automated tests.

## Final Recommendations

**Financial recommendation:** Advance the ETF portfolio to committee review for consideration of a monitored pilot without authorizing immediate capital deployment. Keep MP Materials off the investment agenda.

**System recommendation:** Revise before institutional investment use. Qualified readiness for classroom decision support, with committee follow-up required.

## Application Access

The application is locally runnable using the installation and execution instructions provided in the repository README. The corrected transcripts and supporting documentation are included in the repository.

This project was developed for educational purposes and does not constitute investment advice.