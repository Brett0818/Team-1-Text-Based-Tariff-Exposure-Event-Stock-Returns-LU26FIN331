# Response to instructor audits

Covers the Checkpoint 2 audit (`02_instructor_audit.md`, findings A1–A5) and the Checkpoint 3 audit (`04_instructor_audit.md`, findings B1–B3). All fixes are in the pull request **"Final fixes before presentation"** (branch `final-fixes`), merged into `main` on Dec 1, 2026. Each finding is marked **fixed**, **disputed**, or **disclosed** as a limitation, with where.

We are late on both responses (the CP2 response was due Nov 21) and say so plainly.

---

## A1 · Required files missing; README described three ideas: **fixed**
- `README.md` restored and rewritten for this project: the question, a pipeline table, run steps (`pip install -r requirements.txt`, `export SEC_EMAIL=…`, `python run_all.py`, `streamlit run app.py`), the dashboard URL and a **Threats to validity** section (which includes A2 and A3).
- `PROPOSAL.md` added (the submitted PDF is kept as `docs/proposal_submitted.pdf`).
- `Status` renamed to `STATUS.md`, with a current-status section above the Checkpoint 1 memo.
- `audits/01_self_audit.md` added. It is late and dated.

## A2 · The market-model CAR is mostly a beta estimate: **fixed**, with a disclosed limitation
- **Primary outcome fixed before any full-sample results:** `specs_tried.md`, entry v0c. It is the **Vasicek shrunk-beta market-model CAR** (`vcar_0_1`). Each OLS beta is shrunk toward 1 with weight σ²_β / (σ²_β + se(β̂)²), so the noisiest betas move most. Settings are in `code/config.py`.
- **Robustness always reported:** the OLS market-model CAR (`car_*`) and the market-adjusted return (`mktadj_*`), in `outputs/final_dataset.csv`, `outputs/car_measure_comparison.csv`, `outputs/regression_table.csv` and the dashboard's outcome menu.
- **v0b's results line filled in:** 10 firms; OLS betas −0.14 to 2.73; market-model vs. market-adjusted CAR[0,+1] correlation 0.31; TSLA and JNJ flip sign.
- **Code:** `04_event_car` computes beta standard errors, Vasicek betas, all three CARs, a comparison table, a list of sign disagreements, and a hand check rebuilding every `vcar_0_1` from the OLS CAR.
- **Why not the alternatives:** industry-adjusted returns subtract the industry-wide tariff hit we want to measure and duplicate the FF12 fixed effects in the main test (kept as planned robustness). Blume ignores each beta's precision. Market-adjusted forces β = 1. We did not pick the measure with the strongest v0 correlation (that would have been the OLS model, −0.38).
- **Rerun results** (`specs_tried.md`, v0c Results): Vasicek betas −0.13 to 2.54 (OLS −0.14 to 2.73); Vasicek vs. market-adjusted CAR correlation 0.36 (OLS vs. market-adjusted 0.31); sign still differs for TSLA, JNJ and TGT.
- **Disclosed** (README threat 1; `specs_tried.md` v0c): on 10 firms the cross-sectional beta spread is wide, so shrinkage is mild. Shrinkage removes beta noise, not true beta differences, and TSLA remains benchmark-sensitive.

## A3 · Make sure the score measures import exposure; test it against industry: **partly fixed**, rest disclosed
- **Fixed:** the patent phrase ("import or offer for sale / import or sell") is counted and subtracted from `import_score` (`03_score_text`, with a unit test).
- **Fixed:** new `china_supply_score`, which counts China mentions only when a sourcing word is within 150 characters. The old `china_score` is kept for comparison.
- **Fixed:** `filed_after_election` (10-K filed on or after Nov 5, 2024) is built in `05` and is a control in regression model (4).
- **Fixed:** the industry test is pre-registered and coded in `06_regressions`: CAR ~ C(ff12) against CAR ~ z(score) + C(ff12), with HC1 SEs, on all three outcomes. Output: `outputs/regression_table.csv`; it is also shown in the dashboard.
- **What it showed on v0:** supply-side China counts differ sharply from raw counts (AAPL 6.72 → 1.06; COST 2.35 → 0), which confirms the audit's point. Main test on 10 firms: b = −3.0 pp per SD with FF12 effects, p = 0.30. Not a result.
- **Not done, disclosed:** we did not restrict counts to Item 1A/Item 7. We used the supply-context rule instead. Hand labels for 20 firms are not done yet (`specs_tried.md`, "Planned"). The LLM score with name masking is not started.

## A4 · Reproducibility and data details: **fixed**
- `requirements.txt` pinned to exact versions, with the broken first line removed (see B2).
- `tenk_manifest.csv` has a `sha256` column for each 10-K file (`01_download_edgar`).
- Share-count dates disclosed in README threat 6 (`shares_source` says cover page or weighted-average basic).

## A5 · The v0 sample was picked on expected exposure: **disclosed**; full sample is the next step
- The pilot remains 10 hand-picked firms, and every chart and table says it is not evidence (dashboard banner, README threat 5, the slides).
- Plan: S&P 500 members as of March 2025 from a pinned Wikipedia revision, with CIKs from the same table, logging delisted and renamed firms instead of dropping them.

## B1 · No v1, no code or output changes since Checkpoint 2: **partly fixed**
- Code, outputs and documentation all changed in the final-fixes PR (A1–A4 above).
- The full S&P 500 run is not done: see A5.

## B2 · `pip install -r requirements.txt` fails: **fixed**
- The literal `pip freeze > requirements.txt` line is removed and versions are pinned. The `Pip check` file is removed; its venv steps are now in the README's "How to run it". Verified by installing from the file in a fresh Colab runtime and running `run_all.py`.

## B3 · README deleted; replacement described the old v0: **fixed**
- `README.md` restored (see A1). The outdated `project_readme.md` and `VO_end_to_end.ipynb` moved to `dev/` and are marked as not part of the pipeline.
