# Status

## Current status (Dec 1, 2026, before the in-class presentation)

| Piece | Status |
|---|---|
| Pipeline `code/01`–`06` + `run_all.py` | Runs end to end on the 10-firm v0 sample |
| Primary outcome | Vasicek-shrunk-beta CAR, fixed before the full-sample run (`specs_tried.md`, v0c) |
| Main test (score vs. industry fixed effects) | Coded in `code/06_regressions.ipynb`; on 10 firms it tests the code, not the hypothesis |
| Dashboard | `app.py`, deployed at DASHBOARD_URL_HERE |
| Full S&P 500 sample (as of March 2025) | Not run yet: next step |
| LLM exposure score on name-masked text | Not started |
| Audits | Responses to the Checkpoint 2 and 3 audits are in `audits/05_audit_response.md` |

---

## Checkpoint 1 memo (Oct 23, 2026), kept as written

**Why I picked:**
I am testing whether S&P 500 companies with higher import and China exposure dropped more after the April 2, 2025 tariff announcement. This helps CFOs and strategists benchmark their own supply-chain risk against peers. For the MVP, I am matching pre-April 2025 EDGAR 10-K filings with Yfinance stock returns, scoring exposure with an LLM rubric, running a regression with industry controls, and building a filterable scatter plot. As a stretch goal, I will check if those same exposed stocks bounced back during the April 9 tariff pause.

**What my proof of concept got (and what broke):**
My v0 notebook sets up the core pipeline on five test stocks (AAPL, TSLA, CAT, COST, NKE): fetching pre-April 2025 10-Ks from EDGAR, downloading SPY and stock prices from yfinance, and running a basic keyword-count baseline. However, the code doesn't run yet due to several bugs: missing yfinance and HEADERS definitions, syntax/indentation errors, and an uninitialized records list in the scoring step. It also still needs the actual LLM scoring rubric and abnormal return (CAR) calculations built out.

**Questions**

Since the news dropped after the market closed on April 2, should April 3 count as Day 0
What parameters should we keep in mind when designing the LLM rubric 
Since the LLM might know how these companies performed in April 2025, should I hide company names and tickers from the 10-K text before scoring?
