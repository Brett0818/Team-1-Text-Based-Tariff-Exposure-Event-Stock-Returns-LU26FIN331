# Response to instructor audits (Checkpoint 2: `02_instructor_audit.md`, Checkpoint 3: `04_instructor_audit.md`)

Each finding is marked **fixed** (with the commit), **disputed** (with the reason), or **disclosed** as a limitation (with where).

---

## A2 · Major · The market-model CAR is mostly a beta estimate (owner: BER328): **fixed**

**What we changed**
- **Primary outcome chosen before the full-sample run, and logged:** `specs_tried.md`, entry **v0c** (dated Nov 30, 2026). The primary outcome is the **Vasicek shrunk-beta market-model CAR** (`vcar_0_1`; also `vcar_m1_1` and `vcar_0_3`). Each OLS beta is shrunk toward 1 with weight σ²_β / (σ²_β + se(β̂)²), so the noisiest betas are corrected most. The settings live in `code/config.py` (`VASICEK_PRIOR_MEAN`, `VASICEK_MIN_PRIOR_VAR`, `PRIMARY_CAR`).
- **Other measures reported as robustness:** the OLS market-model CAR (`car_*`) and the market-adjusted return (`mktadj_*`) sit next to the primary in `outputs/final_dataset.csv`, in `outputs/car_measure_comparison.csv` (correlation of each with `tariff_score`), and in the dashboard's outcome menu.
- **v0b's results line is filled in** (`specs_tried.md`): 10 firms; OLS betas −0.14 to 2.73; market-model vs market-adjusted CAR[0,+1] correlation 0.31; TSLA and JNJ flip sign.
- **Code:** `code/04_event_car.ipynb` now computes each beta's standard error, the Vasicek beta and alpha, and the three CAR measures. A "Checks" cell prints the 3×3 correlation of the measures and lists the firms that still disagree in sign. A new hand check rebuilds every `vcar_0_1` from the OLS CAR as CAR^V = CAR^OLS + (β − β^V)·ΣR_m + (α − α^V)·days, and it must match. Notebook 05 and `app.py` carry the new columns through, and the daily AR paths use the primary beta.
- **Commit:** `<paste commit hash here>`

**Why Vasicek, not the other options** (full reasoning in `specs_tried.md` v0c)
- *Industry-adjusted returns* would subtract the industry-wide tariff hit, which is part of what we are measuring. They would also duplicate the `C(ff12)` fixed effects in our main test (A3). We keep them as a planned robustness check.
- *Blume* shrinks every beta the same way, whatever its precision.
- *Market-adjusted* forces β = 1, which gives low-beta firms (JNJ) a large "abnormal" gain on a −11% day.
- We did **not** pick the measure with the strongest v0 correlation. That would have been the OLS market model (−0.38).

**Disclosed limitation** (also in `specs_tried.md` v0c; to be added to the README threats section)
- On the 10 hand-picked v0 firms the betas are very spread out, so shrinkage weights are close to 1 and Vasicek CARs stay close to the OLS ones. Shrinkage should bite more on the full S&P 500.
- Shrinkage removes the beta-*noise* part of the disagreement, but not true beta differences. TSLA's beta is precisely estimated, and TSLA fell less than a high-beta stock "should" on Apr 3–4. Firms whose sign still differs across measures are listed by `04_event_car.ipynb`, so a reader can see where the conclusion depends on the benchmark.

---

## A1 · Required files missing / README (owner: BCL227)
*(to be filled in by owner)*

## A3 · Keyword score and industry test (owner: Fflores27)
*(to be filled in by owner)*

## A4 · Reproducibility and data details (owner: BCL227)
*(to be filled in by owner)*

## A5 · v0 sample picked on expected exposure (owner: BCL227)
*(to be filled in by owner)*

## B1 · No v1 · B2 · `requirements.txt` install fails · B3 · README deleted
*(to be filled in)*
