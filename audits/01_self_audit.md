# Self-audit: Team 1 (Text-Based Tariff Exposure)

**Written:** Dec 1, 2026, before the in-class presentation. **This is late:** it was due with Checkpoint 2 (Nov 14). It audits the repo after the fixes in `audits/05_audit_response.md`, using the checklist at the top of `00_PROJECT_SEEDS` and a skeptical review of our own code.

| Check | Result | Evidence |
|---|---|---|
| Reruns from scratch | ✅ on the v0 sample | `pip install -r requirements.txt` then `python run_all.py` (with `SEC_EMAIL` set) runs notebooks 01–06 in Colab |
| Inputs have provenance | ✅ | Accession, URL, filing date, download time and SHA-256 for each 10-K (`tenk_manifest.csv`); yfinance version and pull time (`prices_download_log.csv`) |
| Keys unique, merges validated | ✅ | `is_unique` asserts; `validate="1:1"` on every merge in `05_build_dataset` |
| No look-ahead | ✅ | 10-K filing date < 2025-04-02 asserted; estimation window ends at day −11; day 0 = Apr 3 (announcement after the close) |
| No survivorship | ⚠️ | v0 is 10 hand-picked firms. Full sample: S&P 500 as of March 2025 with CIKs as of that date (not yet run) |
| LLM leakage | n/a | Keyword score only. The planned LLM score uses name-masked text |
| `specs_tried.md` complete | ✅ | v0a, v0b and v0c, with dates and reasons; primary outcome and main test fixed before the full sample |
| Magnitudes discussed | ⚠️ | A beta error of 0.1 moves a CAR by ~1.1 pp; the CAR spread across firms is −13% to +13%. Regression magnitudes are only meaningful on the full sample |
| Hand checks | ✅ | AAPL CAR (04), every Vasicek CAR (04), NKE market cap and tariff score (05), regression slope (06) |
| Threats to validity | ✅ | README "Threats to validity" section |
| Every number traces to `outputs/` | ✅ | The dashboard reads only `outputs/` and `data/processed/`; the slides take their numbers from `outputs/final_dataset.csv` |

## What a skeptical reviewer would attack first

1. **The outcome measure.** On a −10.8% market day, the CAR depends heavily on beta. We fixed the primary outcome (Vasicek) in advance and always show the other two measures. TSLA remains benchmark-sensitive because its high beta is real, not noise.
2. **Whether the score measures imports.** It is a keyword count. We removed patent boilerplate and added a supply-side China score, but we have not yet hand-labeled firms to validate it.
3. **Sample size.** Ten firms cannot test the hypothesis. Every chart and the regression table say so.
