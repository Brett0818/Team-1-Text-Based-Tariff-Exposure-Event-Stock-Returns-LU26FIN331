# Who Lost on "Liberation Day"? Text-Based Tariff Exposure and Event Stock Returns

**FIN 331, Lehigh University · Team 1:** Brett Leeper, Becker Reiner, Fernando Flores-Flores

**Dashboard:** [team1-liberation-day.streamlit.app](https://team1-liberation-day.streamlit.app/) (or run it locally: `streamlit run app.py`)  
**Presentation:** [`docs/presentation.pptx`](docs/presentation.pptx)  
**Proposal:** [`PROPOSAL.md`](PROPOSAL.md) · **Status:** [`STATUS.md`](STATUS.md) · **Every specification we ran:** [`specs_tried.md`](specs_tried.md) · **Audits and our responses:** [`audits/`](audits/)

## The question

On April 2, 2025, after the market closed, the U.S. announced sweeping tariffs, and SPY fell 10.8% over the next two trading days. **Did firms that described more tariff and import exposure in their own pre-announcement 10-K lose more value on April 3–4, beyond what their industry alone would predict?**

## Results (full sample, v1b)

479 S&P 500 members as of March 31, 2025. The outcome is the Vasicek market-model CAR over Apr 3–4. The coefficient is the change in CAR, in percentage points, for a 1-SD higher tariff score, with HC1 robust standard errors. Source: [`outputs/regression_table.csv`](outputs/regression_table.csv).

| Model | n | b (pp per SD) | 95% CI | p |
|---|---|---|---|---|
| (2) score only | 479 | +0.55 | +0.09 to +1.01 | 0.019 |
| (3) score + FF12 industry | 479 | +0.28 | −0.19 to +0.76 | 0.239 |
| (4) score + industry + controls | 470 | +0.23 | −0.24 to +0.70 | 0.337 |

- **No evidence of a firm-level tariff-exposure effect.** The score is significant only without industry controls. Within industries it halves and is no longer significant, so the raw relationship mostly reflects *which industries* scored high.
- **The sign is the opposite of the hypothesis** in every Vasicek and OLS specification: higher-exposure firms did slightly better, not worse. The 10-firm pilot (about −2.8 pp) had the expected sign, but n = 10 was noise.
- **The market-adjusted return shows nothing** (p ≥ 0.52 in every model), so even the small raw estimate depends on the beta adjustment.
- **What the interval rules out:** within industries, a loss larger than about 0.2 pp, or a gain larger than about 0.8 pp, per SD of exposure.

The OLS market-model CAR gives the same picture. Every run, including the pilot and the data-quality fixes, is logged in [`specs_tried.md`](specs_tried.md).

## What the repo does

| Step | File | Output |
|---|---|---|
| 0 | `code/00_build_sample.ipynb`: S&P 500 members as of **Mar 31, 2025**, from a pinned Wikipedia revision, with point-in-time CIKs | `data/processed/sp500_constituents_2025-03.csv` |
| 1 | `code/01_download_edgar.ipynb`: last 10-K filed **strictly before Apr 2, 2025** for each firm (SEC EDGAR) | `data/processed/tenk_manifest.csv` (accession, URL, filing date, SHA-256 of the file) |
| 2 | `code/02_download_prices.ipynb`: daily prices for each firm and SPY (yfinance); failures retried one ticker at a time | `data/raw/market_data/daily_prices.csv` (git-ignored), `data/processed/prices_download_log.csv` |
| 3 | `code/03_score_text.ipynb`: tariff, import and China phrases per 10,000 words | `data/processed/filing_scores.csv`, `outputs/keyword_snippets_sample.csv` |
| 4 | `code/04_event_car.ipynb`: market model (days −260 to −11), Vasicek-shrunk beta, CARs; drops bad price series and second share classes | `data/processed/event_car.csv`, `data/processed/daily_abnormal_returns.csv` |
| 5 | `code/05_build_dataset.ipynb`: one row per firm, FF12 industry, market cap; stops if any firm fails the plausibility screen | `outputs/final_dataset.csv`, `outputs/sample_log.csv`, `outputs/car_measure_comparison.csv` |
| 6 | `code/06_regressions.ipynb`: CAR on score, with and without industry fixed effects and controls | `outputs/regression_table.csv` |
| — | `app.py`: Streamlit dashboard (headline result, within-industry view, industry breakdown, firm lookup with 10-K snippets, sample funnel); reads only `outputs/` and `data/processed/` | — |

**Primary outcome:** `vcar_0_1`, the CAR over Apr 3–4 from a market model with a Vasicek-shrunk beta. Robustness: the OLS market-model CAR (`car_0_1`) and the market-adjusted return (`mktadj_0_1`). The choice was made before the full-sample run; see v0c in `specs_tried.md`.

## How to run it

```bash
git clone https://github.com/Brett0818/Team-1-Text-Based-Tariff-Exposure-Event-Stock-Returns-LU26FIN331.git
cd Team-1-Text-Based-Tariff-Exposure-Event-Stock-Returns-LU26FIN331
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt

export SEC_EMAIL=yourname@lehigh.edu # SEC requires a contact email. Windows: set SEC_EMAIL=...   Colab: %env SEC_EMAIL=...
python run_all.py                    # runs code/00 ... code/06 in order; stops at the first failure (~40 min for the full sample)
streamlit run app.py                 # dashboard at http://localhost:8501
```

The raw 10-K HTML and the price file are git-ignored; steps 01 and 02 recreate them. Every setting is in `code/config.py`. The default sample is the full S&P 500 (`SAMPLE=sp500`); set `SAMPLE=v0` to rerun the 10-firm pilot in a few minutes. With `SAMPLE=sp500`, `config.py` stops with an error if `00_build_sample` has not built the firm list, so a full-sample run can't silently fall back to the pilot firms.

## Threats to validity

1. **The benchmark drives the CAR.** SPY fell 10.8% over the window, so an error of 0.1 in beta moves a firm's market-model CAR by about 1.1 pp. In the v0 pilot the market-model and market-adjusted CARs correlate only 0.31, and TSLA and JNJ flip sign between them. *Handled by:* a Vasicek-shrunk beta as the primary outcome, with both other measures always reported. *Still a limit:* shrinkage removes beta noise, not true beta differences. TSLA's high beta is precisely estimated, so firms like it stay benchmark-sensitive, and the dashboard lets you switch measures to see which firms are.
2. **Industry confounding.** Apparel, retail and autos fell broadly. *Handled by:* FF12 industry fixed effects; the test is whether the score beats industry alone (`06_regressions`).
3. **The keyword score may not measure import exposure.** "China" also appears in sales-region tables and store lists, and "import" appears in patent boilerplate ("make, use, import or sell"). *Handled by:* removing the patent phrase and adding a supply-side China score (China mentions within 150 characters of a sourcing word). *Still a limit:* no hand-labeled validation yet. The dashboard's firm lookup shows the snippets behind each score; the hand labels must be made from the snippets alone, without looking at returns, because the full-sample results are already known.
4. **10-K vintage.** 10-Ks filed after the Nov 5, 2024 election discuss tariffs more whatever the firm's exposure. *Handled by:* the `filed_after_election` control.
5. **Sample and survivorship.** The full sample is S&P 500 members as of March 31, 2025 (pinned Wikipedia revision 1283349047), with CIKs as of that date, so firms that left the index later are still in the list. 479 of 503 share classes make it into the regressions. *Dropped:* 20 firms with no Yahoo price history, 3 second share classes (GOOG, FOX, NWS; one class per firm is kept), and PARA, whose Yahoo series is not Paramount Global's own history. Every drop is logged in `outputs/sample_log.csv`. *Still a limit:* several of the 20 were acquired or taken private after March 2025, so the loss is not random. Recovering them needs another price source (e.g. CRSP). The v0 pilot (10 hand-picked firms) is kept only as a pipeline check.
6. **Market cap mixes dates.** Shares outstanding come from each 10-K's cover page (or, if missing, weighted-average basic shares for the fiscal year; `shares_source` says which) and are multiplied by the Apr 2, 2025 close. Market cap is only a control.
7. **Data drift.** yfinance adjusted prices can change slightly between pulls (the instructor's rerun matched to within 4e-5). Pull times and the yfinance version are logged.

## Repo map

```text
code/            config.py + notebooks 00–06 (the pipeline)
data/processed/  small intermediate CSVs (committed)
data/raw/        10-K HTML and prices (git-ignored; recreated by 01 and 02)
outputs/         final dataset, tables and figures; the dashboard reads these
audits/          instructor audits and our responses
docs/            submitted proposal PDF, dashboard mockup, presentation
dev/             early notebooks kept for the record (not part of the pipeline)
app.py           dashboard · run_all.py: one-command rebuild · specs_tried.md: every spec we ran
```

## Sources

SEC EDGAR (10-K filings, submissions and XBRL APIs) · Yahoo Finance via `yfinance` · Wikipedia, "List of S&P 500 companies" (revision 1283349047, 2025-03-31) · Ken French Data Library (`Siccodes12.txt`) · Vasicek, O. (1973), "A Note on Using Cross-Sectional Information in Bayesian Estimation of Security Betas," *Journal of Finance* 28(5).
