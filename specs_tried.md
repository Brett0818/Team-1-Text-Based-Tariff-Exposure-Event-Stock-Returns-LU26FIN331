# Specifications tried

Every specification we have run, including the ones we changed or dropped. The newest run is at the bottom. Settings live in `code/config.py`. Each "run" means `python run_all.py` from scratch.

**Count so far:** 5 runs (v0a, v0b, v0c, v1, v1b). The exposure measure has 2 versions (keyword dictionary v1; v2 in v0c removes patent boilerplate and adds a supply-side China score). There are 3 event windows, each measured 3 ways: Vasicek market model (primary since v0c), OLS market model, and market-adjusted. None of these choices was made by looking at which one gave a "better" correlation.

---

## v0a: first end-to-end run (Nov 15, 2026)

| Setting | Value |
|---|---|
| Sample | 10 hand-picked firms: AAPL, NKE, BBY, TGT, COST, CAT, TSLA, MSFT, JNJ, XOM |
| 10-K rule | Latest form `10-K` filed strictly before 2025-04-02 |
| Ticker → CIK | SEC's current `company_tickers.json` |
| Exposure score | Keyword dictionary v1 (`code/03_score_text.ipynb`): tariff, import, and China phrase counts per 10,000 words |
| Market model | OLS on SPY, trading days −130 to −11 (≈ 6 months), minimum 100 obs |
| Event windows | [0,+1] Apr 3–4 (main), [−1,+1], [0,+3]; plus market-adjusted [0,+1] |

**What happened**
- **9 of 10 firms made it.** XOM was dropped: "no 10-K filed before 2025-04-02." The cause was look-ahead in the ID mapping. SEC's *current* ticker list maps XOM to CIK 0002115436, a newer registrant with no pre-2025 10-K. ExxonMobil's historical CIK (0000034088) did file a 10-K on 2025-02-19.
- **The betas were unstable:** JNJ −0.14 and TSLA 2.94. On Apr 3–4 SPY fell about 10.5%, so the market-model CAR was driven mostly by beta (beta × −10.5%). Correlation between market-model CAR[0,+1] and market-adjusted CAR[0,+1] across firms: **0.26**.
- Correlation of tariff_score with CAR[0,+1]: −0.54 (n = 9). **Not a result.** It is recorded here only for completeness.
- Both hand checks passed (AAPL CAR, NKE market cap and tariff score).

## v0b: fixes from v0a (Nov 15, 2026)

| Change | Why |
|---|---|
| `CIK_OVERRIDES = {"XOM": "0000034088"}` plus a `cik_source` column | Use the CIK that existed in early 2025, not today's mapping (point-in-time IDs) |
| Estimation window −260 to −11 (≈ 1 year), minimum 200 obs | About 6 months of daily data gave noisy betas. About one year is the standard event-study choice. Decided from the betas' plausibility, **not** from the CAR results |
| `PRICE_START` moved to 2023-10-01 | Enough history for the longer window |

**Results** (from the committed `data/processed/event_car.csv`; the instructor's independent recomputation matches exactly):
- **10 of 10 firms** made it (the XOM override worked). 250 estimation days each.
- **OLS betas range from −0.14 (JNJ) to 2.73 (TSLA).** The longer window did **not** fix the two outliers (v0a: JNJ −0.14, TSLA 2.94). Beta standard errors are 0.07–0.26 (audit A2).
- **Correlation between market-model and market-adjusted CAR[0,+1]: 0.31.** SPY returned −10.78% over Apr 3–4, so each 0.1 of beta error moves a CAR by ~1.1 pp. Two firms flip sign: TSLA +13.3% market-model vs −5.1% market-adjusted; JNJ −2.9% vs +9.5%.
- Correlation of tariff_score with CAR[0,+1]: −0.38 on the market-model CAR, −0.17 on the market-adjusted CAR (n = 10). **Not a result.** Recorded only to show that the benchmark choice moves the answer more than the exposure score does. This is why v0c fixes the primary outcome before the full run.

## v0c: primary outcome, main test and scoring fixes, all fixed before the full sample (Nov 30 – Dec 1, 2026)

Responds to instructor audit findings A2, A3 and A4. **Decided before any full-sample (S&P 500) results exist.** The choice is based on the estimation problem, not on which measure gives a stronger correlation. (On v0 the OLS market model gives the "stronger" −0.38. We did not pick it.)

| Change | Why |
|---|---|
| **Primary outcome = Vasicek shrunk-beta market-model CAR** (`vcar_0_1`, plus `vcar_m1_1` and `vcar_0_3`) | On a −10.8% market day, beta estimation error goes straight into the CAR. Vasicek (1973) pulls each beta toward 1 in proportion to its standard error, so noisy betas are corrected most and precise ones are left alone. It keeps the market model's logic: low-beta firms *should* fall less on a crash day |
| Prior mean = 1; prior variance = cross-sectional variance of OLS betas minus the average se², floored at 0.01 (`code/config.py`) | 1 is the market's own beta and doesn't depend on which firms are in the sample. Subtracting the average se² keeps only the "real" spread of betas, not the estimation noise |
| Added `beta_se`, `vasicek_w`, `beta_vasicek`, `alpha_vasicek` to `event_car.csv`; daily AR paths now use the Vasicek beta | Transparency; the dashboard shows the primary outcome |
| **Robustness, always reported next to the primary:** OLS market-model CAR (`car_*`) and market-adjusted return (`mktadj_*`) in `outputs/car_measure_comparison.csv` and the final table | So a reader can see how much the benchmark matters |
| New hand check (04): rebuild every `vcar_0_1` from the OLS CAR using CAR^V = CAR^OLS + (β − β^V)·ΣR_m + (α − α^V)·days | An independent route to the same number |
| **Main test, pre-registered** (`code/06_regressions.ipynb`): (1) CAR ~ C(ff12); (2) CAR ~ z(tariff_score); (3) CAR ~ z(tariff_score) + C(ff12); (4) = (3) + filed_after_election + log market cap + pre-event vol. HC1 SEs. Run on all three outcomes | The seed's question is whether the score beats industry alone: compare (1) with (3) on `vcar_0_1` (A3) |
| `import_score`: patent phrase ("import or offer for sale / import or sell") counted as `n_patent_import` and subtracted | Patent boilerplate is not import exposure (A3; found in AAPL's 10-K) |
| New `china_supply_score`: China mentions with a sourcing word (manufactur, supplier, sourc, import, factory, assembl, component, vendor, production) within 150 characters. `china_score` kept unchanged | China mentions also capture sales regions and store lists (A3). Window and word list chosen from the audit's examples, not from results |
| New `filed_after_election` (10-K filed on or after 2024-11-05); a control in model (4) | Later 10-Ks mention tariffs more whatever the exposure (A3) |
| `tenk_manifest.csv` gets a `sha256` column; `requirements.txt` pinned to the versions used | Reproducibility (A4) |

**Options considered and not chosen as primary**
- *Industry-adjusted return* (firm minus its FF12/FF49 portfolio): it subtracts the industry-wide tariff hit, which is part of what we want to measure (e.g., retailers falling together). Our main test already includes `C(ff12)` fixed effects, so it would remove industry variation twice. **Kept as a planned robustness check**, together with the A3 industry-only regression.
- *Blume adjustment* (0.67β + 0.33): it shrinks every beta by the same rule, whatever its precision. Vasicek uses each beta's standard error.
- *Market-adjusted as primary*: it forces β = 1 for everyone, so on a −11% day a low-beta firm like JNJ shows a large "abnormal" gain just from being defensive. Kept as robustness.

**Known limitation (disclose in the README threats section):** on the 10 hand-picked v0 firms, the cross-sectional beta spread is very wide, so shrinkage weights are close to 1 and Vasicek CARs will be close to the OLS ones. Shrinkage should matter more on the full S&P 500. Shrinkage fixes the *noise* part of the disagreement. It will **not** reconcile TSLA, whose high beta is precisely estimated: TSLA fell less than a beta-2.7 stock "should" on a −11% day. Firms whose sign still differs between the primary and market-adjusted measures will be listed in the results.

**Results** (run Dec 1, 2026, 05:35 UTC, Colab, `python run_all.py` from a fresh clone with the pinned `requirements.txt`; all six notebooks ran, and every hand check passed):
- **10 of 10 firms.** Beta standard errors 0.07 (MSFT) to 0.26 (TSLA). Shrinkage weights 0.89 (TSLA) to 0.99 (MSFT): shrinkage is mild, as expected with this wide 10-firm spread.
- **Betas:** OLS −0.14 to 2.73 → Vasicek −0.13 to 2.54. TSLA 2.73 → 2.54; JNJ −0.144 → −0.132.
- **CAR[0,+1] correlations:** Vasicek vs OLS 0.998; Vasicek vs market-adjusted 0.36; OLS vs market-adjusted 0.31.
- **Sign still differs (Vasicek vs market-adjusted):** TSLA (+11.3% vs −5.1%), JNJ (−2.8% vs +9.5%), TGT (−2.3% vs +1.4%).
- **Correlation of tariff_score with CAR[0,+1]:** Vasicek −0.38, OLS −0.38, market-adjusted −0.17 (n = 10).
- **Main test** (`outputs/regression_table.csv`, Vasicek outcome): score only b = −2.8 pp per SD (HC1 SE 2.0, p = 0.16); score + FF12 b = −3.0 pp (SE 2.9, p = 0.30), adjusted R² −0.06 vs 0.00 for industry alone (3 residual df). Model (4) can't be estimated on 10 firms. **Not a result.**
- **Scoring changes:** AAPL's `import_score` falls from 3.18 to 2.83 once patent phrases are removed. The supply-side China score differs sharply from the raw count: AAPL 6.72 → 1.06, COST 2.35 → 0, so raw China mentions were mostly sales and store lists.

---

## v1: full sample (Dec 1, 2026; logged before the run in commit e8b0d0b, authored Dec 1 and re-committed Dec 8, still before the run)

| Setting | Value |
|---|---|
| Sample | S&P 500 members as of 2025-03-31: Wikipedia "List of S&P 500 companies", **revision 1283349047**, saved 2025-03-31 23:44 UTC (503 share classes). Built by `code/00_build_sample.ipynb` |
| Ticker → CIK | The CIK column of that same revision (point-in-time); SEC's current list is used only if a ticker lacks one. `CIK_OVERRIDES` (XOM) kept |
| Tickers | "." → "-" for share classes (BRK.B → BRK-B), as SEC and Yahoo use |
| Everything else | Unchanged from v0c: same 10-K rule, keyword dictionary v2, estimation window, Vasicek primary outcome, main test in `06_regressions` |
| Dropped firms | Logged with a reason in `outputs/sample_log.csv`, not silently removed (no 10-K before the cutoff, no Yahoo prices, < 200 estimation days, or a missing event-day return) |

**Known limitation, stated before the run:** Yahoo often has no prices for firms delisted after April 2025 (mostly acquisitions). They will show up in the sample log as "no price data", so the final sample under-represents acquired firms. A reused ticker could also return a different company's prices.

**Results:** see *v1 results* below.

## v1 results: full S&P 500 sample (Dec 8, 2026)

Settings exactly as logged in v1 above, with the primary outcome fixed in v0c (Nov 30) before this run. Run in Colab with `SAMPLE=sp500 python run_all.py`; about 37 minutes.

**Sample**
- 503 members in the pinned list (revision 1283349047; 500 distinct CIKs).
- **483 firms in the final dataset**; 473 in model (4), where 10 firms lack at least one control.
- 20 firms dropped at `02_download_prices`, all with "no price data from yfinance" (`data/processed/download_problems.csv`): AES, ANSS, AVB, BK, CTRA, DAY, DFS, EA, EQR, FI, HES, HOLX, IPG, JNPR, K, KVUE, MMC, TECH, WBA, WBD. Some were acquired or taken private after March 2025 (e.g. ANSS, DFS, HES, JNPR, WBA), so Yahoo no longer serves their history. That is survivorship loss we have not fixed. Others on the list may be temporary yfinance failures; **not yet rechecked**.

**Results** (`outputs/regression_table.csv`; HC1 standard errors; coefficient = percentage points of CAR[0,+1] per 1 SD of tariff_score)

| Outcome | Model | n | Coef. (pp) | SE | p | R² |
|---|---|---|---|---|---|---|
| **vcar_0_1 (primary)** | (2) score only | 483 | +0.53 | 0.23 | 0.023 | 0.011 |
| | (3) score + industry | 483 | +0.27 | 0.24 | 0.264 | 0.267 |
| | (4) score + industry + controls | 473 | +0.21 | 0.24 | 0.378 | 0.311 |
| car_0_1 (OLS market model) | (2) / (3) / (4) | 483 / 483 / 473 | +0.58 / +0.29 / +0.21 | 0.24 / 0.25 / 0.24 | 0.016 / 0.247 / 0.381 | |
| mktadj_0_1 (market-adjusted) | (2) / (3) / (4) | 483 / 483 / 473 | −0.03 / −0.21 / −0.13 | 0.31 / 0.32 / 0.30 | 0.931 / 0.518 / 0.663 | |

Industry alone (model 1) explains 26% of the cross-section of `vcar_0_1`. Correlation of tariff_score with the outcome: 0.105 (vcar), 0.111 (OLS CAR), −0.004 (market-adjusted).

**Reading**
- **No evidence of a firm-level tariff-exposure effect.** The only significant coefficient is the score-only model. Within industries it halves and is no longer significant, so it reflects which industries had high scores, not exposure differences between firms.
- **Opposite sign to the 10-firm pilot** (about −2.8 pp, n = 10). As v0b warned, the pilot estimate was noise.
- **The market-adjusted measure shows nothing**, so even the small score-only estimate depends on the beta adjustment.

**Process note (not a specification).** An earlier Colab attempt the same night ran on the 10 pilot firms: `config.py` silently fell back to `V0_TICKERS` because `data/processed/sp500_constituents_2025-03.csv` did not exist yet. Its output was discarded. `config.py` now raises an error in that case (`00_build_sample` sets `BUILDING_SAMPLE=1` so it can still run first), and an unknown `SAMPLE` value is also an error. The per-notebook timeout in `run_all.py` went from 1800 s to 7200 s for the ~500-firm downloads.

## v1b: data-quality fixes after v1 (Dec 8, 2026; logged before the rerun)

Problems found in the v1 output (not in its regression results). None of these rules uses CARs or tariff scores. Settings in `code/config.py`.

| Change | Why |
|---|---|
| `PRICE_EXCLUSIONS = {"PARA": ...}`: drop PARA in `04_event_car`, logged in `sample_log.csv` | Yahoo's PARA series is not Paramount Global's own history: v1 implied a $142 trillion market cap and 11.7% daily pre-event volatility (next highest: SMCI 7.3%). Its CAR and market-cap control were wrong |
| `ONE_CLASS_PER_CIK`: keep one share class per firm (the higher median dollar volume over the estimation window), in `04_event_car` | v1 counted GOOGL/GOOG, FOXA/FOX and NWSA/NWS as six firms: same 10-K, same score, nearly the same returns, so n and the precision of the estimates were overstated |
| `02_download_prices` retries missing tickers one at a time, without threads, in up to 3 rounds | 20 firms had no prices in v1. Some are still listed (e.g. BK, AVB, EQR, TECH), so at least part of the loss looks like download failures (yfinance's "database is locked" error), not delistings |
| `05_build_dataset` stops with an error if market cap > $5 trillion or pre-event daily volatility > 10% | So a bad price or share series can't silently reach the regressions again |

**Expected sample:** 500 distinct firms in the list, minus PARA, minus firms Yahoo still can't serve. Every drop is logged with a reason in `outputs/sample_log.csv`.

**Results** (run Dec 8, 2026, Colab, `SAMPLE=sp500 python run_all.py` from a fresh clone of `full-sample` with this commit applied; all seven notebooks ran and every check passed, including the new plausibility screen):

**Sample**
- **479 firms** in the final dataset (v1: 483); 470 in model (4). Removed compared with v1: PARA (excluded, see above) and GOOG, FOX and NWS (second share classes; GOOGL, FOXA and NWSA kept, by dollar volume). Largest market cap is now $3.38 trillion (AAPL); highest pre-event daily volatility 7.3%.
- **The per-ticker retries recovered none of the 20 firms.** A direct check afterwards (`yf.download` one ticker at a time, Mar–Apr 2025) returned "Data doesn't exist" for BK, AVB, EQR, TECH and EA, while AAPL downloaded normally. So this is a gap in Yahoo's coverage, not throttling: **the guess above that these were download failures was wrong.** The 20 firms stay out and are logged in `outputs/sample_log.csv`. Recovering them needs another price source (e.g. CRSP through WRDS). Some of them were acquired after March 2025, so the loss is not random.

**Results** (`outputs/regression_table.csv`; HC1 standard errors; coefficient = percentage points of CAR[0,+1] per 1 SD of tariff_score)

| Outcome | Model | n | Coef. (pp) | SE | p | R² |
|---|---|---|---|---|---|---|
| **vcar_0_1 (primary)** | (2) score only | 479 | +0.55 | 0.23 | 0.019 | 0.012 |
| | (3) score + industry | 479 | +0.29 | 0.24 | 0.239 | 0.270 |
| | (4) score + industry + controls | 470 | +0.23 | 0.24 | 0.337 | 0.305 |
| car_0_1 (OLS market model) | (2) / (3) / (4) | 479 / 479 / 470 | +0.61 / +0.30 / +0.23 | 0.24 / 0.25 / 0.24 | 0.012 / 0.227 / 0.340 | |
| mktadj_0_1 (market-adjusted) | (2) / (3) / (4) | 479 / 479 / 470 | −0.02 / −0.21 / −0.13 | 0.31 / 0.32 / 0.29 | 0.947 / 0.520 / 0.648 | |

Industry alone (model 1) explains 27% of the cross-section of `vcar_0_1`. Correlation of tariff_score with the outcome: 0.110 (vcar), 0.116 (OLS CAR), −0.003 (market-adjusted).

**Reading:** the same as v1. The data fixes moved every coefficient by 0.03 pp or less. The score is only significant without industry controls; within industries there is no evidence of a firm-level tariff-exposure effect, and the market-adjusted measure shows nothing at all. The 95% confidence interval for the primary model (3) runs from −0.19 to +0.76 pp per SD of tariff_score (model 4: −0.24 to +0.70), so the data rule out a negative within-industry effect larger than about 0.2 pp per SD and a positive one larger than about 0.8 pp.

---

## Planned, not yet run
- Hand-label 20 firms high / medium / low from the snippets and report the score's agreement with the labels (A3). **Not done before the full run, as originally planned:** v1 was run first. The labels must still be made from the snippets alone, without looking at the firms' CARs.
- LLM exposure score with a written rubric, on name-masked text; compare it with the keyword score on the hand-labeled sample.
- Industry-adjusted returns (firm minus its FF12 portfolio) as an extra robustness outcome.
- Second event: the Apr 9, 2025 pause.
