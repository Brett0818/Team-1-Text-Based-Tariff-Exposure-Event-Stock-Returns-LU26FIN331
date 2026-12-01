# Text-Based Tariff Exposure and Event Stock Returns: Who Lost on "Liberation Day"?

**Team 1 · FIN 331, Lehigh University** · Brett Leeper, Becker Reiner, Fernando Flores-Flores

*(The originally submitted version is [`docs/proposal_submitted.pdf`](docs/proposal_submitted.pdf). This file is the current plan; every specification change is dated in [`specs_tried.md`](specs_tried.md).)*

---

## 1. Executive summary

On **April 2, 2025, after the U.S. market closed**, the White House announced reciprocal tariffs on nearly every trading partner. Over the next two trading days (April 3–4), SPY fell **10.8%**, one of the sharpest two-day repricings in recent history.

Sector moves were visible immediately: retail, semiconductors and industrials fell together. The harder question is **within the same industry, which firms were structurally exposed** through overseas manufacturing and import dependence?

We test whether **firm-level tariff and import exposure, measured from each firm's own pre-event 10-K**, predicts the **cumulative abnormal return (CAR) over April 3–4, 2025**, beyond what the firm's industry alone predicts.

**Who would pay for the answer**

| Buyer | Why |
|---|---|
| Macro and long/short equity strategists | A cheap, public, ex-ante signal for the next trade shock: which names to hedge or short |
| Corporate CFOs and risk officers | Benchmark their own supply-chain disclosure and exposure against peers |

## 2. Course ideas applied

| Course topic | How we use it |
|---|---|
| Data acquisition and wrangling | Reproducible pipeline (`run_all.py`); SEC EDGAR submissions API; point-in-time CIK mapping; validated 1:1 merges |
| Text as data | Dictionary scores from 10-K narrative text, with regex unit tests and a sample of matches for hand-checking; planned rubric-based LLM score on name-masked text |
| Event studies | Market model estimated on days −260 to −11; abnormal and cumulative abnormal returns; post-close day-0 timing |
| Cross-sectional regression | CAR on exposure with industry fixed effects, controls and heteroskedasticity-robust standard errors |
| Avoiding false discoveries | Pre-registered primary outcome and main test, a log of every specification tried, and hand checks of key numbers |

## 3. Data

**Observation:** one row per firm, observed over the April 2025 tariff shock.

**Sample:** S&P 500 constituents as of March 2025, from a dated source with CIKs as of that date. The v0 pilot uses 10 firms chosen to span expected high, mixed and low exposure (AAPL, NKE, BBY, TGT, COST, CAT, TSLA, MSFT, JNJ, XOM).

**Sample conditions**
1. A form `10-K` (not an amendment) filed on EDGAR **strictly before April 2, 2025**, which is asserted in code.
2. Complete daily prices from yfinance across the estimation window (at least 200 of 250 days) and the event window.
3. Every firm that drops out is logged with a reason in `outputs/sample_log.csv`.

**Windows**

| Window | Trading days | Dates |
|---|---|---|
| Estimation (market model) | −260 to −11 | ≈ Apr 2024 – Mar 19, 2025 |
| **Primary event** | **0 to +1** | **Apr 3 – Apr 4, 2025** |
| Robustness | −1 to +1; 0 to +3 | Apr 2 – Apr 4; Apr 3 – Apr 8 (ends before the Apr 9 pause) |
| Stretch: the pause | Apr 9 – Apr 10 | Do the exposed firms bounce back? |

**Variables**

| Role | Variable | Definition | Status |
|---|---|---|---|
| ID | `ticker`, `cik` | Ticker; SEC CIK as of the sample date | Required (have) |
| **Outcome (primary)** | `vcar_0_1` | CAR over Apr 3–4, market model with a Vasicek-shrunk beta | Required (have) |
| Outcome (robustness) | `car_0_1`, `mktadj_0_1` | OLS market-model CAR; stock minus SPY | Required (have) |
| Predictor | `tariff_score` | Tariff and trade-policy phrases per 10,000 words of the 10-K | Required (have) |
| Predictor | `import_score`, `china_supply_score` | Import and foreign-sourcing phrases (patent boilerplate removed); China mentions near sourcing words | Required (have) |
| Predictor | `llm_exposure_score` | 1–5 rubric score of Item 1A, on name-masked text | Nice to have |
| Control | `ff12_industry` | Fama-French 12 industry from SEC SIC code (GICS is proprietary) | Required (have) |
| Control | `market_cap_musd`, `pre_event_vol`, `filed_after_election` | Size; volatility over days −60 to −1; 10-K filed after Nov 5, 2024 | Required (have) |

**Real rows from v0** (`outputs/final_dataset.csv`, selected columns)

| ticker | ff12_industry | filing_date | tariff_score | import_score | beta | vcar_0_1 | mktadj_0_1 |
|---|---|---|---:|---:|---:|---:|---:|
| NKE | Manuf | 2024-07-25 | 5.66 | 9.82 | 0.55 | −5.1% | −0.7% |
| BBY | Shops | 2025-03-19 | 4.25 | 1.50 | 0.71 | −12.9% | −9.9% |
| AAPL | BusEq | 2024-11-01 | 0.71 | 2.83 | 0.97 | −6.2% | −5.8% |
| MSFT | BusEq | 2024-07-30 | 0.61 | 0.81 | 1.12 | +6.3% | +4.9% |

**Raw inputs**

| Input | Source | How we get it | Where it lives |
|---|---|---|---|
| 10-K text | SEC EDGAR | `code/01_download_edgar.ipynb` (submissions API) | `data/raw/edgar_tariffs/` (git-ignored); accession, URL and SHA-256 in `data/processed/tenk_manifest.csv` |
| Daily prices | Yahoo Finance | `code/02_download_prices.ipynb` (yfinance) | `data/raw/market_data/` (git-ignored); pull log in `data/processed/prices_download_log.csv` |
| Industry map | Ken French Data Library, `Siccodes12.txt` | Ranges coded in `code/05_build_dataset.ipynb` | In the code |
| S&P 500 membership | Wikipedia "List of S&P 500 companies", pinned revision | Full-sample step | `data/processed/` |

## 4. Method

| Step | File | What it does |
|---|---|---|
| 1 | `code/01_download_edgar.ipynb` | Each firm's last 10-K filed before Apr 2, 2025; SIC code; shares outstanding from the same filing |
| 2 | `code/02_download_prices.ipynb` | Daily adjusted prices for firms and SPY |
| 3 | `code/03_score_text.ipynb` | Dictionary exposure scores, with regex unit tests and sampled matches |
| 4 | `code/04_event_car.ipynb` | Market model, Vasicek shrinkage, abnormal returns and CARs |
| 5 | `code/05_build_dataset.ipynb` | One row per firm; industry; market cap; sample log |
| 6 | `code/06_regressions.ipynb` | The main test |

**The main test** (fixed before the full-sample run):

$$CAR_i = b \cdot z(\text{tariff score}_i) + \sum_k \gamma_k \, \mathbb{1}[\text{FF12}_i = k] + \text{controls} + \varepsilon_i$$

compared with industry dummies alone, using HC1 robust standard errors. **The score adds information if *b* is negative and significant and adjusted R² rises over the industry-only model.** Every model is also run on the two robustness outcomes.

**Why this fits the question:** industry dummies absorb the sector-wide hit (apparel, retail and autos fell broadly), so *b* measures whether a firm's own disclosure explains its loss relative to industry peers.

## 5. Threats and checks

| Threat | Why it could break the result | How we handle it |
|---|---|---|
| **Beta drives the CAR** | SPY fell 10.8%, so 0.1 of beta error moves a CAR by ~1.1 pp | Vasicek-shrunk beta as the primary outcome; OLS and market-adjusted always reported next to it |
| **Industry confounding** | Exposed industries fell together | FF12 fixed effects; the score must beat industry alone |
| **The score measures the wrong thing** | China mentions include sales regions; "import" appears in patent boilerplate | Supply-side China score; patent phrases removed; hand-labeled firms checked against the score |
| **10-K vintage** | 10-Ks filed after the Nov 2024 election mention tariffs more | `filed_after_election` control |
| **Day-0 timing** | The announcement came after the 4:00 pm close on Apr 2 | Day 0 = Thu Apr 3; windows end before the Apr 9 pause |
| **Look-ahead and survivorship** | Today's ticker list maps tickers to the wrong firms | Membership and CIKs as of March 2025; 10-K dates asserted before the event |
| **LLM leakage** | A model may "know" who fell in April 2025 | Name-masked text; compare against the zero-leakage keyword score |
| **Specification search** | Trying outcomes until one "works" | Primary outcome and main test fixed in advance; every run logged in `specs_tried.md` |

## 6. Dashboard

A Streamlit app (`app.py`) reads only files in `outputs/` and `data/processed/`. Tabs: **Overview** (the question), **Method** (pipeline and formulas), **Results** (an exposure-vs-CAR scatter with outcome and industry filters, the CAR path around the event, and the regression table) and **Explore the data** (the firm-level table, downloadable).

Mockup from the proposal stage (illustrative numbers, not results):

![Dashboard mockup](docs/dashboard_mockup.png)
