"""
Dashboard: Text-Based Tariff Exposure & Liberation Day Stock Returns (FIN 331, Team 1)

Run locally:   streamlit run app.py
Reads ONLY files the pipeline writes (run_all.py), so every number shown traces to outputs/ or data/processed/.
Nothing here re-estimates the main results: the regression numbers come from outputs/regression_table.csv.
The within-industry scatter and the quintile chart are descriptive views of outputs/final_dataset.csv.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parent
FINAL_CSV = ROOT / "outputs" / "final_dataset.csv"
AR_CSV = ROOT / "data" / "processed" / "daily_abnormal_returns.csv"
LOG_CSV = ROOT / "outputs" / "sample_log.csv"
REG_CSV = ROOT / "outputs" / "regression_table.csv"
SNIP_CSV = ROOT / "outputs" / "keyword_snippets_sample.csv"
SP500_CSV = ROOT / "data" / "processed" / "sp500_constituents_2025-03.csv"
REPO_URL = "https://github.com/Brett0818/Team-1-Text-Based-Tariff-Exposure-Event-Stock-Returns-LU26FIN331"

# Colors (validated categorical slots 1-2; neutral gray for reference lines and secondary marks)
BLUE, ORANGE, GRAY = "#2a78d6", "#eb6834", "#8a8984"
Z95 = 1.96  # HC1 standard errors are asymptotic (statsmodels uses the normal distribution for them)

SCORES = {
    "Tariff exposure score": "tariff_score",
    "Import dependency score": "import_score",
    "China mention score": "china_score",
    "China supply-side score": "china_supply_score",
}
WINDOWS = {
    "CAR [0,+1]: Apr 3–4, Vasicek beta (primary)": "vcar_0_1",
    "CAR [−1,+1]: Apr 2–4, Vasicek beta": "vcar_m1_1",
    "CAR [0,+3]: Apr 3–8, Vasicek beta (before the pause)": "vcar_0_3",
    "CAR [0,+1]: Apr 3–4, OLS beta (robustness)": "car_0_1",
    "CAR [−1,+1]: Apr 2–4, OLS beta": "car_m1_1",
    "CAR [0,+3]: Apr 3–8, OLS beta": "car_0_3",
    "Market-adjusted [0,+1]: Apr 3–4 (robustness)": "mktadj_0_1",
}
OUTCOMES = {"vcar_0_1": "Vasicek CAR (primary)", "car_0_1": "OLS market-model CAR", "mktadj_0_1": "Market-adjusted"}
MODELS = {
    "(2) score only": "Score only",
    "(3) score + industry": "Score + industry",
    "(4) score + industry + controls": "Score + industry + controls",
}
FF12_NAMES = {
    "NoDur": "Consumer nondurables", "Durbl": "Consumer durables", "Manuf": "Manufacturing",
    "Enrgy": "Energy", "Chems": "Chemicals", "BusEq": "Business equipment & tech",
    "Telcm": "Telecom", "Utils": "Utilities", "Shops": "Retail & wholesale",
    "Hlth": "Healthcare", "Money": "Finance", "Other": "Other",
}
SNIP_NAMES = {
    "tariff": "Tariff", "trade_policy": "Trade policy", "duties": "Import/customs duties",
    "section_301_232": "Section 301/232", "import_words": "Import", "foreign_suppliers": "Foreign suppliers",
    "contract_mfg": "Contract manufacturing", "china": "China",
}

st.set_page_config(page_title="Tariff Exposure & Liberation Day", layout="wide")


def opt_csv(path):
    return pd.read_csv(path) if path.exists() else None


@st.cache_data
def load():
    df = pd.read_csv(FINAL_CSV)
    df["industry"] = df["ff12_industry"].map(FF12_NAMES).fillna(df["ff12_industry"])
    df["size_tier"] = pd.qcut(df["market_cap_musd"].rank(method="first"), 3,
                              labels=["Small", "Mid", "Large"]).astype(object).where(df["market_cap_musd"].notna(),
                                                                                     "Unknown")
    return df, opt_csv(AR_CSV), opt_csv(LOG_CSV), opt_csv(REG_CSV), opt_csv(SNIP_CSV), opt_csv(SP500_CSV)


def base_layout(fig, height, **kw):
    fig.update_layout(height=height, margin=dict(t=30, l=10, r=10, b=10), plot_bgcolor="rgba(0,0,0,0)",
                      **kw)
    fig.update_xaxes(gridcolor="rgba(138,137,132,0.2)", zeroline=False)
    fig.update_yaxes(gridcolor="rgba(138,137,132,0.2)", zeroline=False)
    return fig


def coef_rows(reg):
    """Rows of the regression table that have a score coefficient, with 95% CIs."""
    r = reg.dropna(subset=["b_score_pp_per_sd"]).copy()
    r["lo"] = r["b_score_pp_per_sd"] - Z95 * r["se_hc1"]
    r["hi"] = r["b_score_pp_per_sd"] + Z95 * r["se_hc1"]
    return r


if not FINAL_CSV.exists():
    st.error("No data yet. Run `python run_all.py` first: it creates outputs/final_dataset.csv.")
    st.stop()

df, ar, log, reg, snips, sp = load()
PILOT = len(df) < 50

# ---------------------------------------------------------------- header
st.title("Who lost on Liberation Day?")
st.markdown("##### Firm-level tariff exposure measured from 10-K text, and the stock market's reaction to the "
            "April 2, 2025 tariff announcement")
if PILOT:
    st.warning(f"**v0 pilot: {len(df)} hand-picked firms.** This version shows that the pipeline works end to end. "
               "The charts are not evidence for or against the hypothesis.")
else:
    st.info(f"**Sample: {len(df)} S&P 500 members as of March 31, 2025** with a 10-K filed before Apr 2, 2025 and "
            "complete prices. The *Sample* tab lists every member that is missing, and why.")

tab_intro, tab_results, tab_ind, tab_firm, tab_sample, tab_method = st.tabs(
    ["Overview", "Results", "Industries", "Firm lookup", "Sample & data", "Method"])

# ---------------------------------------------------------------- overview
with tab_intro:
    st.subheader("The question")
    st.markdown(
        "On **April 2, 2025, after the market closed**, the US announced sweeping tariffs on almost all imports, "
        "and SPY fell about 10.8% over the next two trading days. Did firms that described more tariff and import "
        "exposure in their **own pre-announcement 10-K** lose more value on Apr 3–4, **beyond what their industry "
        "alone would predict**?"
    )

    prim = None
    if reg is not None:
        cr = coef_rows(reg)
        prim = cr[cr["outcome"] == "vcar_0_1"].set_index("model")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Firms in sample", len(df))
    c2.metric("Average CAR, Apr 3–4", f"{df['vcar_0_1'].mean() * 100:.1f}%",
              help="Vasicek market-model CAR [0,+1], the primary outcome. Negative = fell more than its beta implies.")
    if prim is not None and "(2) score only" in prim.index and "(3) score + industry" in prim.index:
        a, b = prim.loc["(2) score only"], prim.loc["(3) score + industry"]
        c3.metric("Score effect, no controls", f"{a['b_score_pp_per_sd']:+.2f} pp",
                  help=f"Per 1 SD of tariff score. p = {a['p_value']:.3f}, n = {int(a['n'])}.")
        c4.metric("Score effect within industry", f"{b['b_score_pp_per_sd']:+.2f} pp",
                  help=f"95% CI {b['lo']:+.2f} to {b['hi']:+.2f} pp. p = {b['p_value']:.3f}, n = {int(b['n'])}.")

        st.subheader("What we found")
        sig_a = "significant" if a["p_value"] < 0.05 else "not significant"
        sig_b = "still significant" if b["p_value"] < 0.05 else "no longer significant"
        sign_note = (" Note the sign: higher-exposure firms did slightly *better*, not worse."
                     if a["b_score_pp_per_sd"] > 0 else "")
        bullets = [
            f"**Across all firms, the score is {sig_a}** ({a['b_score_pp_per_sd']:+.2f} pp of CAR per 1 SD, "
            f"p = {a['p_value']:.3f}).{sign_note}",
            f"**Within industries it is {sig_b}** ({b['b_score_pp_per_sd']:+.2f} pp, 95% CI {b['lo']:+.2f} to "
            f"{b['hi']:+.2f}, p = {b['p_value']:.3f}). Compare the two: the gap shows how much of the raw "
            "relationship is *which industries* scored high. See the *Industries* tab.",
            f"**What the interval rules out:** within industries, effects below {b['lo']:+.2f} pp or above "
            f"{b['hi']:+.2f} pp per SD of exposure are outside the 95% confidence interval.",
        ]
        mk = cr[(cr["outcome"] == "mktadj_0_1")]
        if len(mk):
            bullets.append(f"**Market-adjusted returns** (no beta): smallest p-value across specifications is "
                           f"{mk['p_value'].min():.2f}, so any score effect depends on the beta adjustment.")
        st.markdown("\n".join("- " + x for x in bullets))

        st.subheader("The score coefficient across specifications")
        st.caption("Change in CAR [0,+1] (percentage points) for a 1-SD higher tariff score, with 95% confidence "
                   "intervals (HC1 robust SEs). Source: outputs/regression_table.csv.")
        fig = go.Figure()
        fig.add_vline(x=0, line_color=GRAY, line_width=1)
        cr = cr[cr["model"].isin(MODELS)]
        pos = {m: i for i, m in enumerate(list(MODELS)[::-1])}  # top row = score only
        for oc, color, off in [("vcar_0_1", BLUE, 0.22), ("car_0_1", ORANGE, 0.0), ("mktadj_0_1", GRAY, -0.22)]:
            r = cr[cr["outcome"] == oc]
            fig.add_trace(go.Scatter(
                x=r["b_score_pp_per_sd"], y=r["model"].map(pos) + off, mode="markers", name=OUTCOMES[oc],
                text=r["model"].map(MODELS),
                marker=dict(size=10, color=color, line=dict(color="white", width=2)),
                error_x=dict(type="data", symmetric=False, array=r["hi"] - r["b_score_pp_per_sd"],
                             arrayminus=r["b_score_pp_per_sd"] - r["lo"], color=color, thickness=2, width=0),
                customdata=np.stack([r["lo"], r["hi"], r["p_value"], r["n"]], axis=-1),
                hovertemplate=f"<b>{OUTCOMES[oc]}</b><br>%{{text}}<br>b = %{{x:+.2f}} pp "
                              "(95% CI %{customdata[0]:+.2f} to %{customdata[1]:+.2f})<br>"
                              "p = %{customdata[2]:.3f} · n = %{customdata[3]:.0f}<extra></extra>"))
        base_layout(fig, 340, xaxis_title="pp of CAR per 1 SD of tariff score",
                    yaxis=dict(tickvals=list(pos.values()), ticktext=[MODELS[m] for m in pos],
                               range=[-0.6, len(pos) - 0.4], showgrid=False),
                    legend=dict(orientation="h", y=1.15, x=0))
        st.plotly_chart(fig, width="stretch")

    st.subheader("Who would use the answer")
    st.markdown(
        "- **Macro strategists and portfolio managers:** a screen, built from public filings, that flags which "
        "holdings are exposed before the next trade-policy shock.\n"
        "- **Corporate risk officers and CFOs:** a benchmark of their own firm's disclosed exposure against peers.\n"
        "Our result says that, for this event, the screen adds little beyond knowing the firm's industry."
    )

# ---------------------------------------------------------------- results
with tab_results:
    f1, f2, f3, f4 = st.columns([1.3, 1.3, 1.6, 1.2])
    score_label = f1.selectbox("Exposure measure", list(SCORES))
    window_label = f2.selectbox("Return window", list(WINDOWS))
    industries = sorted(df["industry"].unique())
    pick_ind = f3.multiselect("Industry", industries, default=industries)
    tiers = [t for t in ["Small", "Mid", "Large", "Unknown"] if t in set(df["size_tier"])]
    pick_size = f4.multiselect("Size (within sample)", tiers, default=tiers)
    within = st.toggle("Within-industry view: subtract each industry's average score and return",
                       help="This is what the industry fixed effects in models (3) and (4) do. A pattern that "
                            "survives this view is a difference between firms in the same industry.")

    xcol, ycol = SCORES[score_label], WINDOWS[window_label]
    d = df[df["industry"].isin(pick_ind) & df["size_tier"].isin(pick_size)].dropna(subset=[xcol, ycol]).copy()
    d["x"], d["y_pct"] = d[xcol], d[ycol] * 100
    if within:
        d["x"] = d["x"] - d.groupby("industry")["x"].transform("mean")
        d["y_pct"] = d["y_pct"] - d.groupby("industry")["y_pct"].transform("mean")
    x_title = f"{score_label} (per 10,000 words{', minus industry average' if within else ''})"
    y_title = f"{window_label.split(':')[0]} (%{', minus industry average' if within else ''})"

    if len(d) < 2:
        st.info("Select at least two firms to plot.")
    else:
        fig = go.Figure()
        fig.add_hline(y=0, line_color=GRAY, line_width=1)
        if d["x"].nunique() > 1:
            slope, intercept = np.polyfit(d["x"], d["y_pct"], 1)
            xs = np.linspace(d["x"].min(), d["x"].max(), 50)
            fig.add_trace(go.Scatter(x=xs, y=intercept + slope * xs, mode="lines", name="Best-fit line",
                                     line=dict(color=GRAY, width=2, dash="dash"), hoverinfo="skip"))
        small = len(d) <= 30
        fig.add_trace(go.Scatter(
            x=d["x"], y=d["y_pct"], mode="markers+text" if small else "markers", text=d["ticker"],
            textposition="top center",
            marker=dict(size=12 if small else 8, color=BLUE, opacity=0.75, line=dict(color="white", width=1)),
            name="Firm",
            customdata=np.stack([d["company"], d["industry"], d["market_cap_musd"] / 1000], axis=-1),
            hovertemplate="<b>%{text}</b> · %{customdata[0]}<br>%{customdata[1]}<br>"
                          "x: %{x:.2f}<br>y: %{y:.2f}%<br>Market cap: $%{customdata[2]:,.0f}B<extra></extra>",
        ))
        base_layout(fig, 500, showlegend=False, xaxis_title=x_title, yaxis_title=y_title)
        st.plotly_chart(fig, width="stretch")
        corr = d["x"].corr(d["y_pct"])
        note = (" With this few firms, a correlation means little." if len(d) < 30 else
                " Descriptive only: the tested estimates, with robust SEs and controls, are in the table below.")
        st.caption(f"n = {len(d)} firms · correlation = {'n/a' if pd.isna(corr) else f'{corr:.2f}'}.{note}")

        if len(d) >= 25:
            st.subheader("Average return by exposure quintile")
            st.caption("Firms sorted into five equal groups by the selected score (after the within-industry "
                       "adjustment if it is on). Bars are 95% confidence intervals for each group's mean.")
            d["q"] = pd.qcut(d["x"].rank(method="first"), 5, labels=["Q1 (lowest)", "Q2", "Q3", "Q4", "Q5 (highest)"])
            q = d.groupby("q", observed=True)["y_pct"].agg(["mean", "std", "count"]).reset_index()
            q["half"] = Z95 * q["std"] / np.sqrt(q["count"])
            fig_q = go.Figure()
            fig_q.add_hline(y=0, line_color=GRAY, line_width=1)
            fig_q.add_trace(go.Scatter(
                x=q["q"].astype(str), y=q["mean"], mode="markers",
                marker=dict(size=11, color=BLUE, line=dict(color="white", width=2)),
                error_y=dict(type="data", array=q["half"], color=BLUE, thickness=2, width=6),
                customdata=np.stack([q["half"], q["count"]], axis=-1),
                hovertemplate="%{x}<br>Mean: %{y:.2f}% ± %{customdata[0]:.2f}<br>n = %{customdata[1]:.0f}"
                              "<extra></extra>"))
            base_layout(fig_q, 320, showlegend=False, xaxis_title=f"{score_label} quintile", yaxis_title=y_title)
            st.plotly_chart(fig_q, width="stretch")

    if ar is not None and len(d) >= 2:
        st.subheader("Average cumulative abnormal return around the announcement")
        st.caption("Firms split at the median of the selected score (within the current filters). Vasicek-beta "
                   "abnormal returns. Day 0 = Apr 3, 2025.")
        med = d[xcol].median()
        grp = d.assign(group=np.where(d[xcol] > med, "Above-median exposure", "Below-median exposure"))[["ticker", "group"]]
        a = ar.merge(grp, on="ticker", how="inner")
        if a["group"].nunique() == 2:
            path = a.groupby(["group", "event_day"])["car_cum"].mean().reset_index()
            fig2 = go.Figure()
            fig2.add_hline(y=0, line_color=GRAY, line_width=1)
            fig2.add_vline(x=-0.5, line_color=GRAY, line_width=1, line_dash="dot",
                           annotation_text="Announcement (after close Apr 2)", annotation_position="top left")
            for name, color in [("Above-median exposure", ORANGE), ("Below-median exposure", BLUE)]:
                p = path[path["group"] == name]
                fig2.add_trace(go.Scatter(x=p["event_day"], y=p["car_cum"] * 100, mode="lines+markers", name=name,
                                          line=dict(color=color, width=2), marker=dict(size=8),
                                          hovertemplate=name + "<br>Day %{x}: %{y:.2f}%<extra></extra>"))
            base_layout(fig2, 360, hovermode="x unified", xaxis_title="Trading days relative to Apr 3, 2025",
                        yaxis_title="Average cumulative abnormal return (%)",
                        legend=dict(orientation="h", y=1.12, x=0))
            st.plotly_chart(fig2, width="stretch")
        else:
            st.info("Need firms on both sides of the median to draw this chart.")

    if reg is not None:
        st.subheader("Regression table: does the exposure score beat industry alone?")
        st.caption("OLS with HC1 robust standard errors. b = change in CAR (percentage points) for a 1-SD higher "
                   "tariff score. Model (1) is industry only, so it has no b. Specs: code/06_regressions.ipynb. "
                   "These numbers use the full sample and ignore the filters above.")
        t = reg.copy()
        t["ci"] = np.where(t["b_score_pp_per_sd"].notna(),
                           (t["b_score_pp_per_sd"] - Z95 * t["se_hc1"]).map("{:+.2f}".format) + " to " +
                           (t["b_score_pp_per_sd"] + Z95 * t["se_hc1"]).map("{:+.2f}".format), "")
        t["outcome"] = t["outcome"].map(OUTCOMES).fillna(t["outcome"])
        cols = [c for c in ["outcome", "model", "n", "b_score_pp_per_sd", "se_hc1", "ci", "p_value", "r2", "adj_r2",
                            "note"] if c in t]
        st.dataframe(t[cols], hide_index=True, width="stretch", column_config={
            "outcome": "Outcome", "model": "Model", "n": "n",
            "b_score_pp_per_sd": st.column_config.NumberColumn("b (pp per SD)", format="%.2f"),
            "se_hc1": st.column_config.NumberColumn("Robust SE", format="%.2f"),
            "ci": "95% CI",
            "p_value": st.column_config.NumberColumn("p-value", format="%.3f"),
            "r2": st.column_config.NumberColumn("R²", format="%.2f"),
            "adj_r2": st.column_config.NumberColumn("Adj. R²", format="%.2f"),
            "note": "Note",
        })

# ---------------------------------------------------------------- industries
with tab_ind:
    st.markdown("Industry fixed effects (models 3 and 4) remove every difference **between** industries. This tab "
                "shows those between-industry differences, so you can see how much of the raw score-return "
                "relationship comes from which industries scored high, rather than from firms within an industry.")
    ic1, ic2 = st.columns(2)
    i_score = ic1.selectbox("Exposure measure", list(SCORES), key="ind_score")
    i_win = ic2.selectbox("Return window", list(WINDOWS), key="ind_win")
    xs_, ys_ = SCORES[i_score], WINDOWS[i_win]
    g = df.dropna(subset=[xs_, ys_]).groupby("industry")
    ind = pd.DataFrame({
        "n": g.size(),
        "mean_score": g[xs_].mean(),
        "mean_car": g[ys_].mean() * 100,
        "within_corr": g.apply(lambda z: z[xs_].corr(z[ys_]) if len(z) >= 5 else np.nan),
    }).reset_index().sort_values("mean_car")

    st.subheader("Industry averages: exposure score vs. return")
    st.caption("One dot per Fama-French 12 industry; dot size = number of firms. The dashed line is the n-weighted "
               "fit across industries. Compare its slope with the within-industry view on the *Results* tab.")
    fig_i = go.Figure()
    fig_i.add_hline(y=0, line_color=GRAY, line_width=1)
    if len(ind) > 1:
        sl, ic = np.polyfit(ind["mean_score"], ind["mean_car"], 1, w=np.sqrt(ind["n"]))
        xx = np.linspace(ind["mean_score"].min(), ind["mean_score"].max(), 20)
        fig_i.add_trace(go.Scatter(x=xx, y=ic + sl * xx, mode="lines", line=dict(color=GRAY, width=2, dash="dash"),
                                   hoverinfo="skip"))
    fig_i.add_trace(go.Scatter(
        x=ind["mean_score"], y=ind["mean_car"], mode="markers+text", text=ind["industry"], textposition="top center",
        marker=dict(size=8 + 2.2 * np.sqrt(ind["n"]), color=BLUE, opacity=0.8, line=dict(color="white", width=2)),
        customdata=ind["n"],
        hovertemplate="<b>%{text}</b><br>Mean score: %{x:.2f}<br>Mean return: %{y:.2f}%<br>n = %{customdata}"
                      "<extra></extra>"))
    base_layout(fig_i, 480, showlegend=False, xaxis_title=f"Average {i_score.lower()}",
                yaxis_title=f"Average {i_win.split(':')[0]} (%)")
    st.plotly_chart(fig_i, width="stretch")

    st.subheader("Average return by industry")
    fig_b = go.Figure(go.Bar(
        x=ind["mean_car"], y=ind["industry"], orientation="h", marker=dict(color=BLUE, cornerradius=4),
        customdata=np.stack([ind["n"], ind["mean_score"]], axis=-1),
        hovertemplate="<b>%{y}</b><br>Mean return: %{x:.2f}%<br>Mean score: %{customdata[1]:.2f}<br>"
                      "n = %{customdata[0]:.0f}<extra></extra>"))
    fig_b.add_vline(x=0, line_color=GRAY, line_width=1)
    base_layout(fig_b, 420, showlegend=False, bargap=0.3, xaxis_title=f"Average {i_win.split(':')[0]} (%)")
    st.plotly_chart(fig_b, width="stretch")

    st.dataframe(ind.sort_values("n", ascending=False), hide_index=True, width="stretch", column_config={
        "industry": "Industry", "n": "Firms",
        "mean_score": st.column_config.NumberColumn("Avg. score", format="%.2f"),
        "mean_car": st.column_config.NumberColumn("Avg. return (%)", format="%.2f"),
        "within_corr": st.column_config.NumberColumn("Correlation within industry", format="%.2f",
                                                     help="Score vs. return among this industry's firms "
                                                          "(blank if fewer than 5 firms)."),
    })

# ---------------------------------------------------------------- firm lookup
with tab_firm:
    st.markdown("Look up one firm: its score, its return, and the 10-K sentences that produced the score. "
                "Reading the snippets is how you check whether the keyword score measures real import exposure.")
    labels = (df["ticker"] + " · " + df["company"]).tolist()
    order = np.argsort(-df["tariff_score"].to_numpy())
    pick = st.selectbox("Firm (sorted by tariff score, highest first)", [labels[i] for i in order])
    f = df.iloc[labels.index(pick)]
    peers = df[df["industry"] == f["industry"]]
    rank = int((df["tariff_score"] > f["tariff_score"]).sum()) + 1

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Tariff score", f"{f['tariff_score']:.2f}", help="Matches per 10,000 words of the 10-K.")
    m1.caption(f"Rank {rank} of {len(df)} (1 = most exposed)")
    m2.metric("CAR Apr 3–4 (Vasicek)", f"{f['vcar_0_1'] * 100:.2f}%")
    m3.metric(f"{f['industry']} average", f"{peers['vcar_0_1'].mean() * 100:.2f}%",
              delta=f"{(f['vcar_0_1'] - peers['vcar_0_1'].mean()) * 100:+.2f} pp vs. industry",
              help=f"{len(peers)} firms in this industry.")
    m4.metric("Beta (Vasicek)", f"{f['beta_vasicek']:.2f}", help=f"OLS beta {f['beta']:.2f}")
    st.caption(f"10-K filed {f['filing_date']} · {int(f['word_count']):,} words · "
               f"market cap {'n/a' if pd.isna(f['market_cap_musd']) else f'${f.market_cap_musd / 1000:,.0f}B'}")

    if ar is not None:
        fa = ar[ar["ticker"] == f["ticker"]]
        pa = ar[ar["ticker"].isin(peers["ticker"])].groupby("event_day")["car_cum"].mean().reset_index()
        if len(fa):
            fig_f = go.Figure()
            fig_f.add_hline(y=0, line_color=GRAY, line_width=1)
            fig_f.add_vline(x=-0.5, line_color=GRAY, line_width=1, line_dash="dot")
            fig_f.add_trace(go.Scatter(x=fa["event_day"], y=fa["car_cum"] * 100, mode="lines+markers",
                                       name=f["ticker"], line=dict(color=BLUE, width=2), marker=dict(size=8)))
            fig_f.add_trace(go.Scatter(x=pa["event_day"], y=pa["car_cum"] * 100, mode="lines", name=f"{f['industry']} average",
                                       line=dict(color=GRAY, width=2, dash="dash")))
            base_layout(fig_f, 320, hovermode="x unified", xaxis_title="Trading days relative to Apr 3, 2025",
                        yaxis_title="Cumulative abnormal return (%)", legend=dict(orientation="h", y=1.15, x=0))
            fig_f.update_traces(hovertemplate="%{y:.2f}%")
            st.plotly_chart(fig_f, width="stretch")

    if snips is not None:
        s = snips[snips["ticker"] == f["ticker"]].copy()
        st.subheader(f"Keyword snippets from the 10-K ({len(s)} sampled)")
        hits = {c: int(f[c]) for c in ["n_tariff", "n_trade_policy", "n_duties", "n_section_301_232", "n_import_words",
                                       "n_foreign_suppliers", "n_contract_mfg", "n_patent_import", "n_china",
                                       "n_china_supply"] if c in f and pd.notna(f[c])}
        if hits:
            st.caption("Full-text match counts: " + " · ".join(f"{k[2:].replace('_', ' ')} {v}" for k, v in hits.items()))
        if len(s):
            s["pattern"] = s["pattern"].map(SNIP_NAMES).fillna(s["pattern"])
            st.dataframe(s[["pattern", "snippet"]], hide_index=True, width="stretch",
                         column_config={"pattern": "Phrase group", "snippet": st.column_config.TextColumn("Context", width="large")})
        else:
            st.info("No snippets were sampled for this firm.")

# ---------------------------------------------------------------- sample & data
with tab_sample:
    if log is not None:
        st.subheader("From the S&P 500 list to the final sample")

        def reason(p):
            p = str(p)
            if p.startswith("second share class"):
                return "Second share class of the same firm"
            if p.startswith("excluded"):
                return "Excluded: bad price series"
            if "no price data" in p:
                return "No prices from Yahoo Finance"
            if "10-K" in p:
                return "No 10-K filed before Apr 2, 2025"
            return "Other data problem"

        dropped = log[~log["in_final"]].copy()
        dropped["reason"] = dropped["problem"].map(reason)
        counts = dropped["reason"].value_counts()
        start = len(sp) if sp is not None else len(log)
        steps = [("S&P 500 list, Mar 31, 2025 (share classes)", start)]
        left = start
        for r_, c_ in counts.items():
            left -= c_
            steps.append((f"− {r_} ({c_})", left))
        steps[-1] = (steps[-1][0], left)
        steps.append(("Final sample", int(log["in_final"].sum())))
        fs = pd.DataFrame(steps, columns=["step", "firms"])
        fig_s = go.Figure(go.Bar(x=fs["firms"], y=fs["step"], orientation="h", text=fs["firms"],
                                 textposition="outside", marker=dict(color=[GRAY] * (len(fs) - 1) + [BLUE], cornerradius=4),
                                 hovertemplate="%{y}: %{x} firms<extra></extra>"))
        base_layout(fig_s, 60 + 45 * len(fs), showlegend=False, bargap=0.35,
                    yaxis=dict(categoryorder="array", categoryarray=fs["step"][::-1].tolist()),
                    xaxis=dict(range=[0, start * 1.12], title="Firms remaining"))
        st.plotly_chart(fig_s, width="stretch")
        st.caption("Many firms Yahoo no longer serves were acquired or taken private after March 2025, so the loss "
                   "is not random: the final sample under-represents acquired firms. Recovering them needs another "
                   "price source (e.g. CRSP).")
        st.dataframe(dropped[["ticker", "reason", "problem"]].sort_values(["reason", "ticker"]), hide_index=True,
                     width="stretch", column_config={"ticker": "Ticker", "reason": "Reason", "problem": "Detail (from sample_log.csv)"})

    st.subheader("One row per firm (from `outputs/final_dataset.csv`)")
    show = df[["ticker", "company", "industry", "filing_date", "market_cap_musd", "word_count", "tariff_score",
               "import_score", "china_score", "vcar_0_1", "car_0_1", "mktadj_0_1", "vcar_0_3", "beta",
               "beta_vasicek"]].copy()
    for c in ["vcar_0_1", "car_0_1", "mktadj_0_1", "vcar_0_3"]:
        show[c] = show[c] * 100
    st.dataframe(show, width="stretch", hide_index=True, column_config={
        "market_cap_musd": st.column_config.NumberColumn("Market cap ($M)", format="%,.0f"),
        "word_count": st.column_config.NumberColumn("10-K words", format="%,d"),
        "tariff_score": st.column_config.NumberColumn("Tariff score", format="%.2f"),
        "import_score": st.column_config.NumberColumn("Import score", format="%.2f"),
        "china_score": st.column_config.NumberColumn("China score", format="%.2f"),
        "vcar_0_1": st.column_config.NumberColumn("CAR Apr 3–4, Vasicek (%)", format="%.2f"),
        "car_0_1": st.column_config.NumberColumn("CAR Apr 3–4, OLS (%)", format="%.2f"),
        "mktadj_0_1": st.column_config.NumberColumn("Market-adj. Apr 3–4 (%)", format="%.2f"),
        "vcar_0_3": st.column_config.NumberColumn("CAR Apr 3–8, Vasicek (%)", format="%.2f"),
        "beta": st.column_config.NumberColumn("Beta (OLS)", format="%.2f"),
        "beta_vasicek": st.column_config.NumberColumn("Beta (Vasicek)", format="%.2f"),
        "filing_date": "10-K filed",
    })
    st.download_button("Download the dataset (CSV)", df.to_csv(index=False), "final_dataset.csv", "text/csv")

# ---------------------------------------------------------------- method
with tab_method:
    st.subheader("Pipeline (each step is a notebook in `code/`; `run_all.py` reruns them all)")
    st.markdown("""
| Step | Notebook | What it does |
|---|---|---|
| 0 | `00_build_sample` | S&P 500 members as of **Mar 31, 2025** from a pinned Wikipedia revision, with point-in-time CIKs |
| 1 | `01_download_edgar` | For each firm, the latest **10-K filed strictly before Apr 2, 2025** (SEC EDGAR), plus SIC code and shares outstanding |
| 2 | `02_download_prices` | Daily prices for each firm and SPY, Oct 2023 – Apr 2025 (yfinance), retrying failures one ticker at a time |
| 3 | `03_score_text` | Counts tariff, import and China phrases in each 10-K, per 10,000 words |
| 4 | `04_event_car` | Market-model abnormal returns and CARs; drops bad price series and second share classes |
| 5 | `05_build_dataset` | One row per firm, FF12 industry, market cap, plausibility screen → `outputs/final_dataset.csv` |
| 6 | `06_regressions` | CAR on score, with and without industry fixed effects and controls → `outputs/regression_table.csv` |
""")
    st.subheader("Exposure score")
    st.latex(r"\text{Tariff score}_i = \frac{\#\,\text{tariff phrases in 10-K}_i}{\#\,\text{words in 10-K}_i}\times 10{,}000")
    st.markdown("Phrases include *tariff(s)*, *trade war / trade policy*, *import / customs / anti-dumping duties*, "
                "*Section 301 / 232*. The plain word *duty* is excluded, so *fiduciary duty* doesn't count. Patent "
                "boilerplate (*make, use, import or sell*) is removed from the import score.")
    st.subheader("Event study")
    st.latex(r"R_{i,t}=\alpha_i+\beta_i R_{SPY,t}+\varepsilon_{i,t}\quad\text{(estimated on trading days }-260\text{ to }-11,\ \approx 1\text{ year)}")
    st.latex(r"\hat\beta^V_i=w_i\hat\beta_i+(1-w_i)\cdot 1,\qquad w_i=\frac{\sigma^2_\beta}{\sigma^2_\beta+se(\hat\beta_i)^2}")
    st.latex(r"CAR_i[0,+1]=\sum_{t=0}^{1}\big(R_{i,t}-\hat\alpha^V_i-\hat\beta^V_i R_{SPY,t}\big)")
    st.markdown(
        "**Primary outcome: Vasicek shrunk beta**, chosen before the full-sample run (v0c in `specs_tried.md`). "
        "SPY fell about 10.8% on Apr 3–4, so an error of 0.1 in beta moves a firm's CAR by about 1.1 pp. The OLS-beta "
        "CAR and the market-adjusted return (stock minus SPY) are reported as robustness checks.\n\n"
        "**Main test:** CAR on the standardized tariff score with FF12 industry fixed effects (model 3), then adding "
        "post-election filing, log market cap and pre-event volatility (model 4). HC1 robust standard errors.\n\n"
        "**Timing:** the announcement came after the close on Apr 2, so **day 0 = Apr 3**. The 90-day pause came "
        "midday on Apr 9 (day +4), so no window goes past Apr 8.\n\n"
        "**Industry:** Fama-French 12 industries from SEC SIC codes. GICS is proprietary, and Yahoo's sector labels "
        "are current, not as of 2025."
    )
    st.subheader("Next steps")
    st.markdown("- Hand-label 20 firms high / medium / low from the snippets alone (without looking at returns) and "
                "check the score against the labels\n"
                "- An LLM-based exposure score with a written rubric, compared with the keyword score\n"
                "- Industry-adjusted returns (firm minus its FF12 portfolio) as an extra robustness outcome\n"
                "- Recover the 20 firms Yahoo can't serve from another price source\n"
                "- Second event: the Apr 9 pause. Do the same firms bounce back?")
    st.markdown(f"Every specification we ran, including dropped ones: [`specs_tried.md`]({REPO_URL}/blob/main/specs_tried.md)")

st.divider()
st.caption("FIN 331 · Lehigh University · Team 1. Data: SEC EDGAR, Yahoo Finance (yfinance), Wikipedia (pinned "
           f"S&P 500 revision), Ken French Data Library. Code: [GitHub repo]({REPO_URL})")
