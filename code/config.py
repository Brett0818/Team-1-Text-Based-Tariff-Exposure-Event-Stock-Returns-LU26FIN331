"""
Shared settings for the whole pipeline.

Every notebook in code/ imports this file, so a change here (e.g., adding
tickers or changing the event window) flows through the entire project.
"""
import os
from pathlib import Path

# ----------------------------------------------------------------------------
# Paths (all relative to the repo root, so the code runs on any computer)
# ----------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent

EDGAR_DIR = ROOT / "data" / "raw" / "edgar_tariffs"      # raw 10-K HTML (git-ignored)
MARKET_DIR = ROOT / "data" / "raw" / "market_data"       # raw prices (git-ignored)
PROCESSED_DIR = ROOT / "data" / "processed"              # small intermediate CSVs
OUTPUT_DIR = ROOT / "outputs"                            # final tables and figures

MANIFEST_CSV = PROCESSED_DIR / "tenk_manifest.csv"
DOWNLOAD_PROBLEMS_CSV = PROCESSED_DIR / "download_problems.csv"
PRICES_CSV = MARKET_DIR / "daily_prices.csv"
SCORES_CSV = PROCESSED_DIR / "filing_scores.csv"
CAR_CSV = PROCESSED_DIR / "event_car.csv"
DAILY_AR_CSV = PROCESSED_DIR / "daily_abnormal_returns.csv"
FINAL_CSV = OUTPUT_DIR / "final_dataset.csv"

# ----------------------------------------------------------------------------
# SEC requires a real contact email in every request, or it blocks you.
# Do NOT type your email here (this repo is public). Set it in Colab with:
#     %env SEC_EMAIL=yourname@lehigh.edu
# ----------------------------------------------------------------------------
SEC_EMAIL = os.environ.get("SEC_EMAIL", "")
SEC_HEADERS = {"User-Agent": f"Lehigh FIN331 Team1 research {SEC_EMAIL}"}

# ----------------------------------------------------------------------------
# v0 sample: 10 firms chosen to span high and low expected tariff exposure.
#   Expected high: consumer goods imported from Asia (AAPL, NKE, BBY, TGT, COST)
#   Expected mixed: manufacturers (CAT, TSLA)
#   Expected low: software, pharma, energy (MSFT, JNJ, XOM)
# ----------------------------------------------------------------------------
V0_TICKERS = ["AAPL", "NKE", "BBY", "TGT", "COST", "CAT", "TSLA", "MSFT", "JNJ", "XOM"]

# ----------------------------------------------------------------------------
# SAMPLE: "sp500" (v1, the full sample) or "v0" (the 10-firm pilot).
#   sp500 = S&P 500 members as of March 31, 2025, from a PINNED Wikipedia revision (audit A5),
#   built by code/00_build_sample.ipynb. Its CIK column gives point-in-time SEC IDs, so we do not
#   rely on SEC's CURRENT ticker list (which maps some tickers to newer registrants, e.g. XOM).
#   Tickers use "-" for share classes (BRK.B -> BRK-B), as SEC and Yahoo do.
# ----------------------------------------------------------------------------
SAMPLE = os.environ.get("SAMPLE", "sp500")
if SAMPLE not in ("sp500", "v0"):
    raise ValueError(f"SAMPLE must be 'sp500' or 'v0', not {SAMPLE!r}")
SP500_WIKI_REVID = 1283349047          # "List of S&P 500 companies", saved 2025-03-31 23:44 UTC
SP500_CSV = Path(__file__).resolve().parent.parent / "data" / "processed" / "sp500_constituents_2025-03.csv"

if SAMPLE == "sp500" and SP500_CSV.exists():
    import csv as _csv
    with open(SP500_CSV, newline="") as _f:
        _rows = list(_csv.DictReader(_f))
    TICKERS = [r["ticker"] for r in _rows]
    PIT_CIK = {r["ticker"]: r["cik"] for r in _rows}
    PIT_CIK_SOURCE = f"Wikipedia S&P 500 list, revision {SP500_WIKI_REVID} (2025-03-31)"
elif SAMPLE == "sp500" and not os.environ.get("BUILDING_SAMPLE"):
    # Fail loudly. Falling back to the 10 pilot firms here once produced pilot
    # results from a run that was meant to be the full sample (specs_tried.md, v1).
    raise FileNotFoundError(
        f"SAMPLE=sp500 but {SP500_CSV} does not exist. Run code/00_build_sample.ipynb "
        "first (python run_all.py does this), or set SAMPLE=v0 for the 10-firm pilot."
    )
else:                                  # v0 pilot, or 00_build_sample building the list
    TICKERS = V0_TICKERS
    PIT_CIK, PIT_CIK_SOURCE = {}, ""
MARKET = "SPY"  # benchmark for the market model

# Point-in-time CIK fixes. SEC's ticker->CIK list is CURRENT, so a ticker can now point to a
# different (newer) registrant than the one that existed in early 2025. Pin the historical CIK here.
#   XOM: SEC's current list maps XOM to CIK 0002115436 (a new registrant with no pre-2025 10-K).
#        ExxonMobil's historical CIK, which filed the 10-K on 2025-02-19, is 0000034088.
CIK_OVERRIDES = {"XOM": "0000034088"}

# ----------------------------------------------------------------------------
# Data-quality rules (v1b, Dec 8, 2026). Added AFTER the v1 full-sample run because of
# problems found in its output; logged in specs_tried.md. None of them looks at CARs or scores.
# ----------------------------------------------------------------------------
# Price series that are not the firm's own 2023-2025 history. Dropped in 04 and logged.
PRICE_EXCLUSIONS = {
    "PARA": "Yahoo's PARA series is not Paramount Global's own history (v1: implied market cap "
            "$142 trillion, 11.7% daily pre-event volatility; ticker likely changed after the 2025 "
            "Paramount-Skydance merger)",
}
# The S&P 500 list has two share classes for some firms (GOOGL/GOOG, FOXA/FOX, NWSA/NWS): same 10-K,
# same score, nearly the same returns, so counting both overstates n. Keep ONE class per CIK, the one
# with the higher median daily dollar volume over the estimation window. Applied in 04.
ONE_CLASS_PER_CIK = True
# Plausibility screen: 05 stops with an error if any firm breaks it.
MAX_MARKET_CAP_MUSD = 5_000_000   # $5 trillion, above any US firm in April 2025
MAX_PRE_EVENT_VOL = 0.10          # 10% daily return SD over days -60..-1

# ----------------------------------------------------------------------------
# Event timing
#   "Liberation Day" tariffs were announced Wed Apr 2, 2025 AFTER the close.
#   So the first trading day that could react is Thu Apr 3, 2025 = day 0.
#   The 90-day pause was announced midday Wed Apr 9, 2025 = day +4,
#   so windows ending at day +3 (Tue Apr 8) are not contaminated by the pause.
# ----------------------------------------------------------------------------
ANNOUNCEMENT_DATE = "2025-04-02"
EVENT_DAY0 = "2025-04-03"
TENK_CUTOFF = "2025-04-02"   # a 10-K counts only if filed STRICTLY before this date

PRICE_START = "2023-10-01"   # leaves room for the ~1-year estimation window
PRICE_END = "2025-04-30"     # yfinance end date is exclusive

# Market model estimation window, in trading days relative to day 0.
# v0a used -130..-11 (about 6 months): betas were unstable (JNJ -0.14, TSLA 2.94). See specs_tried.md.
# v0b uses about one year, the standard choice in event studies.
EST_START, EST_END = -260, -11
MIN_EST_OBS = 200
VOL_WINDOW = 60              # pre-event volatility: daily returns over days -60..-1

# ----------------------------------------------------------------------------
# PRIMARY OUTCOME (v0c, decided Nov 30, 2026, BEFORE any full-sample results; see specs_tried.md)
#   On Apr 3-4 SPY fell ~10.8%, so a market-model CAR moves ~1.1 pp per 0.1 of beta error
#   (instructor audit, finding A2). We therefore use a Vasicek (1973) shrunk beta:
#       beta_V = w * beta_OLS + (1 - w) * prior_mean,   w = prior_var / (prior_var + se(beta_OLS)^2)
#   Noisy betas (large standard error) are pulled harder toward the prior.
#   prior_mean = 1 (the value-weighted market beta; does not depend on which firms are sampled)
#   prior_var  = cross-sectional variance of OLS betas minus the average se^2 (the part of the
#                spread that is real, not estimation noise), floored at VASICEK_MIN_PRIOR_VAR.
#   Robustness (always reported next to the primary): raw OLS market-model CAR (car_*) and
#   market-adjusted return (mktadj_*, stock minus SPY).
# ----------------------------------------------------------------------------
VASICEK_PRIOR_MEAN = 1.0
VASICEK_MIN_PRIOR_VAR = 0.01
PRIMARY_CAR = "vcar_0_1"     # Vasicek market-model CAR, Apr 3-4
ROBUSTNESS_CARS = ["car_0_1", "mktadj_0_1"]

# Event windows (inclusive, trading days). car_0_1 = Apr 3-4 is the main test.
CAR_WINDOWS = {
    "car_0_1": (0, 1),       # main: Apr 3 - Apr 4
    "car_m1_1": (-1, 1),     # robustness: Apr 2 - Apr 4
    "car_0_3": (0, 3),       # robustness: Apr 3 - Apr 8 (ends before the pause)
}

# Pre-event window for daily abnormal-return paths (used by the dashboard)
AR_PATH_WINDOW = (-10, 3)
