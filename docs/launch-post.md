# Beyond the Numbers: Building an AI-Assisted Financial Decision System

**AI-use disclosure:** I used ChatGPT and Codex to assist with application development, financial analysis, troubleshooting, validation, and documentation. I used Gemini for an independent comparison of financial recommendations and Purdue GenAI Studio for the application's integrated evidence reviewer.

**Statement of ownership:** The analysis and final decisions are my own. This project was developed for educational purposes and does not constitute investment advice.

## From Financial Analysis to Financial Decisions

As a finance student at Purdue University's Daniels School of Business, I have spent much of my undergraduate education learning how to evaluate companies, construct portfolios, and interpret financial information. However, calculating financial metrics and making informed decisions are two completely different realms.

Throughout my AI in Finance course, I gained exposure to the intersection of programming, artificial intelligence, and financial analysis. For my capstone project, I wanted to build upon the skills I developed throughout the semester while retaining the human judgment necessary to make responsible financial decisions. The result was an Integrated Financial Analysis System that combines corporate finance (Project 1), investment management (Project 2), and generative AI within an interactive Python application.

## The Purpose Behind the Application

Investment committees must evaluate financial information from various perspectives. While a portfolio may satisfy its return objective, an individual investment under consideration may present significant financial risks. Evaluating these issues independently can overlook important relationships between corporate financial performance and investment eligibility.

My application simulates a hypothetical university endowment investment committee evaluating a core ETF portfolio and a potential direct investment in MP Materials, a rare earth materials company that I analyzed extensively earlier in the semester.

The endowment targets a 7% annual net return while maintaining sufficient liquidity to support its spending obligations. Rather than simply presenting the results of my two previous projects alongside one another, I wanted the corporate analysis to have a direct impact on the investment decision. I accomplished this by making MP Materials' investment eligibility contingent upon its ability to satisfy a minimum cash requirement.

## Financial Findings

Under the baseline assumptions, the optimized portfolio allocates 15% to VT, 60% to BIL, and 25% to QQQ, with no allocation to IEF. The portfolio produces an estimated annual net return of 7.61% and annualized volatility of 7.32%. While the portfolio satisfies the modeled requirements and exhibits lower volatility than either benchmark, I found it particularly concerning that its return exceeds the buffered hurdle by only approximately eleven basis points.

In fact, when I reduced the expected annual return of QQQ by five percentage points, the estimated net return of the original portfolio fell to 6.36%. Changing the historical estimation window also had a substantial impact on the optimized allocation. These results encouraged me to reconsider the extent to which I should rely on historical estimates when evaluating portfolio feasibility.

Similarly, MP Materials satisfies the minimum cash requirement under the base scenario, but its ability to do so is contingent upon substantial assumed financing. Under alternative downside scenarios, the company faces modeled funding shortfalls of approximately $324 million without government price support and $146 million with support.

As a result, my recommendation is to advance the ETF portfolio to committee review for consideration of a monitored pilot while keeping MP Materials off the investment agenda. I would not be comfortable authorizing capital deployment solely on the basis of these results.

## Incorporating Artificial Intelligence

One of the most interesting aspects of developing this application was incorporating Purdue GenAI Studio as a committee evidence reviewer. Rather than relying on AI to generate an investment recommendation, I wanted to use it as a means of identifying contradictions, unsupported assumptions, and potential weaknesses in my financial analysis.

Through the process of developing and testing this feature, I became increasingly aware of the limitations of generative AI. Several responses were rejected because they did not satisfy the required evidence format. What I found particularly interesting, however, was that even responses that passed automated validation contained misleading financial interpretations.

For example, one response suggested that the corporate scenario did not require additional term borrowing, despite the model assuming substantial borrowing later in the forecast period. While the evidence cited by AI was accurate, its interpretation was not representative of the entire forecast.

This encouraged me to incorporate an additional human confirmation requirement into the application. Ultimately, the responsibility of determining whether the financial evidence supports the AI's conclusions remains with the analyst.

## Validation and Limitations

The final application passed 42 automated tests. In addition to testing the financial calculations, I conducted a changed-input experiment, evaluated the relationship between corporate funding risk and investment eligibility, and had an independent user access my application.

I also presented ChatGPT and Gemini with identical financial evidence and found that, despite identifying similar risks, they reached different conclusions regarding the ETF portfolio's advancement to committee review. This further reinforced my understanding of the importance of critically evaluating AI-generated outputs.

While I am satisfied with the functionality of my application, I recognize that its reliance on historical data and uncertain financing assumptions substantially limits its applicability to actual investment decisions. I therefore consider it a useful classroom decision-support tool that requires further refinement before institutional use.

## Final Reflections

Before taking this course, I primarily viewed AI as a tool that could simplify tasks and increase efficiency. Throughout the semester, however, I have come to appreciate the extent to which its effectiveness depends on the user's existing knowledge and ability to evaluate its outputs.

As a finance student approaching graduation, I found this project particularly valuable because it required me to apply both my financial education and the technical skills I developed throughout the semester. More importantly, it reinforced that the ability to generate financial results is considerably different from the ability to understand their implications.

As artificial intelligence becomes increasingly integrated into the financial industry, I believe that the ability to critically evaluate its outputs will become just as important as the ability to use the technology itself.

**Explore the project:** [Integrated Financial Analysis System — GitHub](https://github.com/lolakokott/FIN43900-Capstone)
