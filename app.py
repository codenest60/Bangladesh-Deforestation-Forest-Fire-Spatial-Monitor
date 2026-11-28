"""
ADS 0613-216: Data Visualization Lab — Project 10 (Roll: 251035025, Sourav Roy)
Stage 4: Interactive Bangladesh Deforestation & Forest Fire Spatial Monitor (Streamlit)

Features required by Course Manual (Section 4.10):
- Year-range sliders (2016-2025)
- Forest reserve selectors & division filters
- Fire risk alert panels (Critical & High risk active warnings with visual risk bars)
- Synchronized interactive Plotly Map (active fire hotspots) & 10-year canopy loss time-series
- Integrated Stage 1 (Cloud Imputation & NDVI Norm), Stage 2 (Heatmaps, Boxplots, Multi-Spectral),
  and Stage 5 (Color Contrast Bias Audit & Linear Regression Trend Lines)
"""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from scipy import stats
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent
DATA_DIR = ROOT_DIR / "data"
FIG_DIR = ROOT_DIR / "figures"

DIVISION_PALETTE = {
    "Chattogram": "#D55E00",
    "Khulna": "#0072B2",
    "Sylhet": "#009E73",
    "Dhaka/Mymensingh": "#CC79A7",
}

RISK_BADGE_STYLE = {
    "Critical": ("#FFF5F5", "#991B1B", "#DC2626", "#FEE2E2"),
    "High":     ("#FFFBEB", "#9A3412", "#EA580C", "#FFEDD5"),
    "Moderate": ("#FEFCE8", "#854D0E", "#CA8A04", "#FEF3C7"),
    "Low":      ("#ECFDF5", "#065F46", "#059669", "#D1FAE5"),
}

MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
               "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

st.set_page_config(
    page_title="BD Forest Fire & Deforestation Monitor | 251035025",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Modern Forest Command-Center CSS
# ---------------------------------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}

.stApp {
    background-color: #F4F7F5;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #F8FAF9 0%, #EEF4F0 100%);
    border-right: 1px solid #D1DFD6;
}

.block-container {
    padding-top: 1.25rem;
    padding-bottom: 2rem;
    max-width: 1460px;
}

/* Sidebar Brand Box */
.sidebar-brand {
    background: linear-gradient(135deg, #064E3B 0%, #065F46 100%);
    color: #FFFFFF;
    padding: 0.9rem 1rem;
    border-radius: 12px;
    border-bottom: 3px solid #D97706;
    margin-bottom: 0.9rem;
    box-shadow: 0 4px 12px rgba(6, 78, 59, 0.16);
}
.sidebar-brand .brand-tag {
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    color: #A7F3D0;
    text-transform: uppercase;
}
.sidebar-brand .brand-title {
    font-size: 1.02rem;
    font-weight: 700;
    margin-top: 2px;
    color: #FFFFFF;
}
.sidebar-brand .brand-meta {
    font-size: 0.78rem;
    color: #D1FAE5;
    margin-top: 3px;
}

/* Hero Banner */
.gub-hero {
    background: linear-gradient(120deg, #053E2F 0%, #065F46 58%, #047857 100%);
    padding: 1.25rem 1.6rem;
    border-radius: 16px;
    color: #FFFFFF;
    margin-bottom: 1.1rem;
    border-left: 6px solid #F59E0B;
    box-shadow: 0 10px 24px rgba(6, 78, 59, 0.14);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 1rem;
}
.gub-hero h1 {
    margin: 0;
    font-size: 1.62rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    color: #FFFFFF;
}
.gub-hero .hero-sub {
    margin: 0.3rem 0 0 0;
    font-size: 0.9rem;
    color: #D1FAE5;
}
.hero-pills {
    display: flex;
    gap: 0.5rem;
    flex-wrap: wrap;
}
.hero-pill {
    background: rgba(255, 255, 255, 0.14);
    border: 1px solid rgba(255, 255, 255, 0.24);
    padding: 0.35rem 0.75rem;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 600;
    color: #ECFDF5;
    backdrop-filter: blur(4px);
}
.hero-pill-gold {
    background: rgba(245, 158, 11, 0.22);
    border: 1px solid rgba(251, 191, 36, 0.55);
    color: #FEF3C7;
}

/* KPI Stat Cards */
.kpi-card {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-top: 4px solid #065F46;
    border-radius: 14px;
    padding: 0.95rem 1.05rem;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
    transition: transform 0.15s ease, box-shadow 0.15s ease;
    height: 100%;
}
.kpi-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 20px rgba(6, 78, 59, 0.09);
}
.kpi-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.3rem;
}
.kpi-label {
    font-size: 0.78rem;
    font-weight: 600;
    color: #475569;
    text-transform: uppercase;
    letter-spacing: 0.04em;
}
.kpi-badge {
    font-size: 0.7rem;
    font-weight: 700;
    padding: 0.15rem 0.5rem;
    border-radius: 999px;
    background: #ECFDF5;
    color: #065F46;
}
.kpi-value {
    font-size: 1.72rem;
    font-weight: 800;
    color: #0F172A;
    line-height: 1.15;
}
.kpi-sub {
    font-size: 0.76rem;
    color: #64748B;
    margin-top: 0.25rem;
}

/* Section Title Ribbon */
.section-ribbon {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin: 1.05rem 0 0.6rem 0;
}
.section-ribbon h3 {
    margin: 0;
    font-size: 1.05rem;
    font-weight: 700;
    color: #0F172A;
}
.section-caption {
    font-size: 0.8rem;
    color: #64748B;
}

/* Alert Cards */
.alert-card {
    padding: 0.85rem 1rem;
    border-radius: 12px;
    border: 1px solid;
    border-left: 5px solid;
    margin-bottom: 0.65rem;
    box-shadow: 0 3px 10px rgba(15, 23, 42, 0.04);
}
.alert-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 0.4rem;
    margin-bottom: 0.25rem;
}
.alert-title {
    font-size: 0.92rem;
    font-weight: 700;
}
.alert-pill {
    font-size: 0.68rem;
    font-weight: 800;
    padding: 0.14rem 0.5rem;
    border-radius: 999px;
    letter-spacing: 0.05em;
}
.alert-meta {
    font-size: 0.8rem;
    opacity: 0.92;
    margin-bottom: 0.45rem;
}
.risk-track {
    width: 100%;
    height: 6px;
    background: rgba(15, 23, 42, 0.08);
    border-radius: 999px;
    overflow: hidden;
    margin-bottom: 0.45rem;
}
.risk-fill {
    height: 100%;
    border-radius: 999px;
}
.alert-stats {
    display: flex;
    justify-content: space-between;
    font-size: 0.78rem;
    font-weight: 600;
}

/* Pill Tabs Styling */
div[data-baseweb="tab-list"] {
    background: #FFFFFF;
    padding: 0.35rem;
    border-radius: 12px;
    border: 1px solid #E2E8F0;
    gap: 0.35rem;
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.03);
    margin-top: 0.4rem;
}
button[role="tab"] {
    border-radius: 9px !important;
    padding: 0.45rem 0.9rem !important;
    font-weight: 600 !important;
    font-size: 0.84rem !important;
    color: #334155 !important;
    border: none !important;
}
button[role="tab"][aria-selected="true"] {
    background: #065F46 !important;
    color: #FFFFFF !important;
    box-shadow: 0 2px 6px rgba(6, 95, 70, 0.25) !important;
}
div[data-baseweb="tab-highlight"] {
    display: none !important;
}

/* Card wrappers */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: #FFFFFF;
    border-radius: 14px !important;
    border: 1px solid #E2E8F0 !important;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.035);
    padding: 0.35rem 0.55rem;
}
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_datasets():
    df_grid = pd.read_csv(DATA_DIR / "bangladesh_forest_reserves_cleaned.csv")
    df_fire = pd.read_csv(DATA_DIR / "bangladesh_fire_hotspots_cleaned.csv")
    df_10yr = pd.read_csv(DATA_DIR / "bangladesh_canopy_loss_10yr.csv")
    df_clean = pd.read_csv(DATA_DIR / "data_cleaning_summary.csv")
    with open(DATA_DIR / "stage5_statistical_audit.json", "r", encoding="utf-8") as f:
        audit_json = json.load(f)
    return df_grid, df_fire, df_10yr, df_clean, audit_json


df_grid, df_fire, df_10yr, df_clean, audit_json = load_datasets()

# ---------------------------------------------------------------------------
# Sidebar Controls
# ---------------------------------------------------------------------------
st.sidebar.markdown("""
<div class="sidebar-brand">
  <div class="brand-tag">Green University of Bangladesh</div>
  <div class="brand-title">Forest Watch Control Deck</div>
  <div class="brand-meta">ADS 0613-216 &bull; Sourav Roy (251035025)</div>
</div>
""", unsafe_allow_html=True)

preset = st.query_params.get("preset", "")
year_min, year_max = int(df_grid["year"].min()), int(df_grid["year"].max())
default_years = (2020, 2025) if preset == "cht_dry" else (year_min, year_max)

with st.sidebar.expander("Temporal & Seasonal Filters", expanded=True):
    year_range = st.slider(
        "Year-Range Filter",
        min_value=year_min,
        max_value=year_max,
        value=default_years,
        step=1,
    )
    all_seasons = ["Winter (Dec-Feb)", "Pre-Monsoon Dry (Mar-May)", "Monsoon (Jun-Sep)", "Post-Monsoon (Oct-Nov)"]
    default_seasons = ["Pre-Monsoon Dry (Mar-May)"] if preset == "cht_dry" else all_seasons
    selected_seasons = st.multiselect(
        "Season Filter",
        options=all_seasons,
        default=default_seasons,
    )

with st.sidebar.expander("Spatial Reserve Filters", expanded=True):
    all_divisions = sorted(df_grid["division"].unique().tolist())
    default_divs = ["Chattogram"] if preset == "cht_dry" else all_divisions
    selected_divisions = st.multiselect(
        "Ecological Division",
        options=all_divisions,
        default=default_divs,
    )
    avail_reserves = sorted(
        df_grid.loc[df_grid["division"].isin(selected_divisions), "reserve_name"].unique().tolist()
    )
    selected_reserves = st.multiselect(
        "Forest Reserve Selector",
        options=avail_reserves,
        default=avail_reserves,
    )

with st.sidebar.expander("Alert & Accessibility Audit", expanded=True):
    risk_threshold = st.slider(
        "Fire Risk Alert Threshold (0–100)",
        min_value=25,
        max_value=85,
        value=52,
        step=1,
        help="Reserves exceeding this peak Fire Risk Score appear in the Live Fire Risk Alert Panel.",
    )
    accessible_mode = st.toggle(
        "CVD-Safe Okabe-Ito / Cividis Palette",
        value=True,
        help="Switches map & heatmap palettes between WCAG/CVD-audited Cividis and standard thermal scales.",
    )

# Filter datasets
f_grid = df_grid[
    df_grid["year"].between(year_range[0], year_range[1])
    & df_grid["reserve_name"].isin(selected_reserves)
    & df_grid["season"].isin(selected_seasons)
].copy()

f_fire = df_fire[
    df_fire["year"].between(year_range[0], year_range[1])
    & df_fire["reserve_name"].isin(selected_reserves)
    & df_fire["season"].isin(selected_seasons)
].copy()

f_10yr = df_10yr[
    df_10yr["year"].between(year_range[0], year_range[1])
    & df_10yr["reserve_name"].isin(selected_reserves)
].copy()

st.sidebar.info(f"Active Telemetry Scope: **{len(f_grid):,} / {len(df_grid):,}** grid-months across **{len(selected_reserves)}** reserves.")

# ---------------------------------------------------------------------------
# Hero Header Banner
# ---------------------------------------------------------------------------
st.markdown(f"""
<div class="gub-hero">
  <div>
    <h1>Bangladesh Deforestation &amp; Forest Fire Spatial Monitor</h1>
    <p class="hero-sub">Project 10 &bull; Comprehensive 5-Stage Visual Analytics Pipeline &bull; Dept. of Artificial Intelligence &amp; Data Science</p>
  </div>
  <div class="hero-pills">
    <span class="hero-pill">Window: {year_range[0]}–{year_range[1]}</span>
    <span class="hero-pill">{len(selected_reserves)} / 10 Reserves</span>
    <span class="hero-pill hero-pill-gold">Roll: 251035025 &bull; Sec 251 D1</span>
  </div>
</div>
""", unsafe_allow_html=True)

if f_grid.empty:
    st.warning("No records match your current filter selection. Please select at least one Division, Reserve, and Season.")
    st.stop()

# ---------------------------------------------------------------------------
# Custom KPI Cards Row
# ---------------------------------------------------------------------------
total_loss = f_grid["forest_loss_ha"].sum()
cht_loss = f_grid.loc[f_grid["division"] == "Chattogram", "forest_loss_ha"].sum()
cht_share = (100.0 * cht_loss / total_loss) if total_loss > 0 else 0.0
total_hotspots = len(f_fire)
mean_ndvi = f_grid["ndvi_minmax"].mean()
peak_frp = f_fire["frp_mw"].max() if not f_fire.empty else 0.0
mean_lst = f_grid["lst_celsius"].mean()
dry_hotspots = int((f_fire["month"].isin([3, 4, 5])).sum()) if not f_fire.empty else 0

kpi_specs = [
    ("Total Canopy Loss", f"{total_loss:,.0f} ha", f"{cht_share:.1f}% Chattogram Div.", "10-Yr Footprint", "#D55E00"),
    ("Active Fire Hotspots", f"{total_hotspots:,}", f"{dry_hotspots:,} in Pre-Monsoon Dry", "MODIS / VIIRS", "#DC2626"),
    ("Mean Norm. NDVI", f"{mean_ndvi:.3f}", f"Raw median {f_grid['ndvi_reflectance'].median():.3f}", "Scale [0, 1]", "#059669"),
    ("Peak Fire Power", f"{peak_frp:.1f} MW", "Single-detection max FRP", "Thermal Intensity", "#D97706"),
    ("Mean Surface Temp", f"{mean_lst:.1f} °C", f"Max LST {f_grid['lst_celsius'].max():.1f}°C", "35°C Risk Line", "#0072B2"),
]

kpi_cols = st.columns(5)
for col, (lbl, val, sub, badge, accent) in zip(kpi_cols, kpi_specs):
    with col:
        st.markdown(f"""
        <div class="kpi-card" style="border-top-color:{accent};">
          <div class="kpi-top">
            <span class="kpi-label">{lbl}</span>
            <span class="kpi-badge">{badge}</span>
          </div>
          <div class="kpi-value">{val}</div>
          <div class="kpi-sub">{sub}</div>
        </div>
        """, unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Stage 4 Fire Risk Alert Panel
# ---------------------------------------------------------------------------
alert_summary = (
    f_grid.groupby(["reserve_name", "division", "forest_type"], as_index=False)
    .agg(
        peak_risk=("fire_risk_score", "max"),
        mean_risk=("fire_risk_score", "mean"),
        hotspots=("thermal_anomaly_count", "sum"),
        peak_lst=("lst_celsius", "max"),
        loss_ha=("forest_loss_ha", "sum"),
    )
    .sort_values("peak_risk", ascending=False)
)
triggered_alerts = alert_summary[alert_summary["peak_risk"] >= risk_threshold]

st.markdown(f"""
<div class="section-ribbon">
  <h3>Live Fire Risk Alert Panel</h3>
  <span class="section-caption">Threshold &ge; <b>{risk_threshold}/100</b> &bull; <b>{len(triggered_alerts)}</b> of {len(alert_summary)} active reserve(s) flagged</span>
</div>
""", unsafe_allow_html=True)

if triggered_alerts.empty:
    st.success(f"All selected reserves remain below Fire Risk Threshold ({risk_threshold}/100) for the chosen filter window.")
else:
    cols = st.columns(min(3, len(triggered_alerts)))
    for i, (_, row) in enumerate(triggered_alerts.head(6).iterrows()):
        lvl = "Critical" if row["peak_risk"] >= 72 else ("High" if row["peak_risk"] >= 52 else "Moderate")
        bg, fg, border, pill_bg = RISK_BADGE_STYLE[lvl]
        pct = min(100.0, max(0.0, float(row["peak_risk"])))
        with cols[i % len(cols)]:
            st.markdown(
                f"""
                <div class="alert-card" style="background:{bg}; border-color:#E2E8F0; border-left-color:{border}; color:{fg};">
                  <div class="alert-head">
                    <span class="alert-title">{row['reserve_name']}</span>
                    <span class="alert-pill" style="background:{pill_bg}; color:{fg};">{lvl.upper()}</span>
                  </div>
                  <div class="alert-meta">{row['division']} &bull; {row['forest_type']}</div>
                  <div class="risk-track"><div class="risk-fill" style="width:{pct:.1f}%; background:{border};"></div></div>
                  <div class="alert-stats">
                    <span>Risk: {row['peak_risk']:.1f}/100</span>
                    <span>Hotspots: {int(row['hotspots'])}</span>
                    <span>Max LST: {row['peak_lst']:.1f}°C</span>
                    <span>Loss: {row['loss_ha']:,.0f} ha</span>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

# ---------------------------------------------------------------------------
# 5-Stage Interactive Navigation Tabs
# ---------------------------------------------------------------------------
tab_spatial, tab_s1, tab_s2, tab_s5, tab_data = st.tabs([
    "Stage 3 & 4: Spatial Mapbox & 10-Yr Time-Series",
    "Stage 1: Cloud Imputation & NDVI Prep",
    "Stage 2: Heatmaps, Box Plots & Multi-Spectral",
    "Stage 5: Ethics, Color Audit & Regression",
    "Cleaned Dataset Explorer",
])

with tab_spatial:
    c_map, c_ts = st.columns([1.12, 1.0])

    with c_map:
        with st.container(border=True):
            st.markdown("**Active Forest Fire Hotspot Map (Plotly Interactive Map)**")
            map_scale = "Cividis" if accessible_mode else "Inferno"
            if not f_fire.empty:
                fig_map = px.scatter_map(
                    f_fire,
                    lat="hotspot_lat",
                    lon="hotspot_lon",
                    color="frp_mw",
                    size="est_burn_area_ha",
                    size_max=14,
                    opacity=0.72,
                    color_continuous_scale=map_scale,
                    hover_name="reserve_name",
                    hover_data={
                        "division": True,
                        "acq_date": True,
                        "satellite": True,
                        "confidence_pct": True,
                        "frp_mw": ":.1f",
                        "est_burn_area_ha": ":.1f",
                        "suspected_driver": True,
                        "hotspot_lat": ":.3f",
                        "hotspot_lon": ":.3f",
                    },
                    zoom=5.75,
                    center={"lat": float(f_fire["hotspot_lat"].mean()), "lon": float(f_fire["hotspot_lon"].mean())},
                    map_style="carto-positron",
                    height=510,
                )
                fig_map.update_layout(
                    margin={"r": 0, "t": 6, "l": 0, "b": 0},
                    coloraxis_colorbar={"title": "FRP (MW)", "thickness": 14},
                )
                st.plotly_chart(fig_map, use_container_width=True)
            else:
                st.info("No active fire hotspot detections in the selected filter window.")

    with c_ts:
        with st.container(border=True):
            st.markdown("**10-Year Canopy Loss Time-Series & Live OLS Trend**")
            ann_filt = f_10yr.groupby(["year", "division"], as_index=False)["annual_loss_ha"].sum()
            fig_ts = px.line(
                ann_filt,
                x="year",
                y="annual_loss_ha",
                color="division",
                markers=True,
                template="plotly_white",
                color_discrete_map=DIVISION_PALETTE,
                labels={"year": "Year", "annual_loss_ha": "Canopy Loss (ha)", "division": "Division"},
                height=255,
            )
            nat_filt = f_10yr.groupby("year", as_index=False)["annual_loss_ha"].sum()
            if len(nat_filt) >= 2:
                reg = stats.linregress(nat_filt["year"].to_numpy(dtype=float), nat_filt["annual_loss_ha"].to_numpy(dtype=float))
                fig_ts.add_trace(go.Scatter(
                    x=nat_filt["year"],
                    y=reg.intercept + reg.slope * nat_filt["year"],
                    mode="lines",
                    name=f"OLS Trend ({reg.slope:+.1f} ha/yr)",
                    line={"color": "#0F172A", "width": 2.5, "dash": "dash"},
                ))
            fig_ts.update_layout(
                margin={"r": 6, "t": 10, "l": 6, "b": 6},
                legend={"orientation": "h", "y": -0.28, "font": {"size": 11}},
            )
            st.plotly_chart(fig_ts, use_container_width=True)

        with st.container(border=True):
            st.markdown("**Seasonal Canopy Loss & Thermal Hotspot Pulse**")
            seas_m = f_grid.groupby("month", as_index=False).agg(
                loss_ha=("forest_loss_ha", "mean"),
                hotspots=("thermal_anomaly_count", "sum"),
            )
            seas_m["month_name"] = seas_m["month"].map(lambda m: MONTH_NAMES[m - 1])
            fig_seas = px.bar(
                seas_m,
                x="month_name",
                y="loss_ha",
                color="hotspots",
                template="plotly_white",
                color_continuous_scale="Cividis" if accessible_mode else "YlOrRd",
                labels={"month_name": "Month", "loss_ha": "Mean Loss (ha)", "hotspots": "Hotspots"},
                height=225,
            )
            fig_seas.update_layout(margin={"r": 6, "t": 10, "l": 6, "b": 6}, coloraxis_colorbar={"thickness": 14})
            st.plotly_chart(fig_seas, use_container_width=True)

with tab_s1:
    with st.container(border=True):
        st.markdown("**Stage 1: Satellite Telemetry Cleaning & Cloud Imputation Audit**")
        st.dataframe(df_clean, use_container_width=True, hide_index=True)

    c1, c2 = st.columns(2)
    with c1:
        with st.container(border=True):
            imp_counts = f_grid["imputation_status"].value_counts().reset_index()
            imp_counts.columns = ["Imputation Status", "Grid Observations"]
            fig_imp = px.pie(
                imp_counts,
                names="Imputation Status",
                values="Grid Observations",
                hole=0.48,
                color_discrete_sequence=["#009E73", "#0072B2", "#E69F00"],
                title="Cloud-Masked & Gap Imputation Share",
            )
            fig_imp.update_layout(margin={"t": 45, "b": 15, "l": 10, "r": 10})
            st.plotly_chart(fig_imp, use_container_width=True)
    with c2:
        with st.container(border=True):
            fig_ndvi = px.histogram(
                f_grid,
                x="ndvi_minmax",
                color="division",
                nbins=30,
                barmode="overlay",
                template="plotly_white",
                color_discrete_map=DIVISION_PALETTE,
                labels={"ndvi_minmax": "Min-Max Normalized NDVI [0, 1]"},
                title="Normalized NDVI Distribution Across Selected Divisions",
            )
            fig_ndvi.update_layout(margin={"t": 45, "b": 15, "l": 10, "r": 10})
            st.plotly_chart(fig_ndvi, use_container_width=True)

with tab_s2:
    with st.container(border=True):
        st.markdown("**Stage 2A: Monthly Forest Loss Heatmap (Filtered Reserves)**")
        heat_p = (
            f_grid.groupby(["reserve_name", "month"], as_index=False)["forest_loss_ha"]
            .mean()
            .pivot(index="reserve_name", columns="month", values="forest_loss_ha")
        )
        heat_p.columns = [MONTH_NAMES[m - 1] for m in heat_p.columns]
        fig_hm = px.imshow(
            heat_p,
            text_auto=".1f",
            color_continuous_scale="Cividis" if accessible_mode else "YlOrBr",
            aspect="auto",
            labels={"x": "Month", "y": "Reserve", "color": "Mean Loss (ha)"},
            height=390,
        )
        fig_hm.update_layout(margin={"t": 10, "b": 15, "l": 10, "r": 10})
        st.plotly_chart(fig_hm, use_container_width=True)

    c_box, c_spec = st.columns(2)
    with c_box:
        with st.container(border=True):
            fig_box = px.box(
                f_grid,
                y="reserve_name",
                x="lst_celsius",
                color="division",
                template="plotly_white",
                color_discrete_map=DIVISION_PALETTE,
                labels={"lst_celsius": "Land Surface Temp (°C)", "reserve_name": "Forest Reserve"},
                title="Stage 2B: Temperature Distribution Box Plots by Reserve",
                height=420,
            )
            st.plotly_chart(fig_box, use_container_width=True)

    with c_spec:
        with st.container(border=True):
            fig_spec = px.scatter(
                f_grid,
                x="band_b11_swir",
                y="band_b8_nir",
                color="ndvi_minmax",
                size="frp_mw",
                template="plotly_white",
                color_continuous_scale="Viridis",
                hover_name="reserve_name",
                hover_data=["date", "lst_celsius", "thermal_anomaly_count"],
                labels={"band_b11_swir": "SWIR Reflectance (B11)", "band_b8_nir": "NIR Reflectance (B8)", "ndvi_minmax": "Norm NDVI"},
                title="Stage 2C: Multi-Spectral SWIR vs. NIR Scatter (Sized by FRP)",
                height=420,
            )
            st.plotly_chart(fig_spec, use_container_width=True)

with tab_s5:
    s5_cols = st.columns(4)
    s5_cards = [
        ("National OLS Slope", f"+{audit_json['national_ols']['slope_ha_per_yr']} ha/yr", f"R² = {audit_json['national_ols']['r_squared']}", "#D55E00"),
        ("Seasonal ANOVA F-Stat", f"{audit_json['anova']['seasonal_loss_f']}", f"p = {audit_json['anova']['seasonal_loss_p']:.2e}", "#0072B2"),
        ("WCAG Audited Text", f"{audit_json['accessibility_audit']['wcag_dark_on_white']}:1 (AAA)", f"vs Yellow {audit_json['accessibility_audit']['wcag_yellow_on_white']}:1 FAIL", "#059669"),
        ("CVD Min Separation", f"{audit_json['accessibility_audit']['cvd_audited_min_adj_dist']}", f"vs Biased {audit_json['accessibility_audit']['cvd_biased_min_adj_dist']}", "#882255"),
    ]
    for col, (lbl, val, sub, accent) in zip(s5_cols, s5_cards):
        with col:
            st.markdown(f"""
            <div class="kpi-card" style="border-top-color:{accent}; margin-bottom:0.75rem;">
              <div class="kpi-label">{lbl}</div>
              <div class="kpi-value" style="font-size:1.48rem; margin-top:4px;">{val}</div>
              <div class="kpi-sub">{sub}</div>
            </div>
            """, unsafe_allow_html=True)

    c_aud1, c_aud2 = st.columns(2)
    with c_aud1:
        with st.container(border=True):
            st.markdown("**Color Accessibility & Deuteranopia Audit (300 DPI Export)**")
            st.image(str(FIG_DIR / "stage5_color_contrast_bias_audit.png"), use_container_width=True)
    with c_aud2:
        with st.container(border=True):
            st.markdown("**Linear Regression Deforestation Trend Analytics**")
            st.image(str(FIG_DIR / "stage5_linear_regression_deforestation.png"), use_container_width=True)

    with st.container(border=True):
        st.markdown("**Reserve-Wise OLS Deforestation Regression Slopes (2016–2025)**")
        st.dataframe(pd.DataFrame(audit_json["reserve_regressions"]), use_container_width=True, hide_index=True)

with tab_data:
    with st.container(border=True):
        st.markdown("**Cleaned Bangladesh Satellite Telemetry Dataset Preview**")
        st.dataframe(f_grid.head(200), use_container_width=True, hide_index=True)
        csv_bytes = f_grid.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Download Filtered Cleaned Dataset (.csv)",
            data=csv_bytes,
            file_name=f"bangladesh_forest_cleaned_{year_range[0]}_{year_range[1]}.csv",
            mime="text/csv",
        )
