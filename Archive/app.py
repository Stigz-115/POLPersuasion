"""
Policy Persuasion Intelligence Tool (PPIT)
==========================================
Internal tool for campaign strategists to identify high-value
influence targets among policy elites using persuasion science.
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import io

# ─────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────
st.set_page_config(
    page_title="Policy Persuasion Intelligence Tool",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────
# STYLING
# ─────────────────────────────────────────
st.markdown("""
<style>
  /* ── Global background & text ── */
  .stApp { background-color: #111827; color: #e5e7eb; }
  [data-testid="stSidebar"] {
    background-color: #0d1117;
    border-right: 1px solid #1f2937;
  }
  [data-testid="stSidebar"] * { color: #d1d5db !important; }
  [data-testid="stSidebar"] label { color: #9ca3af !important; font-size: 0.82rem !important; }

  /* ── Main content text ── */
  p, li, span, div { color: #e5e7eb; }
  h1 { color: #f9fafb !important; font-size: 1.75rem !important; font-weight: 700 !important; }
  h2 { color: #f3f4f6 !important; font-size: 1.3rem !important; font-weight: 600 !important; }
  h3 { color: #e5e7eb !important; font-size: 1.1rem !important; font-weight: 600 !important; }
  h4 { color: #d1d5db !important; font-size: 1.0rem !important; font-weight: 600 !important; }

  /* ── Metric cards (st.metric) ── */
  [data-testid="stMetric"] {
    background: #1f2937;
    border: 1px solid #374151;
    border-radius: 10px;
    padding: 14px 18px;
  }
  [data-testid="stMetricLabel"]  { color: #9ca3af !important; font-size: 0.78rem !important; text-transform: uppercase; letter-spacing: 0.05em; }
  [data-testid="stMetricValue"]  { color: #f9fafb !important; font-size: 1.6rem !important; font-weight: 700 !important; }
  [data-testid="stMetricDelta"]  { color: #6ee7b7 !important; }

  /* ── Tabs ── */
  .stTabs [data-baseweb="tab-list"] { background: #1f2937; border-radius: 8px; padding: 4px; gap: 4px; }
  .stTabs [data-baseweb="tab"] {
    color: #9ca3af !important;
    font-size: 0.88rem;
    font-weight: 500;
    border-radius: 6px;
    padding: 6px 16px;
  }
  .stTabs [aria-selected="true"] {
    background: #374151 !important;
    color: #f9fafb !important;
  }

  /* ── Target cards ── */
  .target-card {
    background: #1f2937;
    border: 1px solid #374151;
    border-radius: 10px;
    padding: 16px 20px;
    margin-bottom: 10px;
  }
  .target-card:hover { border-color: #4b5563; }
  .card-name  { font-size: 1.0rem; font-weight: 600; color: #f9fafb; }
  .card-meta  { font-size: 0.82rem; color: #9ca3af; margin-top: 5px; }
  .card-stats { font-size: 0.82rem; color: #6b7280; margin-top: 4px; }
  .card-stat-val { color: #e5e7eb; font-weight: 600; }

  /* ── Tier badges ── */
  .tier-badge {
    display: inline-block; padding: 3px 10px;
    border-radius: 20px; font-size: 0.72rem; font-weight: 700;
    letter-spacing: 0.03em; margin-right: 6px; vertical-align: middle;
  }
  .badge-persuadable { background: #064e3b; color: #6ee7b7; border: 1px solid #065f46; }
  .badge-soft-d      { background: #1e3a5f; color: #93c5fd; border: 1px solid #1d4ed8; }
  .badge-soft-r      { background: #5f1e1e; color: #fca5a5; border: 1px solid #b91c1c; }
  .badge-committed-d { background: #1e3040; color: #60a5fa; border: 1px solid #1e40af; }
  .badge-committed-r { background: #400e0e; color: #f87171; border: 1px solid #991b1b; }

  /* ── Persuasion frame tags ── */
  .frame-tag {
    display: inline-block; background: #312e81;
    border: 1px solid #4338ca;
    color: #c7d2fe; padding: 3px 9px;
    border-radius: 20px; font-size: 0.70rem;
    font-weight: 500; margin-right: 5px; margin-top: 6px;
  }

  /* ── Dividers ── */
  hr { border-color: #374151 !important; }

  /* ── Select / multiselect — input box ── */
  [data-baseweb="select"] > div,
  [data-baseweb="select"] input {
    background-color: #1f2937 !important;
    border-color: #374151 !important;
    color: #f9fafb !important;
  }
  [data-baseweb="select"] input::placeholder { color: #9ca3af !important; }

  /* ── Dropdown popover menu ── */
  [data-baseweb="popover"],
  [data-baseweb="menu"] {
    background-color: #1f2937 !important;
    border: 1px solid #374151 !important;
  }

  /* ── Individual option items ── */
  [data-baseweb="option"] {
    background-color: #1f2937 !important;
    color: #e5e7eb !important;
  }
  [data-baseweb="option"]:hover,
  [data-baseweb="option"][aria-selected="true"] {
    background-color: #374151 !important;
    color: #f9fafb !important;
  }

  /* ── Multiselect selected chips ── */
  [data-baseweb="tag"] {
    background-color: #374151 !important;
    color: #f9fafb !important;
    border: 1px solid #4b5563 !important;
  }
  [data-baseweb="tag"] span { color: #f9fafb !important; }
  [data-baseweb="tag"] [role="presentation"] { color: #9ca3af !important; }

  /* ── Radio buttons ── */
  [data-testid="stRadio"] label { color: #d1d5db !important; }
  [data-testid="stRadio"] [data-baseweb="radio"] div {
    border-color: #4b5563 !important;
    background-color: #1f2937 !important;
  }

  /* ── Slider ── */
  [data-testid="stSlider"] label { color: #9ca3af !important; }
  [data-testid="stSlider"] [data-baseweb="slider"] div { background-color: #374151 !important; }
  [data-testid="stSlider"] [data-baseweb="thumb"] { background-color: #4f46e5 !important; border-color: #4f46e5 !important; }

  /* ── Text inputs in brief ── */
  [data-baseweb="input"] > div,
  [data-baseweb="input"] input {
    background-color: #1f2937 !important;
    border-color: #374151 !important;
    color: #f9fafb !important;
  }
  [data-baseweb="input"] input::placeholder { color: #6b7280 !important; }

  /* ── Caption / small text ── */
  .stCaption, caption, small { color: #6b7280 !important; font-size: 0.78rem !important; }

  /* ── Expander ── */
  [data-testid="stExpander"] { background: #1f2937 !important; border: 1px solid #374151 !important; border-radius: 8px; }
  [data-testid="stExpander"] summary { color: #d1d5db !important; }

  /* ── Download button ── */
  .stDownloadButton button {
    background: #1d4ed8 !important; color: #fff !important;
    border: none !important; border-radius: 8px !important;
    font-weight: 600 !important; padding: 8px 20px !important;
  }
  .stDownloadButton button:hover { background: #1e40af !important; }

  /* ── Brief section boxes ── */
  .brief-box {
    background: #1f2937; border-left: 3px solid #4f46e5;
    border-radius: 0 8px 8px 0; padding: 14px 18px; margin-bottom: 12px;
  }
  .warning-box {
    background: #1f2937; border-left: 3px solid #dc2626;
    border-radius: 0 8px 8px 0; padding: 14px 18px; margin-bottom: 12px;
  }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────
# DATA LOADING & PIPELINE
# ─────────────────────────────────────────
@st.cache_data
def load_data(path: str = "data.csv") -> pd.DataFrame:
    df = pd.read_csv(path)
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

    # Ensure numeric
    for col in ["gen_pop_reach", "all_reach", "dem_reach", "rep_reach"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=["all_reach", "dem_reach", "rep_reach"])

    # ── Derived scores ─────────────────────────────────────────
    # Elite Lift: how much more elites engage vs gen pop
    df["elite_lift"] = df.apply(
        lambda r: r["all_reach"] / r["gen_pop_reach"] if r["gen_pop_reach"] > 0.0001 else None,
        axis=1,
    )
    df["elite_lift"] = df["elite_lift"].clip(upper=50)

    # Partisan lean: -1 = hard R, +1 = hard D
    denom = df["dem_reach"] + df["rep_reach"]
    df["partisan_lean"] = df.apply(
        lambda r: (r["dem_reach"] - r["rep_reach"]) / (r["dem_reach"] + r["rep_reach"])
        if (r["dem_reach"] + r["rep_reach"]) > 0 else 0.0,
        axis=1,
    )

    # Bipartisan score: 1 = perfectly balanced, 0 = fully one-sided
    df["bipartisan_score"] = 1 - df["partisan_lean"].abs()

    # Reachability score (SJT): high bipartisan × high elite reach = movable
    df["reachability_score"] = df["bipartisan_score"] * df["all_reach"] * 1000

    # ── SJT Tier ───────────────────────────────────────────────
    def sjt_tier(lean):
        if lean > 0.55:  return "Committed D"
        elif lean > 0.20: return "Soft D"
        elif lean < -0.55: return "Committed R"
        elif lean < -0.20: return "Soft R"
        else:             return "Persuadable"

    df["sjt_tier"] = df["partisan_lean"].apply(sjt_tier)

    # ── Channel type from media_tags ──────────────────────────
    def infer_channel(row):
        tags = str(row.get("media_tags", "")).lower()
        cat  = str(row.get("category", "")).lower()
        if "tv_news" in tags:        return "TV News"
        if "newspaper" in tags:      return "Newspaper"
        if "podcast" in tags:        return "Podcast"
        if "radio" in tags:          return "Radio"
        if "news_website" in tags:   return "News Website"
        if "youtube" in tags:        return "YouTube"
        if "journalist" in tags:     return "Journalist"
        if "politician" in tags:     return "Politician"
        if "activist" in tags:       return "Activist"
        if "political_author" in tags: return "Author/Intellectual"
        if "political_entertainer" in tags: return "Political Entertainer"
        if "news media" in cat:      return "News Website"
        if "podcast" in cat:        return "Podcast"
        if "radio" in cat:          return "Radio"
        return "General Media"

    df["channel"] = df.apply(infer_channel, axis=1)

    # ── Persuasion frame assignment ────────────────────────────
    def persuasion_frames(row):
        frames = []
        lean   = row["partisan_lean"]
        lift   = row["elite_lift"] if pd.notna(row["elite_lift"]) else 1
        bi     = row["bipartisan_score"]
        tags   = str(row.get("media_tags", "")).lower()
        cat    = str(row.get("category", "")).lower()

        # Elaboration Likelihood Model: credible, reaches both sides
        if bi > 0.6 and ("journalist" in tags or "newspaper" in tags or "news_website" in tags):
            frames.append("ELM – Central Route")

        # Affect Heuristic: elite-niche insider trust signal
        if lift and lift > 5 and row["all_reach"] > 0.003:
            frames.append("Affect Heuristic")

        # Social Proof: high all_reach elite accounts
        if row["all_reach"] > 0.015:
            frames.append("Social Proof")

        # Loss Framing / Prospect Theory: activist / policy accounts
        if "activist" in tags or "politics" in cat or "government" in cat:
            frames.append("Loss Framing")

        # Anchoring: extreme partisan accounts useful to set reference points
        if abs(lean) > 0.5:
            frames.append("Anchoring")

        # Overton Window: high gen-pop, low elite — mainstream signal
        if row["gen_pop_reach"] > 0.02 and row["all_reach"] < row["gen_pop_reach"] * 0.8:
            frames.append("Overton Window")

        # Podcast / intellectual → central route by default
        if "podcast" in tags and not frames:
            frames.append("ELM – Central Route")

        return frames if frames else ["General Reach"]

    df["persuasion_frames"] = df.apply(persuasion_frames, axis=1)
    df["primary_frame"] = df["persuasion_frames"].apply(lambda x: x[0])

    # ── Issue relevance via top-level category ─────────────────
    def top_category(cat_all):
        if pd.isna(cat_all):
            return "Uncategorized"
        top = cat_all.split("||")[0].split("|")[0].strip()
        return top if top else "Uncategorized"

    df["issue_area"] = df["category"].apply(top_category)

    # Scale reach to % for display
    for col in ["gen_pop_reach", "all_reach", "dem_reach", "rep_reach"]:
        df[f"{col}_pct"] = df[col] * 100

    return df


df = load_data()

# ─────────────────────────────────────────
# ISSUE PRIORITY ENGINE
# ─────────────────────────────────────────
# Maps raw category values to clean policy-relevant display names
ISSUE_LABELS = {
    "Politics / Government":           "Politics & Government",
    "News Media":                      "News & Media",
    "Business":                        "Business & Economy",
    "Business||Technology":            "Technology Policy",
    "Authors||Politics & Social Sciences": "Policy & Social Sciences",
    "Environment":                     "Environment & Climate",
    "Health / Fitness / Wellness":     "Health & Wellness",
    "Science":                         "Science & Research",
    "International":                   "International Affairs",
    "Law / Legal":                     "Law & Legal",
    "Education":                       "Education",
    "Finance":                         "Finance & Fiscal Policy",
    "Religion":                        "Religion & Values",
    "Tech":                            "Technology",
    "Military":                        "Defense & Military",
}

# Policy-relevant categories to surface prominently (filter out pure entertainment)
POLICY_RELEVANT = {
    "Politics / Government", "News Media", "Business", "Business||Technology",
    "Authors||Politics & Social Sciences", "Environment", "Health / Fitness / Wellness",
    "Science", "International", "Law / Legal", "Education", "Finance",
    "Religion", "Tech", "Military", "Websites||News", "Podcasts||Politics/Government",
    "Podcasts||News", "Radio||Talk Shows & Hosts",
}

@st.cache_data
def compute_issue_priorities(source_df: pd.DataFrame, top_n: int = 5) -> dict:
    """
    For each issue area, compute average dem_reach and rep_reach relative to gen_pop.
    Returns top-N issues for Dems and Reps with lift scores and key accounts.
    Operates on the FULL dataset so priorities are always meaningful.
    """
    stats = (
        source_df.groupby("issue_area")
        .agg(
            dem_avg    = ("dem_reach",     "mean"),
            rep_avg    = ("rep_reach",     "mean"),
            all_avg    = ("all_reach",     "mean"),
            gen_avg    = ("gen_pop_reach", "mean"),
            n_accounts = ("name",          "count"),
        )
        .reset_index()
    )
    # Exclude noise buckets
    stats = stats[stats["n_accounts"] >= 5]
    stats = stats[stats["issue_area"] != "Uncategorized"]

    gen_safe = stats["gen_avg"].replace(0, float("nan"))
    stats["dem_lift"] = stats["dem_avg"] / gen_safe
    stats["rep_lift"] = stats["rep_avg"] / gen_safe

    # Clean display label
    stats["label"] = stats["issue_area"].apply(
        lambda x: ISSUE_LABELS.get(x, x.replace("||", " › ").replace("|", " / "))
    )

    top_dem = stats.nlargest(top_n, "dem_lift")[["label", "dem_lift", "dem_avg", "n_accounts"]].reset_index(drop=True)
    top_rep = stats.nlargest(top_n, "rep_lift")[["label", "rep_lift", "rep_avg", "n_accounts"]].reset_index(drop=True)

    # Top 3 accounts per issue for Dems and Reps
    def top_accounts_for(issue_area, party_col, n=3):
        sub = source_df[source_df["issue_area"] == issue_area]
        top = sub.nlargest(n, party_col)[["name", "channel", party_col]]
        return top.to_dict("records")

    dem_accounts = {
        row["label"]: top_accounts_for(
            stats.loc[stats["label"] == row["label"], "issue_area"].iloc[0], "dem_reach"
        )
        for _, row in top_dem.iterrows()
    }
    rep_accounts = {
        row["label"]: top_accounts_for(
            stats.loc[stats["label"] == row["label"], "issue_area"].iloc[0], "rep_reach"
        )
        for _, row in top_rep.iterrows()
    }

    return {
        "top_dem": top_dem,
        "top_rep": top_rep,
        "dem_accounts": dem_accounts,
        "rep_accounts": rep_accounts,
        "all_stats": stats,
    }

issue_priorities = compute_issue_priorities(df)

# ─────────────────────────────────────────
# SIDEBAR — CAMPAIGN SETUP
# ─────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🎯 Campaign Setup")
    st.markdown("---")

    # Issue / category filter
    all_issues = sorted(df["issue_area"].dropna().unique())
    selected_issues = st.multiselect(
        "Issue area(s)",
        options=all_issues,
        default=[],
        placeholder="All issue areas",
        help="Filter accounts by content category / issue area",
    )

    # Partisan target
    partisan_target = st.radio(
        "Target audience",
        options=["All policy elites", "Democratic elites", "Republican elites", "Bipartisan (swing)"],
        index=0,
    )

    # Channel types
    all_channels = sorted(df["channel"].unique())
    selected_channels = st.multiselect(
        "Channel type(s)",
        options=all_channels,
        default=[],
        placeholder="All channels",
    )

    # SJT latitude filter
    st.markdown("---")
    st.markdown("**Social Judgment Theory**")
    st.markdown("<small>Exclude accounts outside your persuasion latitude</small>", unsafe_allow_html=True)
    excluded_tiers = st.multiselect(
        "Exclude SJT tiers",
        options=["Committed D", "Committed R", "Soft D", "Soft R", "Persuadable"],
        default=[],
    )

    # Min elite reach
    min_reach = st.slider(
        "Min. elite reach (%)",
        min_value=0.0, max_value=2.0,
        value=0.1, step=0.05,
        format="%.2f%%",
    )

    top_n = st.slider("Top N results", min_value=10, max_value=100, value=25, step=5)
    st.markdown("---")
    st.caption("Policy Persuasion Intelligence Tool v1.0")


# ─────────────────────────────────────────
# FILTER DATA
# ─────────────────────────────────────────
@st.cache_data
def filter_df(df, issues, channels, excl_tiers, min_reach_val, partisan):
    filt = df.copy()
    if issues:
        filt = filt[filt["issue_area"].isin(issues)]
    if channels:
        filt = filt[filt["channel"].isin(channels)]
    if excl_tiers:
        filt = filt[~filt["sjt_tier"].isin(excl_tiers)]
    filt = filt[filt["all_reach_pct"] >= min_reach_val]
    return filt

filtered = filter_df(
    df,
    selected_issues,
    selected_channels,
    excluded_tiers,
    min_reach,
    partisan_target,
)

# Sort by chosen partisan target
reach_col = {
    "All policy elites":       "all_reach",
    "Democratic elites":       "dem_reach",
    "Republican elites":       "rep_reach",
    "Bipartisan (swing)":      "reachability_score",
}[partisan_target]

ranked = filtered.sort_values(reach_col, ascending=False).head(top_n).reset_index(drop=True)

# ─────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────
st.markdown("# 🎯 Policy Persuasion Intelligence Tool")
st.markdown(
    f"**{len(filtered):,}** accounts match your filters · "
    f"Sorted by: **{partisan_target}** · "
    f"Showing top **{top_n}**"
)
st.markdown("---")

# ─────────────────────────────────────────
# SUMMARY METRICS
# ─────────────────────────────────────────
col1, col2, col3, col4, col5 = st.columns(5)

tier_counts = filtered["sjt_tier"].value_counts()
with col1:
    st.metric("Total accounts", f"{len(filtered):,}")
with col2:
    st.metric("Persuadable targets",
              f"{tier_counts.get('Persuadable', 0):,}",
              help="Partisan lean < ±0.20")
with col3:
    avg_lift = filtered["elite_lift"].median()
    st.metric("Median elite lift", f"{avg_lift:.1f}×",
              help="How much more policy elites engage vs general public")
with col4:
    bipart_n = (filtered["bipartisan_score"] > 0.6).sum()
    st.metric("Bipartisan accounts", f"{bipart_n:,}",
              help="Bipartisan score > 0.60")
with col5:
    top_channel = filtered["channel"].value_counts().index[0] if len(filtered) > 0 else "—"
    st.metric("Top channel", top_channel)

st.markdown("---")

# ─────────────────────────────────────────
# TABS
# ─────────────────────────────────────────
tab1, tab2, tab3 = st.tabs([
    "📊 Influence Map",
    "🎯 Target List",
    "📋 Persuasion Brief",
])

# ════════════════════════════════════════
# TAB 1 — INFLUENCE MAP
# ════════════════════════════════════════
with tab1:
    st.markdown("### Influence Map")
    st.markdown(
        "**X-axis:** Partisan lean (−1 = hard Republican · +1 = hard Democrat) · "
        "**Y-axis:** Elite affinity · **Size:** Elite lift vs. general population"
    )

    if len(filtered) == 0:
        st.warning("No accounts match the current filters.")
    else:
        plot_df = filtered.copy()
        plot_df["elite_lift_display"] = plot_df["elite_lift"].fillna(1).clip(1, 20)
        plot_df["hover_frames"] = plot_df["persuasion_frames"].apply(lambda x: " · ".join(x))
        plot_df["reach_display"] = plot_df["all_reach_pct"].round(3).astype(str) + "%"

        fig = px.scatter(
            plot_df,
            x="partisan_lean",
            y="all_reach_pct",
            size="elite_lift_display",
            color="channel",
            hover_name="name",
            hover_data={
                "partisan_lean": ":.2f",
                "all_reach_pct": ":.3f",
                "bipartisan_score": ":.2f",
                "sjt_tier": True,
                "hover_frames": True,
                "elite_lift_display": False,
                "channel": False,
            },
            labels={
                "partisan_lean": "Partisan Lean",
                "all_reach_pct": "Elite Affinity (%)",
                "bipartisan_score": "Bipartisan Score",
                "sjt_tier": "SJT Tier",
                "hover_frames": "Persuasion Frames",
            },
            opacity=0.75,
            size_max=28,
            height=560,
            template="plotly_dark",
        )

        # Quadrant lines
        fig.add_vline(x=0, line_dash="dash", line_color="#555", line_width=1)
        fig.add_vline(x=0.55, line_dash="dot", line_color="#3b82f6", line_width=1,
                      annotation_text="Committed D", annotation_font_color="#3b82f6")
        fig.add_vline(x=-0.55, line_dash="dot", line_color="#ef4444", line_width=1,
                      annotation_text="Committed R", annotation_font_color="#ef4444")
        fig.add_vline(x=0.20, line_dash="dot", line_color="#93c5fd", line_width=0.5)
        fig.add_vline(x=-0.20, line_dash="dot", line_color="#fca5a5", line_width=0.5)

        # Latitude zone shading
        fig.add_vrect(x0=-0.20, x1=0.20, fillcolor="rgba(74,222,128,0.07)",
                      line_width=0, annotation_text="Persuadable Zone",
                      annotation_font_color="#4ade80", annotation_font_size=11)

        fig.update_layout(
            paper_bgcolor="#111827",
            plot_bgcolor="#111827",
            font_color="#e5e7eb",
            legend_title_text="Channel",
            margin=dict(l=10, r=10, t=30, b=10),
        )
        st.plotly_chart(fig, use_container_width=True)

    # ── Channel breakdown bar chart ───────────────────────────
    st.markdown("### Channel × Partisan Breakdown")
    channel_stats = (
        filtered.groupby(["channel", "sjt_tier"])["all_reach"]
        .sum()
        .reset_index()
        .rename(columns={"all_reach": "total_reach"})
    )
    tier_order = ["Committed D", "Soft D", "Persuadable", "Soft R", "Committed R"]
    tier_colors = {
        "Committed D": "#1d4ed8",
        "Soft D":      "#60a5fa",
        "Persuadable": "#4ade80",
        "Soft R":      "#f87171",
        "Committed R": "#b91c1c",
    }

    if len(channel_stats) > 0:
        fig2 = px.bar(
            channel_stats,
            x="channel",
            y="total_reach",
            color="sjt_tier",
            color_discrete_map=tier_colors,
            category_orders={"sjt_tier": tier_order},
            barmode="stack",
            labels={"channel": "Channel", "total_reach": "Aggregate Elite Affinity", "sjt_tier": "Partisan Tier"},
            template="plotly_dark",
            height=360,
        )
        fig2.update_layout(
            paper_bgcolor="#111827", plot_bgcolor="#111827", font_color="#e5e7eb",
            margin=dict(l=10, r=10, t=20, b=10),
        )
        st.plotly_chart(fig2, use_container_width=True)

    # ── Issue area heatmap ────────────────────────────────────
    st.markdown("### Issue Salience: Democrat vs. Republican Elites")
    st.caption("Ranked by how much each party's policy elites over-index on each issue relative to the general population. Updates with your channel and issue filters.")

    # Recompute from filtered data so charts respond to sidebar controls
    if len(filtered) > 10:
        ip_filtered = compute_issue_priorities(filtered, top_n=5)
    else:
        ip_filtered = issue_priorities  # fallback to full dataset

    top_dem_f = ip_filtered["top_dem"]
    top_rep_f = ip_filtered["top_rep"]

    col_d, col_r = st.columns(2)

    with col_d:
        st.markdown(
            "<div style='background:#1e3a5f; border:1px solid #1d4ed8; border-radius:8px; "
            "padding:10px 16px; margin-bottom:12px; font-size:0.85rem; font-weight:600; color:#93c5fd;'>"
            "🔵 Top 5 Issues — Democratic Elites</div>",
            unsafe_allow_html=True,
        )
        if len(top_dem_f) > 0:
            fig_d = go.Figure(go.Bar(
                x=top_dem_f["dem_lift"],
                y=top_dem_f["label"],
                orientation="h",
                marker_color="#3b82f6",
                marker_line_width=0,
                text=[f"{v:.1f}×" for v in top_dem_f["dem_lift"]],
                textposition="outside",
                textfont=dict(color="#93c5fd", size=12),
                hovertemplate="<b>%{y}</b><br>Elite lift: %{x:.2f}×<extra></extra>",
            ))
            fig_d.update_layout(
                paper_bgcolor="#111827", plot_bgcolor="#111827",
                font_color="#e5e7eb",
                xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                yaxis=dict(autorange="reversed", tickfont=dict(size=12, color="#d1d5db")),
                margin=dict(l=10, r=60, t=10, b=10),
                height=240,
                showlegend=False,
            )
            st.plotly_chart(fig_d, use_container_width=True)

            # Key accounts per issue
            for _, row in top_dem_f.iterrows():
                accounts = ip_filtered["dem_accounts"].get(row["label"], [])
                acct_str = " · ".join([f"<span style='color:#60a5fa;'>{a['name']}</span>" for a in accounts[:3]])
                st.markdown(
                    f"""<div style="background:#111827; border:1px solid #1e3a5f; border-radius:6px;
                    padding:8px 12px; margin-bottom:6px; font-size:0.80rem;">
                    <div style="color:#93c5fd; font-weight:600; margin-bottom:3px;">{row['label']}</div>
                    <div style="color:#6b7280;">Top accounts: {acct_str or '—'}</div>
                    </div>""",
                    unsafe_allow_html=True,
                )

    with col_r:
        st.markdown(
            "<div style='background:#5f1e1e; border:1px solid #b91c1c; border-radius:8px; "
            "padding:10px 16px; margin-bottom:12px; font-size:0.85rem; font-weight:600; color:#fca5a5;'>"
            "🔴 Top 5 Issues — Republican Elites</div>",
            unsafe_allow_html=True,
        )
        if len(top_rep_f) > 0:
            fig_r = go.Figure(go.Bar(
                x=top_rep_f["rep_lift"],
                y=top_rep_f["label"],
                orientation="h",
                marker_color="#ef4444",
                marker_line_width=0,
                text=[f"{v:.1f}×" for v in top_rep_f["rep_lift"]],
                textposition="outside",
                textfont=dict(color="#fca5a5", size=12),
                hovertemplate="<b>%{y}</b><br>Elite lift: %{x:.2f}×<extra></extra>",
            ))
            fig_r.update_layout(
                paper_bgcolor="#111827", plot_bgcolor="#111827",
                font_color="#e5e7eb",
                xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                yaxis=dict(autorange="reversed", tickfont=dict(size=12, color="#d1d5db")),
                margin=dict(l=10, r=60, t=10, b=10),
                height=240,
                showlegend=False,
            )
            st.plotly_chart(fig_r, use_container_width=True)

            for _, row in top_rep_f.iterrows():
                accounts = ip_filtered["rep_accounts"].get(row["label"], [])
                acct_str = " · ".join([f"<span style='color:#f87171;'>{a['name']}</span>" for a in accounts[:3]])
                st.markdown(
                    f"""<div style="background:#111827; border:1px solid #5f1e1e; border-radius:6px;
                    padding:8px 12px; margin-bottom:6px; font-size:0.80rem;">
                    <div style="color:#fca5a5; font-weight:600; margin-bottom:3px;">{row['label']}</div>
                    <div style="color:#6b7280;">Top accounts: {acct_str or '—'}</div>
                    </div>""",
                    unsafe_allow_html=True,
                )

    # ── Issue overlap (bipartisan shared issues) ──────────────
    st.markdown("### Bipartisan Issue Overlap")
    st.caption("Issues both parties' elites over-index on — highest-leverage placement opportunities.")
    all_stats = ip_filtered["all_stats"].copy()
    all_stats["overlap_score"] = all_stats[["dem_lift", "rep_lift"]].min(axis=1)
    overlap = all_stats.nlargest(8, "overlap_score")[["label", "dem_lift", "rep_lift", "overlap_score"]]

    if len(overlap) > 0:
        fig_o = go.Figure()
        fig_o.add_trace(go.Bar(
            name="Dem Lift", x=overlap["label"], y=overlap["dem_lift"],
            marker_color="#3b82f6", opacity=0.85,
        ))
        fig_o.add_trace(go.Bar(
            name="Rep Lift", x=overlap["label"], y=overlap["rep_lift"],
            marker_color="#ef4444", opacity=0.85,
        ))
        fig_o.update_layout(
            barmode="group",
            paper_bgcolor="#111827", plot_bgcolor="#111827", font_color="#e5e7eb",
            legend=dict(font=dict(color="#e5e7eb")),
            xaxis=dict(tickfont=dict(size=11, color="#d1d5db"), tickangle=-25),
            yaxis=dict(title="Elite Lift (×)", gridcolor="#1f2937", tickfont=dict(color="#9ca3af")),
            margin=dict(l=10, r=10, t=20, b=60),
            height=320,
        )
        st.plotly_chart(fig_o, use_container_width=True)


# ════════════════════════════════════════
# TAB 2 — TARGET LIST
# ════════════════════════════════════════
with tab2:
    st.markdown("### Ranked Target List")
    st.caption(
        "Accounts are ranked by elite affinity for your chosen partisan audience. "
        "SJT tier shows where each account sits relative to the persuasion latitude."
    )

    TIER_BADGE = {
        "Persuadable":  ('<span class="tier-badge badge-persuadable">✓ Persuadable</span>', "🟢"),
        "Soft D":       ('<span class="tier-badge badge-soft-d">Soft D</span>', "🔵"),
        "Soft R":       ('<span class="tier-badge badge-soft-r">Soft R</span>', "🔴"),
        "Committed D":  ('<span class="tier-badge badge-committed-d">⚠ Committed D</span>', "🔷"),
        "Committed R":  ('<span class="tier-badge badge-committed-r">⚠ Committed R</span>', "🔶"),
    }

    if len(ranked) == 0:
        st.warning("No accounts match your filters. Try loosening the constraints.")
    else:
        for _, row in ranked.iterrows():
            tier    = row["sjt_tier"]
            badge_html, _ = TIER_BADGE.get(tier, ("", ""))
            frames  = " ".join([f'<span class="frame-tag">{f}</span>' for f in row["persuasion_frames"]])
            reach_val = row[reach_col] if reach_col != "reachability_score" else row["all_reach"]
            lean_pct  = row["partisan_lean"]
            lean_label = f"{'D' if lean_pct > 0 else 'R'} {abs(lean_pct):.0%}"

            with st.container():
                st.markdown(
                    f"""<div class="target-card">
                    <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:6px;">
                      <div>
                        <span class="card-name">{row['name']}</span>
                        &nbsp;&nbsp;{badge_html}
                      </div>
                      <div style="font-size:0.8rem; color:#6b7280;">
                        {row['channel']} &nbsp;·&nbsp; {row['issue_area']}
                      </div>
                    </div>
                    <div class="card-stats" style="margin-top:8px;">
                      Elite affinity:&nbsp;<span class="card-stat-val">{reach_val*100:.3f}%</span>
                      &nbsp;&nbsp;·&nbsp;&nbsp;
                      Elite lift:&nbsp;<span class="card-stat-val">{row['elite_lift']:.1f}×</span>
                      &nbsp;&nbsp;·&nbsp;&nbsp;
                      Partisan lean:&nbsp;<span class="card-stat-val">{lean_label}</span>
                      &nbsp;&nbsp;·&nbsp;&nbsp;
                      Bipartisan score:&nbsp;<span class="card-stat-val">{row['bipartisan_score']:.2f}</span>
                    </div>
                    <div style="margin-top:8px;">{frames}</div>
                    </div>""",
                    unsafe_allow_html=True,
                )

    # ── Quick table view toggle ───────────────────────────────
    with st.expander("View as table"):
        display_cols = [
            "name", "channel", "issue_area", "sjt_tier",
            "all_reach_pct", "dem_reach_pct", "rep_reach_pct",
            "elite_lift", "partisan_lean", "bipartisan_score", "primary_frame",
        ]
        table_df = ranked[display_cols].copy()
        table_df.columns = [
            "Name", "Channel", "Issue Area", "SJT Tier",
            "All Elite %", "Dem %", "Rep %",
            "Elite Lift", "Partisan Lean", "Bipartisan Score", "Primary Frame",
        ]
        # Round display cols
        for c in ["All Elite %", "Dem %", "Rep %", "Elite Lift", "Partisan Lean", "Bipartisan Score"]:
            table_df[c] = table_df[c].round(3)
        st.dataframe(table_df, use_container_width=True, height=400)


# ════════════════════════════════════════
# TAB 3 — PERSUASION BRIEF
# ════════════════════════════════════════
with tab3:
    st.markdown("### Persuasion Brief")
    st.caption("Campaign-ready summary for client approval. Export to CSV for deck integration.")

    if len(ranked) == 0:
        st.warning("No accounts to brief. Adjust filters on the left.")
    else:
        # Brief header inputs
        col_a, col_b = st.columns(2)
        with col_a:
            client_name   = st.text_input("Client / Campaign name", placeholder="e.g. Clean Energy Coalition")
        with col_b:
            issue_desc    = st.text_input("Key policy issue", placeholder="e.g. Carbon pricing legislation")

        st.markdown("---")

        # ── Persuasion strategy summary ───────────────────────
        top5   = ranked.head(5)
        n_persuadable = (ranked["sjt_tier"] == "Persuadable").sum()
        n_bipart      = (ranked["bipartisan_score"] > 0.6).sum()
        top_frames    = ranked["primary_frame"].value_counts().head(3)
        top_channel_b = ranked["channel"].value_counts().index[0]
        avg_lift_b    = ranked["elite_lift"].median()

        st.markdown(
            f"""<div class="brief-box">
            <div style="font-size:0.78rem; color:#9ca3af; text-transform:uppercase; letter-spacing:0.08em; margin-bottom:8px;">Strategic Overview</div>
            <div style="font-size:0.9rem; color:#d1d5db; margin-bottom:10px;">
              <strong style="color:#f3f4f6;">Client:</strong> {client_name or '—'} &nbsp;·&nbsp;
              <strong style="color:#f3f4f6;">Issue:</strong> {issue_desc or '—'} &nbsp;·&nbsp;
              <strong style="color:#f3f4f6;">Target:</strong> {partisan_target}
            </div>
            <ul style="margin:0; padding-left:18px; color:#d1d5db; font-size:0.88rem; line-height:1.8;">
              <li><strong style="color:#6ee7b7;">{n_persuadable}</strong> accounts in the <em>Persuadable zone</em> (SJT latitude of acceptance) — primary placement priority.</li>
              <li><strong style="color:#93c5fd;">{n_bipart}</strong> accounts with bipartisan score &gt; 0.60, enabling <em>Elaboration Likelihood central-route</em> placement.</li>
              <li>Dominant channel: <strong style="color:#f3f4f6;">{top_channel_b}</strong> — should anchor the earned-media strategy.</li>
              <li>Median elite lift <strong style="color:#f3f4f6;">{avg_lift_b:.1f}×</strong> — these accounts reach policy elites at far higher rates than the general public.</li>
            </ul>
            </div>""",
            unsafe_allow_html=True,
        )

        # ── Issue priority intelligence ───────────────────────
        st.markdown("---")
        st.markdown("#### Issue Priority Intelligence")
        st.caption("Derived from elite engagement patterns. Issues are ranked by how strongly each party's elites over-index relative to the general population within the filtered account set.")

        ip_brief = compute_issue_priorities(filtered, top_n=5) if len(filtered) > 10 else issue_priorities
        brief_col_d, brief_col_r = st.columns(2)

        with brief_col_d:
            st.markdown(
                "<div style='background:#1e3a5f; border:1px solid #1d4ed8; border-radius:8px; "
                "padding:8px 14px; margin-bottom:10px; font-size:0.82rem; font-weight:600; color:#93c5fd;'>"
                "🔵 Top 5 Issues · Democratic Elites</div>",
                unsafe_allow_html=True,
            )
            for rank, (_, row) in enumerate(ip_brief["top_dem"].iterrows(), 1):
                accounts = ip_brief["dem_accounts"].get(row["label"], [])
                acct_names = ", ".join([a["name"] for a in accounts[:2]])
                st.markdown(
                    f"""<div style="background:#111827; border:1px solid #1e3a5f; border-radius:6px;
                    padding:9px 14px; margin-bottom:6px; font-size:0.82rem;">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                      <span style="color:#93c5fd; font-weight:600;">#{rank} {row['label']}</span>
                      <span style="background:#1e3a5f; color:#60a5fa; border-radius:12px;
                        padding:2px 9px; font-size:0.72rem; font-weight:700;">{row['dem_lift']:.1f}× lift</span>
                    </div>
                    <div style="color:#6b7280; font-size:0.76rem; margin-top:4px;">Key accounts: {acct_names or '—'}</div>
                    </div>""",
                    unsafe_allow_html=True,
                )

        with brief_col_r:
            st.markdown(
                "<div style='background:#5f1e1e; border:1px solid #b91c1c; border-radius:8px; "
                "padding:8px 14px; margin-bottom:10px; font-size:0.82rem; font-weight:600; color:#fca5a5;'>"
                "🔴 Top 5 Issues · Republican Elites</div>",
                unsafe_allow_html=True,
            )
            for rank, (_, row) in enumerate(ip_brief["top_rep"].iterrows(), 1):
                accounts = ip_brief["rep_accounts"].get(row["label"], [])
                acct_names = ", ".join([a["name"] for a in accounts[:2]])
                st.markdown(
                    f"""<div style="background:#111827; border:1px solid #5f1e1e; border-radius:6px;
                    padding:9px 14px; margin-bottom:6px; font-size:0.82rem;">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                      <span style="color:#fca5a5; font-weight:600;">#{rank} {row['label']}</span>
                      <span style="background:#5f1e1e; color:#f87171; border-radius:12px;
                        padding:2px 9px; font-size:0.72rem; font-weight:700;">{row['rep_lift']:.1f}× lift</span>
                    </div>
                    <div style="color:#6b7280; font-size:0.76rem; margin-top:4px;">Key accounts: {acct_names or '—'}</div>
                    </div>""",
                    unsafe_allow_html=True,
                )

        # Overlap callout
        all_stats_b = ip_brief["all_stats"]
        all_stats_b["overlap_score"] = all_stats_b[["dem_lift", "rep_lift"]].min(axis=1)
        top_overlap = all_stats_b.nlargest(3, "overlap_score")
        if len(top_overlap) > 0:
            overlap_labels = ", ".join(top_overlap["label"].tolist())
            st.markdown(
                f"""<div style="background:#1f2937; border-left:3px solid #4ade80; border-radius:0 8px 8px 0;
                padding:10px 16px; margin-top:8px; font-size:0.85rem;">
                <span style="color:#4ade80; font-weight:600;">✓ Bipartisan issue overlap:</span>
                <span style="color:#d1d5db;"> {overlap_labels}</span>
                <div style="color:#6b7280; font-size:0.78rem; margin-top:4px;">
                  These issue areas resonate with both parties — highest-leverage for cross-aisle messaging.
                </div></div>""",
                unsafe_allow_html=True,
            )

        st.markdown("---")
        st.markdown("#### Leading Persuasion Mechanisms")

        frame_descriptions = {
            "ELM – Central Route":    "High-credibility, bipartisan sources suited for evidence-based argument. Use for detailed policy framing.",
            "Affect Heuristic":       "Trusted insider voices that elites take cognitive shortcuts on. Use for early seeding before broader push.",
            "Social Proof":           "High-reach accounts that signal elite consensus. Use mid-campaign to normalize the position.",
            "Loss Framing":           "Activist and policy accounts suited to threat/risk messaging (Prospect Theory). Use to drive urgency.",
            "Anchoring":              "Partisan accounts that set the reference point for negotiation. Use to define the Overton range.",
            "Overton Window":         "Mainstream accounts that signal where public opinion currently sits. Use to show policy is within reach.",
            "General Reach":          "Broad audience accounts. Use for ambient awareness.",
        }

        for frame_name, count in top_frames.items():
            desc = frame_descriptions.get(frame_name, "")
            st.markdown(
                f"""<div style="background:#1f2937; border:1px solid #374151; border-radius:8px;
                padding:10px 16px; margin-bottom:8px; font-size:0.87rem;">
                <span style="color:#c7d2fe; font-weight:600;">{frame_name}</span>
                <span style="color:#6b7280; font-size:0.75rem; margin-left:8px;">({count} accounts)</span>
                <div style="color:#d1d5db; margin-top:4px;">{desc}</div>
                </div>""",
                unsafe_allow_html=True,
            )

        st.markdown("---")
        st.markdown("#### Top 10 Recommended Targets")

        top10 = ranked.head(10)
        for i, (_, row) in enumerate(top10.iterrows(), 1):
            tier   = row["sjt_tier"]
            frames = ", ".join(row["persuasion_frames"])
            lean   = row["partisan_lean"]
            lean_label = f"{'D+' if lean > 0 else 'R+'}{abs(lean):.0%}"
            reach_val  = row[reach_col] if reach_col != "reachability_score" else row["all_reach"]
            badge_html, _ = TIER_BADGE.get(tier, ("", ""))

            st.markdown(
                f"""<div style="background:#1f2937; border:1px solid #374151; border-radius:8px;
                padding:10px 16px; margin-bottom:7px; font-size:0.87rem; display:flex;
                justify-content:space-between; align-items:center; flex-wrap:wrap; gap:6px;">
                <div>
                  <span style="color:#6b7280; font-size:0.8rem; margin-right:8px;">#{i}</span>
                  <span style="color:#f9fafb; font-weight:600;">{row['name']}</span>
                  &nbsp;&nbsp;{badge_html}
                  <span style="color:#6b7280; font-size:0.78rem; margin-left:8px;">{row['channel']}</span>
                </div>
                <div style="text-align:right; color:#9ca3af; font-size:0.78rem;">
                  Affinity: <span style="color:#e5e7eb;">{reach_val*100:.2f}%</span> &nbsp;·&nbsp;
                  Lean: <span style="color:#e5e7eb;">{lean_label}</span> &nbsp;·&nbsp;
                  <span style="color:#c7d2fe; font-style:italic;">{frames}</span>
                </div>
                </div>""",
                unsafe_allow_html=True,
            )

        st.markdown("---")

        # ── SJT Latitude Warning ──────────────────────────────
        committed = ranked[ranked["sjt_tier"].isin(["Committed D", "Committed R"])]
        if len(committed) > 0:
            st.markdown("#### ⚠ Latitude of Acceptance — Accounts to Use Carefully")
            st.markdown(
                f"""<div class="warning-box" style="font-size:0.87rem; color:#d1d5db;">
                Accounts with strong partisan lean may sit outside the persuasion latitude of
                the opposite audience. <strong style="color:#fca5a5;">Avoid for cross-aisle campaigns</strong>;
                use selectively for base mobilization only.
                </div>""",
                unsafe_allow_html=True,
            )
            for _, row in committed.head(5).iterrows():
                st.markdown(
                    f"""<div style="background:#1f2937; border:1px solid #7f1d1d; border-radius:8px;
                    padding:9px 16px; margin-bottom:6px; font-size:0.85rem;">
                    <span style="color:#f87171; font-weight:600;">{row['name']}</span>
                    <span style="color:#6b7280; margin-left:10px;">{row['sjt_tier']}</span>
                    <span style="color:#9ca3af; margin-left:10px;">Lean: {row['partisan_lean']:.2f}</span>
                    </div>""",
                    unsafe_allow_html=True,
                )

        st.markdown("---")

        # ── Export ────────────────────────────────────────────
        export_cols = [
            "name", "channel", "issue_area", "sjt_tier", "primary_frame",
            "all_reach_pct", "dem_reach_pct", "rep_reach_pct",
            "elite_lift", "partisan_lean", "bipartisan_score",
        ]
        export_df = ranked[export_cols].copy()
        export_df.columns = [
            "Name", "Channel", "Issue Area", "SJT Tier", "Primary Frame",
            "All Elite %", "Dem %", "Rep %", "Elite Lift", "Partisan Lean", "Bipartisan Score",
        ]

        csv_buf = io.BytesIO()
        export_df.to_csv(csv_buf, index=False)
        csv_buf.seek(0)

        st.download_button(
            label="⬇ Download target list (CSV)",
            data=csv_buf,
            file_name=f"ppit_targets_{partisan_target.lower().replace(' ','_')}.csv",
            mime="text/csv",
        )
