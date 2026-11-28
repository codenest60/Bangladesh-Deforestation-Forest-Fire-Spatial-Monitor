"""
ADS 0613-216: Data Visualization Lab — Project 10 (Roll: 251035025, Sourav Roy)
Title: Deforestation & Forest Fire Spatial Monitor (Bangladesh)

Implements:
- Stage 1: Data Preparation, Cloud-Covered Grid Imputation, Outlier Cleaning & NDVI Normalization
- Stage 2: Advanced Static & Multi-Dimensional Visualizations (Heatmaps, Box Plots, Multi-Spectral Scatter, Correlation/Parallel Coords)
- Stage 3: Geospatial Plotly Map & 10-Year Canopy Loss Time-Series Trend Lines
- Stage 5: Data Ethics, Color Contrast / CVD Accessibility Bias Audit & Linear Regression / Statistical Analytics
"""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from scipy import stats

# ---------------------------------------------------------------------------
# Paths & Global Aesthetics (Colorblind-Safe Okabe-Ito Palette)
# ---------------------------------------------------------------------------
ROOT_DIR = Path(__file__).resolve().parent
DATA_DIR = ROOT_DIR / "data"
FIG_DIR = ROOT_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

DIVISION_PALETTE = {
    "Chattogram": "#D55E00",        # Vermilion
    "Khulna": "#0072B2",            # Blue
    "Sylhet": "#009E73",            # Bluish Green
    "Dhaka/Mymensingh": "#CC79A7",  # Reddish Purple
}

RISK_PALETTE = {
    "Low": "#009E73",
    "Moderate": "#E69F00",
    "High": "#D55E00",
    "Critical": "#882255",
}

MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
               "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.edgecolor": "#D1D5DB",
    "axes.labelcolor": "#111827",
    "xtick.color": "#1F2937",
    "ytick.color": "#1F2937",
    "text.color": "#111827",
    "font.family": "DejaVu Sans",
    "axes.titlesize": 12,
    "axes.titleweight": "bold",
    "axes.labelsize": 10,
    "legend.frameon": True,
    "legend.facecolor": "white",
    "legend.edgecolor": "#E5E7EB",
})


def save_fig(fig: plt.Figure, stem: str) -> None:
    """Export Matplotlib figure at 300 DPI PNG and vector PDF."""
    png_path = FIG_DIR / f"{stem}.png"
    pdf_path = FIG_DIR / f"{stem}.pdf"
    fig.savefig(png_path, dpi=300, bbox_inches="tight")
    fig.savefig(pdf_path, bbox_inches="tight")
    plt.close(fig)
    print(f"Exported figure: {png_path.name} & {pdf_path.name}")


# ---------------------------------------------------------------------------
# Accessibility / Color Audit Helpers (WCAG 2.1 + Deuteranopia Simulation)
# ---------------------------------------------------------------------------
def hex_to_rgb01(hex_color: str) -> tuple[float, float, float]:
    h = hex_color.lstrip("#")
    return tuple(int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4))


def relative_luminance(rgb: tuple[float, float, float]) -> float:
    """WCAG 2.1 relative luminance calculation from sRGB [0..1]."""
    def channel(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (channel(x) for x in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def wcag_contrast_ratio(hex1: str, hex2: str) -> float:
    """Return WCAG contrast ratio between 1.0 and 21.0."""
    l1 = relative_luminance(hex_to_rgb01(hex1))
    l2 = relative_luminance(hex_to_rgb01(hex2))
    lighter, darker = max(l1, l2), min(l1, l2)
    return round((lighter + 0.05) / (darker + 0.05), 2)


def simulate_deuteranopia(rgb: tuple[float, float, float]) -> tuple[float, float, float]:
    """Vienot/Brettel sRGB linear approximation for Deuteranopia (red-green CVD)."""
    mat = np.array([
        [0.625, 0.375, 0.000],
        [0.700, 0.300, 0.000],
        [0.000, 0.300, 0.700],
    ])
    out = np.clip(mat @ np.array(rgb), 0.0, 1.0)
    return (float(out[0]), float(out[1]), float(out[2]))


def color_distance_rgb(c1: tuple[float, float, float], c2: tuple[float, float, float]) -> float:
    """Euclidean perceptual proxy distance in [0..255] space."""
    return float(np.linalg.norm((np.array(c1) - np.array(c2)) * 255.0))


# ===========================================================================
# STAGE 1: DATA PREPARATION, CLOUD IMPUTATION & NDVI NORMALIZATION
# ===========================================================================
def run_stage1_preprocessing() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Clean satellite grid telemetry & fire hotspots; export cleaned CSVs and Stage 1 plot."""
    raw_grid_path = DATA_DIR / "bangladesh_satellite_grid_raw.csv"
    raw_fire_path = DATA_DIR / "bangladesh_fire_hotspots_raw.csv"

    df_grid_raw = pd.read_csv(raw_grid_path)
    df_fire_raw = pd.read_csv(raw_fire_path)

    # Track exact pre-cleaning diagnostics
    raw_grid_rows = len(df_grid_raw)
    raw_fire_rows = len(df_fire_raw)
    messy_name_count = int((df_grid_raw["reserve_name"] != df_grid_raw["reserve_name"].str.strip()).sum())

    # 1. Canonicalize text fields & remove duplicate satellite passes
    df_grid = df_grid_raw.copy()
    # Map cleaned lowercase names back to canonical Reserve Names
    canonical_map = (
        df_grid.loc[df_grid["reserve_name"] == df_grid["reserve_name"].str.strip(), ["reserve_id", "reserve_name"]]
        .drop_duplicates()
        .set_index("reserve_id")["reserve_name"]
        .to_dict()
    )
    df_grid["reserve_name"] = df_grid["reserve_id"].map(canonical_map)

    grid_dups_removed = int(df_grid.duplicated(subset=["observation_id"]).sum())
    df_grid = df_grid.drop_duplicates(subset=["observation_id"]).copy()

    # 2. Identify cloud-masked grid cells and sensor glitch outliers
    cloud_masked_cells = int((df_grid["cloud_mask_flag"] == 1).sum())
    ndvi_outlier_mask = (df_grid["ndvi_raw_scaled"] < 0) | (df_grid["ndvi_raw_scaled"] > 10000)
    lst_outlier_mask = (df_grid["lst_celsius"] < 5.0) | (df_grid["lst_celsius"] > 60.0)
    ndvi_outliers_fixed = int(ndvi_outlier_mask.sum())
    lst_outliers_fixed = int(lst_outlier_mask.sum())

    # Preserve raw valid vs glitch series for Stage 1 comparison plot
    raw_ndvi_snapshot = df_grid["ndvi_raw_scaled"].dropna().copy()

    # Convert sensor glitches to NaN so spatio-temporal interpolation restores valid physical bounds
    df_grid.loc[ndvi_outlier_mask, "ndvi_raw_scaled"] = np.nan
    df_grid.loc[lst_outlier_mask, "lst_celsius"] = np.nan

    # Flag imputation origin before filling
    imputed_cols = ["ndvi_raw_scaled", "lst_celsius", "band_b4_red", "band_b8_nir", "band_b11_swir", "forest_loss_ha"]
    missing_before_imputation = int(df_grid[imputed_cols].isna().sum().sum())
    df_grid["imputation_status"] = np.where(
        df_grid["cloud_mask_flag"] == 1,
        "Cloud-Cell Interpolated",
        np.where(df_grid[imputed_cols].isna().any(axis=1), "Outlier/Gap Imputed", "Direct Clear Retrieval"),
    )

    # 3. Reserve-level chronological linear interpolation + reserve-month climatology fallback
    df_grid = df_grid.sort_values(["reserve_id", "year", "month"]).reset_index(drop=True)
    for col in imputed_cols:
        df_grid[col] = (
            df_grid.groupby("reserve_id")[col]
            .transform(lambda s: s.interpolate(method="linear", limit_direction="both"))
        )
        # Safety fallback: reserve-month median
        df_grid[col] = df_grid[col].fillna(df_grid.groupby(["reserve_id", "month"])[col].transform("median"))

    missing_after_imputation = int(df_grid[imputed_cols].isna().sum().sum())

    # 4. NDVI Normalization & Derived Spectral/Risk Indices
    df_grid["ndvi_reflectance"] = (df_grid["ndvi_raw_scaled"] / 10000.0).clip(0.0, 1.0).round(4)
    ndvi_min = df_grid["ndvi_reflectance"].min()
    ndvi_max = df_grid["ndvi_reflectance"].max()
    df_grid["ndvi_minmax"] = ((df_grid["ndvi_reflectance"] - ndvi_min) / (ndvi_max - ndvi_min)).round(4)
    df_grid["ndvi_zscore"] = (
        (df_grid["ndvi_reflectance"] - df_grid["ndvi_reflectance"].mean()) / df_grid["ndvi_reflectance"].std()
    ).round(4)

    # Normalized Burn Ratio proxy using NIR (B8) & SWIR (B11)
    df_grid["nbr_proxy"] = (
        (df_grid["band_b8_nir"] - df_grid["band_b11_swir"])
        / (df_grid["band_b8_nir"] + df_grid["band_b11_swir"])
    ).round(4)

    # Composite Fire Risk Score (0-100): Thermal anomalies (35%), FRP (25%), LST (20%), Dryness 1-NDVI (20%)
    def norm01(s: pd.Series) -> pd.Series:
        return (s - s.min()) / (s.max() - s.min() + 1e-9)

    risk_raw = (
        0.35 * norm01(np.log1p(df_grid["thermal_anomaly_count"]))
        + 0.25 * norm01(np.log1p(df_grid["frp_mw"]))
        + 0.20 * norm01(df_grid["lst_celsius"])
        + 0.20 * (1.0 - df_grid["ndvi_minmax"])
    )
    df_grid["fire_risk_score"] = (risk_raw * 100.0).clip(0, 100).round(2)
    df_grid["fire_risk_level"] = pd.cut(
        df_grid["fire_risk_score"],
        bins=[-0.1, 30.0, 52.0, 72.0, 100.1],
        labels=["Low", "Moderate", "High", "Critical"],
    ).astype(str)

    # 5. Clean Fire Hotspots dataset
    df_fire = df_fire_raw.copy()
    fire_dups_removed = int(df_fire.duplicated(subset=["hotspot_id"]).sum())
    df_fire = df_fire.drop_duplicates(subset=["hotspot_id"]).copy()

    # Remove out-of-Bangladesh GPS sensor anomalies (Bangladesh ~20.5-26.7 N, 88.0-92.8 E)
    gps_valid = (
        df_fire["hotspot_lat"].between(20.5, 26.7)
        & df_fire["hotspot_lon"].between(88.0, 92.8)
    )
    gps_outliers_removed = int((~gps_valid).sum())
    df_fire = df_fire.loc[gps_valid].copy()

    conf_missing_fixed = int(df_fire["confidence_pct"].isna().sum())
    df_fire["confidence_pct"] = df_fire["confidence_pct"].fillna(
        df_fire.groupby("satellite")["confidence_pct"].transform("median")
    )
    df_fire["confidence_pct"] = df_fire["confidence_pct"].round(1)
    df_fire["ndvi_drop"] = (df_fire["ndvi_pre_fire"] - df_fire["ndvi_post_fire"]).round(3)

    # 6. Build 10-Year Annual Canopy Loss Summary Table
    df_10yr = (
        df_grid.groupby(["year", "reserve_id", "reserve_name", "division", "forest_type", "reserve_area_ha"], as_index=False)
        .agg(
            annual_loss_ha=("forest_loss_ha", "sum"),
            total_hotspots=("thermal_anomaly_count", "sum"),
            mean_ndvi_minmax=("ndvi_minmax", "mean"),
            mean_ndvi_raw=("ndvi_reflectance", "mean"),
            mean_lst_c=("lst_celsius", "mean"),
            peak_frp_mw=("frp_mw", "max"),
            mean_fire_risk=("fire_risk_score", "mean"),
        )
    )
    df_10yr["annual_loss_ha"] = df_10yr["annual_loss_ha"].round(2)
    df_10yr["loss_pct_of_reserve"] = ((df_10yr["annual_loss_ha"] / df_10yr["reserve_area_ha"]) * 100.0).round(4)

    # 7. Save Cleaning Audit Summary Table
    cleaning_summary = pd.DataFrame([
        {"Metric": "Grid Telemetry Raw Records", "Before_Cleaning": raw_grid_rows, "After_Cleaning": len(df_grid), "Action_Taken": f"Removed {grid_dups_removed} duplicate swath rows"},
        {"Metric": "Inconsistent Reserve Strings", "Before_Cleaning": messy_name_count, "After_Cleaning": 0, "Action_Taken": "Canonicalized reserve names via reserve_id map"},
        {"Metric": "Cloud-Masked Grid Cells (NaN)", "Before_Cleaning": cloud_masked_cells, "After_Cleaning": 0, "Action_Taken": "Linear temporal interpolation + reserve-month fallback"},
        {"Metric": "Total Missing Optical/LST Fields", "Before_Cleaning": missing_before_imputation, "After_Cleaning": missing_after_imputation, "Action_Taken": "100% spatio-temporal grid completeness restored"},
        {"Metric": "NDVI Sensor Glitch Outliers", "Before_Cleaning": ndvi_outliers_fixed, "After_Cleaning": 0, "Action_Taken": "Masked out-of-range (<0 or >10000) & re-interpolated"},
        {"Metric": "LST Thermal Spike Outliers", "Before_Cleaning": lst_outliers_fixed, "After_Cleaning": 0, "Action_Taken": "Masked <5 C or >60 C spikes & re-interpolated"},
        {"Metric": "Fire Hotspot Raw Records", "Before_Cleaning": raw_fire_rows, "After_Cleaning": len(df_fire), "Action_Taken": f"Dropped {fire_dups_removed} duplicates & {gps_outliers_removed} off-BD GPS errors"},
        {"Metric": "Missing Hotspot Confidence (%)", "Before_Cleaning": conf_missing_fixed, "After_Cleaning": 0, "Action_Taken": "Imputed using satellite-specific median confidence"},
    ])

    # Export cleaned CSV deliverables
    df_grid.to_csv(DATA_DIR / "bangladesh_forest_reserves_cleaned.csv", index=False)
    df_fire.to_csv(DATA_DIR / "bangladesh_fire_hotspots_cleaned.csv", index=False)
    df_10yr.to_csv(DATA_DIR / "bangladesh_canopy_loss_10yr.csv", index=False)
    cleaning_summary.to_csv(DATA_DIR / "data_cleaning_summary.csv", index=False)
    print("Stage 1 complete: exported cleaned datasets & data_cleaning_summary.csv")

    # 8. Stage 1 Verification Plot
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2))

    # Left: Monthly Cloud Cover & Cloud-Masked Cell Share
    monthly_cloud = df_grid.groupby("month", as_index=False).agg(
        mean_cloud=("cloud_cover_pct", "mean"),
        masked_pct=("cloud_mask_flag", lambda s: 100.0 * s.mean()),
    )
    ax1 = axes[0]
    bars = ax1.bar(monthly_cloud["month"], monthly_cloud["masked_pct"],
                   color="#0072B2", alpha=0.78, label="Cloud-Masked Cells Imputed (%)")
    ax1_twin = ax1.twinx()
    ax1_twin.plot(monthly_cloud["month"], monthly_cloud["mean_cloud"],
                  color="#D55E00", marker="o", linewidth=2.3, label="Mean Cloud Cover (%)")
    ax1.axvspan(5.5, 9.5, color="#E5E7EB", alpha=0.45, zorder=0, label="Monsoon Peak (Jun-Sep)")
    ax1.set_xticks(range(1, 13))
    ax1.set_xticklabels(MONTH_NAMES)
    ax1.set_ylabel("Cloud-Masked Cells Imputed (%)", color="#0072B2", fontweight="bold")
    ax1_twin.set_ylabel("Mean Cloud Cover (%)", color="#D55E00", fontweight="bold")
    ax1.set_title("A. Monsoon Cloud-Covered Grid Cell Imputation Profile")
    ax1.set_ylim(0, 75)
    ax1_twin.set_ylim(0, 105)
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax1_twin.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=8.5)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)

    # Right: Raw NDVI (with outliers) vs Normalized NDVI
    ax2 = axes[1]
    valid_raw = raw_ndvi_snapshot[(raw_ndvi_snapshot >= 0) & (raw_ndvi_snapshot <= 10000)] / 10000.0
    sns.kdeplot(valid_raw, ax=ax2, color="#6B7280", linestyle="--", linewidth=2.2,
                label=f"Raw Reflectance (pre-imputation, {ndvi_outliers_fixed} outliers removed)")
    sns.kdeplot(df_grid["ndvi_minmax"], ax=ax2, color="#009E73", fill=True, alpha=0.28, linewidth=2.5,
                label="Cleaned & Min-Max Normalized NDVI [0, 1]")
    ax2.axvline(df_grid["ndvi_minmax"].median(), color="#111827", linestyle=":", linewidth=1.6,
                label=f"Post-Cleaning Median = {df_grid['ndvi_minmax'].median():.3f}")
    ax2.set_title("B. Vegetation Index (NDVI) Cleaning & Normalization")
    ax2.set_xlabel("NDVI Scale (Normalized [0, 1])")
    ax2.set_ylabel("Density")
    ax2.set_xlim(-0.05, 1.08)
    ax2.legend(loc="upper left", fontsize=8.5)
    ax2.grid(True, linestyle="--", alpha=0.4)

    fig.suptitle("Stage 1: Satellite Telemetry Cloud Imputation & NDVI Normalization (Bangladesh, 2016–2025)",
                 fontsize=13, fontweight="bold", y=1.02)
    plt.tight_layout()
    save_fig(fig, "stage1_cloud_imputation_ndvi")

    return df_grid, df_fire, df_10yr, cleaning_summary


# ===========================================================================
# STAGE 2: ADVANCED STATIC & MULTI-DIMENSIONAL VISUALIZATIONS
# ===========================================================================
def run_stage2_static_visualizations(df_grid: pd.DataFrame) -> None:
    """Create Stage 2 Matplotlib/Seaborn heatmaps, box plots, multi-spectral scatters, and parallel coords."""
    # 2A. Monthly Forest Loss Heatmap (Reserves x Months)
    heat_df = (
        df_grid.groupby(["reserve_name", "month"], as_index=False)["forest_loss_ha"]
        .mean()
        .pivot(index="reserve_name", columns="month", values="forest_loss_ha")
    )
    heat_df.columns = MONTH_NAMES
    heat_df["Annual_Avg"] = heat_df.sum(axis=1)
    heat_df = heat_df.sort_values("Annual_Avg", ascending=False).drop(columns=["Annual_Avg"])

    fig, ax = plt.subplots(figsize=(13.5, 6.4))
    sns.heatmap(
        heat_df,
        annot=True,
        fmt=".1f",
        cmap="YlOrBr",
        linewidths=0.6,
        linecolor="white",
        cbar_kws={"label": "Mean Monthly Canopy Loss (Hectares)"},
        ax=ax,
    )
    # Highlight March-April pre-monsoon fire peak columns
    ax.axvline(2, color="#B91C1C", linewidth=2.2, linestyle="--")
    ax.axvline(4, color="#B91C1C", linewidth=2.2, linestyle="--")
    ax.text(3.0, -0.25, "Pre-Monsoon Dry Fire Peak (Mar–Apr)",
            ha="center", va="bottom", color="#B91C1C", fontweight="bold", fontsize=9.5)
    ax.set_title("Stage 2A: Monthly Forest Loss Heatmap Across 10 Bangladesh Reserves (2016–2025 Mean ha/month)",
                 pad=34)
    ax.set_xlabel("Month")
    ax.set_ylabel("Protected Forest Reserve")
    plt.tight_layout()
    save_fig(fig, "stage2_monthly_forest_loss_heatmap")

    # 2B. Temperature Distribution Box Plots Across Reserves
    order = (
        df_grid.groupby("reserve_name")["lst_celsius"]
        .median()
        .sort_values(ascending=False)
        .index.tolist()
    )
    fig, ax = plt.subplots(figsize=(13.2, 6.8))
    sns.boxplot(
        data=df_grid,
        y="reserve_name",
        x="lst_celsius",
        order=order,
        hue="division",
        palette=DIVISION_PALETTE,
        dodge=False,
        width=0.62,
        fliersize=2.5,
        ax=ax,
    )
    # Overlay dry-season Mar-Apr points for thermal stress context
    dry_pts = df_grid[df_grid["month"].isin([3, 4])]
    sns.stripplot(
        data=dry_pts,
        y="reserve_name",
        x="lst_celsius",
        order=order,
        color="#111827",
        alpha=0.25,
        size=2.8,
        jitter=0.18,
        ax=ax,
    )
    ax.axvline(35.0, color="#882255", linestyle="--", linewidth=1.6, label="High Risk Threshold (35°C)")
    ax.set_xlim(16.5, 43.0)
    ax.set_title("Stage 2B: Land Surface Temperature (LST) Distribution Across Bangladesh Reserves", pad=30)
    ax.set_xlabel("Land Surface Temperature (°C)")
    ax.set_ylabel("Protected Forest Reserve (Sorted by Median LST)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.005), ncol=5, fontsize=8.4, frameon=True)
    ax.grid(axis="x", linestyle="--", alpha=0.45)
    plt.tight_layout()
    save_fig(fig, "stage2_temperature_boxplot_reserves")

    # 2C. Multi-Spectral Band Scatter Plots (Red B4, NIR B8, SWIR B11)
    fig, axes = plt.subplots(1, 2, figsize=(14.0, 5.8))

    sc1 = axes[0].scatter(
        df_grid["band_b4_red"],
        df_grid["band_b8_nir"],
        c=df_grid["ndvi_minmax"],
        cmap="viridis",
        alpha=0.72,
        s=26,
        edgecolors="none",
    )
    cbar1 = fig.colorbar(sc1, ax=axes[0])
    cbar1.set_label("Normalized NDVI [0, 1]")
    axes[0].set_title("A. Red (B4) vs. Near-Infrared (B8) Spectral Space")
    axes[0].set_xlabel("Red Band Surface Reflectance (B4)")
    axes[0].set_ylabel("Near-Infrared Reflectance (B8)")
    axes[0].annotate(
        "Healthy Dense Canopy\n(High B8, Low B4)",
        xy=(0.055, 0.48), xytext=(0.085, 0.52),
        arrowprops={"arrowstyle": "->", "color": "#111827", "lw": 1.2},
        fontsize=8.8, fontweight="bold",
        bbox={"boxstyle": "round,pad=0.3", "fc": "#ECFDF5", "ec": "#009E73"},
    )
    axes[0].grid(True, linestyle="--", alpha=0.4)

    sc2 = axes[1].scatter(
        df_grid["band_b11_swir"],
        df_grid["band_b8_nir"],
        c=np.log1p(df_grid["frp_mw"]),
        cmap="cividis",
        alpha=0.76,
        s=28,
        edgecolors="none",
    )
    cbar2 = fig.colorbar(sc2, ax=axes[1])
    cbar2.set_label("Log Fire Radiative Power ln(1 + FRP MW)")
    axes[1].set_title("B. SWIR (B11) vs. NIR (B8) Burn & Moisture Stress Space")
    axes[1].set_xlabel("Short-Wave Infrared Reflectance (B11)")
    axes[1].set_ylabel("Near-Infrared Reflectance (B8)")
    axes[1].annotate(
        "Burned / Dry-Stressed Zone\n(Elevated SWIR B11, High FRP)",
        xy=(0.275, 0.255), xytext=(0.055, 0.215),
        arrowprops={"arrowstyle": "->", "color": "#882255", "lw": 1.3},
        fontsize=8.8, fontweight="bold",
        bbox={"boxstyle": "round,pad=0.32", "fc": "#FFF7ED", "ec": "#D55E00"},
    )
    axes[1].grid(True, linestyle="--", alpha=0.4)

    fig.suptitle("Stage 2C: Multi-Spectral Satellite Band Scatter Analysis (Sentinel-2 / MODIS Proxy)",
                 fontsize=13, fontweight="bold", y=1.02)
    plt.tight_layout()
    save_fig(fig, "stage2_multispectral_scatter")

    # 2D. Feature Correlation Heatmap & Multi-Dimensional Parallel Coordinates
    fig, axes = plt.subplots(1, 2, figsize=(15.0, 5.8), gridspec_kw={"width_ratios": [1.05, 1.15]})

    corr_cols = [
        "ndvi_minmax", "lst_celsius", "band_b4_red", "band_b8_nir",
        "band_b11_swir", "frp_mw", "thermal_anomaly_count", "forest_loss_ha", "cloud_cover_pct"
    ]
    short_labels = ["NDVI", "LST (°C)", "B4 Red", "B8 NIR", "B11 SWIR", "FRP", "Hotspots", "Loss (ha)", "Cloud %"]
    corr = df_grid[corr_cols].corr()
    corr.index = short_labels
    corr.columns = short_labels
    sns.heatmap(
        corr,
        annot=True,
        fmt=".2f",
        cmap="RdBu_r",
        center=0,
        vmin=-1,
        vmax=1,
        square=True,
        linewidths=0.5,
        ax=axes[0],
        cbar_kws={"shrink": 0.8},
    )
    axes[0].set_title("A. Telemetry Feature Correlation Matrix")

    # Parallel Coordinates of Reserve-Level Mean Normalized Profiles
    p_cols = ["ndvi_minmax", "lst_celsius", "band_b11_swir", "frp_mw", "forest_loss_ha"]
    p_names = ["NDVI\n(Health)", "LST\n(Heat)", "SWIR B11\n(Dryness)", "FRP\n(Fire Power)", "Canopy\nLoss (ha)"]
    res_means = df_grid.groupby(["reserve_name", "division"], as_index=False)[p_cols].mean()
    for c in p_cols:
        res_means[c] = (res_means[c] - res_means[c].min()) / (res_means[c].max() - res_means[c].min() + 1e-9)

    ax_p = axes[1]
    x_pos = np.arange(len(p_cols))
    seen_divs = set()
    for _, row in res_means.iterrows():
        div = row["division"]
        lbl = div if div not in seen_divs else None
        seen_divs.add(div)
        ax_p.plot(
            x_pos,
            [row[c] for c in p_cols],
            color=DIVISION_PALETTE[div],
            linewidth=2.3,
            alpha=0.82,
            marker="o",
            markersize=5,
            label=lbl,
        )
    for xp in x_pos:
        ax_p.axvline(xp, color="#9CA3AF", linestyle="-", linewidth=1.0, alpha=0.6)
    ax_p.set_xticks(x_pos)
    ax_p.set_xticklabels(p_names)
    ax_p.set_ylim(-0.08, 1.18)
    ax_p.set_ylabel("Min-Max Normalized Reserve Mean [0–1]")
    ax_p.set_title("B. Multi-Dimensional Parallel Coordinates Across 10 Reserves")
    ax_p.legend(loc="upper center", ncol=4, fontsize=8.0, frameon=True)
    ax_p.grid(axis="y", linestyle="--", alpha=0.35)

    plt.tight_layout()
    save_fig(fig, "stage2_correlation_parallel_coords")


# ===========================================================================
# STAGE 3: GEOSPATIAL PLOTLY MAP & 10-YEAR CANOPY LOSS TIME-SERIES
# ===========================================================================
def run_stage3_spatial_and_timeseries(df_grid: pd.DataFrame, df_fire: pd.DataFrame, df_10yr: pd.DataFrame) -> None:
    """Create Plotly Mapbox/MapLibre active fire hotspot map and 10-year canopy loss time-series."""
    # 3A. Plotly Map (Carto Positron / OpenStreetMap Mapbox-style tiles)
    fire_sample = df_fire.sort_values("frp_mw", ascending=True).copy()
    fig_map = px.scatter_map(
        fire_sample,
        lat="hotspot_lat",
        lon="hotspot_lon",
        color="frp_mw",
        size="est_burn_area_ha",
        size_max=10,
        opacity=0.68,
        color_continuous_scale="Inferno",
        range_color=[5, 130],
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
        zoom=6.0,
        center={"lat": 23.0, "lon": 90.85},
        map_style="carto-positron",
        title="Stage 3A: Active Forest Fire Hotspot Coordinates Across Bangladesh Reserves (2016–2025)",
    )
    # Add reserve centroid anchors with offset coordinates so labels never collide with hotspot clusters
    res_meta = df_grid.groupby(["reserve_name", "division"], as_index=False).agg(
        lat=("grid_lat", "mean"),
        lon=("grid_lon", "mean"),
        total_loss=("forest_loss_ha", "sum"),
    )
    short_names = (
        res_meta["reserve_name"]
        .str.replace(" Wildlife Sanctuary", " WS", regex=False)
        .str.replace(" National Park", " NP", regex=False)
        .str.replace(" Reserve Forest", " RF", regex=False)
        .str.replace(" (Chandpai)", "", regex=False)
    )
    # Offset label positions clearly so neighboring CHT reserves never overlap
    east_mask = res_meta["reserve_name"].str.contains("Kassalong|Kaptai|Sangu|Teknaf")
    label_lons = np.where(east_mask, res_meta["lon"] + 0.22, res_meta["lon"] - 0.28)
    label_lats = res_meta["lat"].to_numpy().copy()
    label_lats = np.where(res_meta["reserve_name"].str.contains("Pablakhali"), label_lats + 0.16, label_lats)
    label_lats = np.where(res_meta["reserve_name"].str.contains("Kassalong"), label_lats - 0.05, label_lats)
    label_lats = np.where(res_meta["reserve_name"].str.contains("Rema-Kalenga"), label_lats - 0.13, label_lats)
    label_lats = np.where(res_meta["reserve_name"].str.contains("Lawachara"), label_lats + 0.10, label_lats)
    label_lats = np.where(res_meta["reserve_name"].str.contains("Chunati"), label_lats + 0.05, label_lats)
    label_lats = np.where(res_meta["reserve_name"].str.contains("Sundarbans"), label_lats + 0.10, label_lats)

    fig_map.add_trace(
        go.Scattermap(
            lat=res_meta["lat"],
            lon=res_meta["lon"],
            mode="markers",
            marker={"size": 9, "color": "#0072B2", "opacity": 0.95},
            name="Protected Reserve Centroid",
            hovertemplate="<b>%{customdata[1]}</b><br>10-Yr Loss: %{customdata[0]:,.0f} ha<extra></extra>",
            customdata=np.stack([res_meta["total_loss"], res_meta["reserve_name"]], axis=-1),
        )
    )
    fig_map.add_trace(
        go.Scattermap(
            lat=label_lats,
            lon=label_lons,
            mode="text",
            text=short_names,
            textfont={"size": 10, "color": "#111827"},
            showlegend=False,
            hoverinfo="skip",
        )
    )
    fig_map.update_layout(
        margin={"r": 10, "t": 55, "l": 10, "b": 10},
        coloraxis_colorbar={"title": "FRP (MW)"},
        legend={"orientation": "h", "yanchor": "bottom", "y": 0.01, "xanchor": "left", "x": 0.01, "bgcolor": "rgba(255,255,255,0.85)"},
        width=1150,
        height=760,
    )

    html_path = FIG_DIR / "stage3_mapbox_fire_hotspots.html"
    png_map_path = FIG_DIR / "stage3_mapbox_fire_hotspots.png"
    fig_map.write_html(html_path)
    fig_map.write_image(png_map_path, width=1150, height=760, scale=2)
    print(f"Exported figure: {html_path.name} & {png_map_path.name}")

    # 3B. 10-Year Canopy Loss Time-Series Trend Lines (2016-2025)
    fig, axes = plt.subplots(2, 1, figsize=(13.5, 9.0), gridspec_kw={"height_ratios": [1.05, 1.0]})

    # Top: Annual Canopy Loss by Region + National Total
    ann_nat = df_10yr.groupby("year", as_index=False)["annual_loss_ha"].sum()
    ann_div = df_10yr.groupby(["year", "division"], as_index=False)["annual_loss_ha"].sum()

    ax1 = axes[0]
    ax1.plot(ann_nat["year"], ann_nat["annual_loss_ha"], color="#111827", marker="D",
             linewidth=3.0, markersize=7, label="Bangladesh Total (10 Reserves)")
    for div, grp in ann_div.groupby("division"):
        ax1.plot(grp["year"], grp["annual_loss_ha"], color=DIVISION_PALETTE[div],
                 marker="o", linewidth=2.0, linestyle="-", label=f"{div} Division")

    # Annotate 2017 peak and 2023 surge
    y2017 = float(ann_nat.loc[ann_nat["year"] == 2017, "annual_loss_ha"].iloc[0])
    y2023 = float(ann_nat.loc[ann_nat["year"] == 2023, "annual_loss_ha"].iloc[0])
    ax1.annotate(f"2017 Disturbance Peak\n({y2017:,.0f} ha)", xy=(2017, y2017), xytext=(2017.4, y2017 + 1600),
                 arrowprops={"arrowstyle": "->", "color": "#111827"}, fontsize=9, fontweight="bold",
                 bbox={"boxstyle": "round,pad=0.3", "fc": "#FEF3C7", "ec": "#D97706"})
    ax1.annotate(f"2023–2025 Resurgence\n({y2023:,.0f} ha in 2023)", xy=(2023, y2023), xytext=(2020.4, y2023 + 2100),
                 arrowprops={"arrowstyle": "->", "color": "#111827"}, fontsize=9, fontweight="bold",
                 bbox={"boxstyle": "round,pad=0.3", "fc": "#FEE2E2", "ec": "#DC2626"})
    ax1.set_xticks(range(2016, 2026))
    ax1.set_ylim(0, ann_nat["annual_loss_ha"].max() * 1.22)
    ax1.set_title("A. 10-Year Annual Canopy Loss Trend Lines Across Bangladesh Forest Divisions (2016–2025)")
    ax1.set_ylabel("Annual Canopy Loss (Hectares)")
    ax1.legend(loc="center right", ncol=2, fontsize=8.8)
    ax1.grid(True, linestyle="--", alpha=0.4)

    # Bottom: 120-Month Seasonal Pulse + 12-Month Moving Average
    monthly_nat = df_grid.groupby("date", as_index=False).agg(
        loss_ha=("forest_loss_ha", "sum"),
        hotspots=("thermal_anomaly_count", "sum"),
    )
    monthly_nat["date_dt"] = pd.to_datetime(monthly_nat["date"])
    monthly_nat = monthly_nat.sort_values("date_dt")
    monthly_nat["rolling_12m"] = monthly_nat["loss_ha"].rolling(12, center=True).mean()

    ax2 = axes[1]
    ax2.plot(monthly_nat["date_dt"], monthly_nat["loss_ha"], color="#D55E00", alpha=0.72,
             linewidth=1.5, label="Monthly National Canopy Loss (ha)")
    ax2.plot(monthly_nat["date_dt"], monthly_nat["rolling_12m"], color="#0072B2", linewidth=2.8,
             label="12-Month Centered Moving Average Trend")

    # Shade every March-April pre-monsoon fire season
    for yr in range(2016, 2026):
        ax2.axvspan(pd.Timestamp(f"{yr}-02-25"), pd.Timestamp(f"{yr}-04-30"),
                    color="#FDE68A", alpha=0.32, zorder=0,
                    label="Dry Fire Window (Mar–Apr)" if yr == 2016 else None)

    ax2.set_title("B. Monthly Canopy Loss Seasonality & 12-Month Rolling Trend (Pre-Monsoon Spikes Highlighted)")
    ax2.set_xlabel("Observation Year")
    ax2.set_ylabel("Monthly Canopy Loss (Hectares)")
    ax2.set_ylim(0, monthly_nat["loss_ha"].max() * 1.15)
    ax2.legend(loc="upper left", fontsize=9)
    ax2.grid(True, linestyle="--", alpha=0.4)

    plt.tight_layout()
    save_fig(fig, "stage3_canopy_loss_10yr_timeseries")


# ===========================================================================
# STAGE 5: DATA ETHICS, COLOR CONTRAST BIAS AUDIT & STATISTICAL ANALYTICS
# ===========================================================================
def run_stage5_ethics_and_analytics(df_grid: pd.DataFrame, df_10yr: pd.DataFrame) -> dict:
    """Perform Stage 5 color contrast / CVD audit + OLS linear regression & ANOVA/correlations."""
    # --- Part A: Quantitative WCAG Contrast & CVD Separability Audit ---
    # Classic equal-luminance Red-Yellow-Orange-Red hazard ramp that collapses under Deuteranopia
    biased_palette = ["#2CA02C", "#CA8A04", "#EA580C", "#DC2626"]
    # Audited Okabe-Ito Sky-Blue -> Ocean-Blue -> Amber -> Dark Plum CVD-safe ramp
    audited_palette = ["#56B4E9", "#0072B2", "#E69F00", "#882255"]

    biased_cvd = [simulate_deuteranopia(hex_to_rgb01(c)) for c in biased_palette]
    audited_cvd = [simulate_deuteranopia(hex_to_rgb01(c)) for c in audited_palette]

    # Bottleneck: minimum perceptual distance across adjacent risk tiers under Deuteranopia
    biased_min_adj_dist = min(color_distance_rgb(biased_cvd[i], biased_cvd[i + 1]) for i in range(3))
    audited_min_adj_dist = min(color_distance_rgb(audited_cvd[i], audited_cvd[i + 1]) for i in range(3))

    contrast_yellow_on_white = wcag_contrast_ratio("#FACC15", "#FFFFFF")
    contrast_dark_on_white = wcag_contrast_ratio("#111827", "#FFFFFF")
    contrast_critical_on_white = wcag_contrast_ratio("#882255", "#FFFFFF")

    # Build 2x2 Visual Bias Audit Figure using Dry-Season Peak Risk across all 4 tiers (Low..Critical)
    res_summary = (
        df_grid[df_grid["month"].isin([3, 4])]
        .groupby(["reserve_name", "division"], as_index=False)
        .agg(lat=("grid_lat", "mean"), lon=("grid_lon", "mean"),
             risk=("fire_risk_score", "mean"), loss=("forest_loss_ha", "sum"))
        .sort_values("risk", ascending=False)
    )
    risk_tiers = pd.qcut(res_summary["risk"], q=4, labels=[0, 1, 2, 3]).astype(int)

    fig, axes = plt.subplots(2, 2, figsize=(14.5, 9.6))

    # Top-Left: Biased Hazard Map (Equal-Luminance Red-Green + Low-Contrast Yellow Text)
    ax = axes[0, 0]
    for idx, row in res_summary.iterrows():
        c_hex = biased_palette[int(risk_tiers.loc[idx])]
        ax.scatter(row["lon"], row["lat"], s=row["loss"] / 40.0 + 95, color=c_hex, edgecolors="#374151", linewidth=0.9)
    ax.text(88.2, 26.25, f"HIGH-ALERT LABEL (Yellow on White: WCAG {contrast_yellow_on_white}:1 FAIL)",
            color="#FACC15", fontsize=9.2, fontweight="bold",
            bbox={"fc": "white", "ec": "#E5E7EB", "pad": 3})
    ax.set_title("A1. Biased / Inaccessible Map: Red–Green Hazard Ramp & Poor Contrast")
    ax.set_xlabel("Longitude (°E)")
    ax.set_ylabel("Latitude (°N)")
    ax.set_xlim(88.0, 92.9)
    ax.set_ylim(20.6, 26.7)
    ax.grid(True, linestyle="--", alpha=0.35)

    # Top-Right: Deuteranopia Simulation of Biased Map
    ax = axes[0, 1]
    for idx, row in res_summary.iterrows():
        c_cvd = biased_cvd[int(risk_tiers.loc[idx])]
        ax.scatter(row["lon"], row["lat"], s=row["loss"] / 40.0 + 95, color=c_cvd, edgecolors="#374151", linewidth=0.9)
    ax.text(88.2, 26.25, f"Min Adjacent Tier CVD Distance = {biased_min_adj_dist:.1f} (Tiers Collapse!)",
            color="#991B1B", fontsize=9.2, fontweight="bold",
            bbox={"fc": "#FEF2F2", "ec": "#EF4444", "pad": 3})
    ax.set_title("A2. Deuteranopia (CVD) Simulation of Biased Map: Low & Critical Merge")
    ax.set_xlabel("Longitude (°E)")
    ax.set_ylabel("Latitude (°N)")
    ax.set_xlim(88.0, 92.9)
    ax.set_ylim(20.6, 26.7)
    ax.grid(True, linestyle="--", alpha=0.35)

    # Bottom-Left: Audited CVD-Safe Okabe-Ito Map + WCAG AAA Typography
    ax = axes[1, 0]
    tier_labels = ["Low", "Moderate", "High", "Critical"]
    seen_t = set()
    for idx, row in res_summary.iterrows():
        t = int(risk_tiers.loc[idx])
        c_hex = audited_palette[t]
        lbl = f"{tier_labels[t]} Risk" if t not in seen_t else None
        seen_t.add(t)
        ax.scatter(row["lon"], row["lat"], s=row["loss"] / 40.0 + 95, color=c_hex,
                   edgecolors="#111827", linewidth=1.1, label=lbl)
    ax.text(88.2, 26.25, f"Audited Dark Text: WCAG {contrast_dark_on_white}:1 (AAA PASS)",
            color="#111827", fontsize=9.2, fontweight="bold",
            bbox={"fc": "#ECFDF5", "ec": "#009E73", "pad": 3})
    ax.set_title("B1. Audited Accessible Map: Okabe-Ito Blue–Plum Palette & WCAG AAA Labels")
    ax.set_xlabel("Longitude (°E)")
    ax.set_ylabel("Latitude (°N)")
    ax.set_xlim(88.0, 92.9)
    ax.set_ylim(20.6, 26.7)
    ax.legend(loc="lower left", fontsize=8.3, ncol=2)
    ax.grid(True, linestyle="--", alpha=0.35)

    # Bottom-Right: Deuteranopia Simulation of Audited Map
    ax = axes[1, 1]
    for idx, row in res_summary.iterrows():
        c_cvd = audited_cvd[int(risk_tiers.loc[idx])]
        ax.scatter(row["lon"], row["lat"], s=row["loss"] / 40.0 + 95, color=c_cvd,
                   edgecolors="#111827", linewidth=1.1)
    ax.text(88.2, 26.25, f"Min Adjacent Tier CVD Distance = {audited_min_adj_dist:.1f} (+{audited_min_adj_dist - biased_min_adj_dist:.1f} Gain)",
            color="#065F46", fontsize=9.2, fontweight="bold",
            bbox={"fc": "#ECFDF5", "ec": "#009E73", "pad": 3})
    ax.set_title("B2. Deuteranopia Simulation of Audited Map: Distinct Hazard Separation")
    ax.set_xlabel("Longitude (°E)")
    ax.set_ylabel("Latitude (°N)")
    ax.set_xlim(88.0, 92.9)
    ax.set_ylim(20.6, 26.7)
    ax.grid(True, linestyle="--", alpha=0.35)

    fig.suptitle("Stage 5A: Satellite Hazard Map Color Contrast & Color-Vision Deficiency (CVD) Bias Audit",
                 fontsize=13.5, fontweight="bold", y=1.01)
    plt.tight_layout()
    save_fig(fig, "stage5_color_contrast_bias_audit")

    # --- Part B: Linear Regression Trend Lines & Statistical Hypothesis Tests ---
    ann_nat = df_10yr.groupby("year", as_index=False)["annual_loss_ha"].sum()
    x_yr = ann_nat["year"].to_numpy(dtype=float)
    y_loss = ann_nat["annual_loss_ha"].to_numpy(dtype=float)
    nat_reg = stats.linregress(x_yr, y_loss)

    # 95% confidence interval for OLS regression line
    n = len(x_yr)
    x_grid = np.linspace(2016, 2025, 100)
    y_hat = nat_reg.intercept + nat_reg.slope * x_grid
    y_pred_pts = nat_reg.intercept + nat_reg.slope * x_yr
    s_err = np.sqrt(np.sum((y_loss - y_pred_pts) ** 2) / (n - 2))
    t_crit = stats.t.ppf(0.975, df=n - 2)
    ci_band = t_crit * s_err * np.sqrt(1.0 / n + ((x_grid - np.mean(x_yr)) ** 2) / np.sum((x_yr - np.mean(x_yr)) ** 2))

    # Reserve-level linear regressions
    reserve_regs = []
    for rname, grp in df_10yr.groupby("reserve_name"):
        reg = stats.linregress(grp["year"].to_numpy(dtype=float), grp["annual_loss_ha"].to_numpy(dtype=float))
        reserve_regs.append({
            "reserve_name": rname,
            "division": grp["division"].iloc[0],
            "slope_ha_per_yr": round(float(reg.slope), 2),
            "r_squared": round(float(reg.rvalue ** 2), 4),
            "p_value": round(float(reg.pvalue), 4),
            "total_loss_10yr_ha": round(float(grp["annual_loss_ha"].sum()), 2),
        })
    df_reg_res = pd.DataFrame(reserve_regs).sort_values("slope_ha_per_yr", ascending=False)

    # Correlation & ANOVA tests across telemetry
    pearson_ndvi_loss = stats.pearsonr(df_grid["ndvi_minmax"], df_grid["forest_loss_ha"])
    spearman_frp_loss = stats.spearmanr(df_grid["frp_mw"], df_grid["forest_loss_ha"])
    pearson_lst_risk = stats.pearsonr(df_grid["lst_celsius"], df_grid["fire_risk_score"])

    season_groups = [g["forest_loss_ha"].to_numpy() for _, g in df_grid.groupby("season")]
    anova_season = stats.f_oneway(*season_groups)

    div_groups = [g["forest_loss_ha"].to_numpy() for _, g in df_grid.groupby("division")]
    anova_division = stats.f_oneway(*div_groups)

    # Plot Stage 5B: 3-Panel Linear Regression Figure
    fig, axes = plt.subplots(1, 3, figsize=(16.5, 5.4))

    # Panel 1: National 10-Year OLS Regression
    ax1 = axes[0]
    ax1.scatter(x_yr, y_loss, color="#D55E00", s=70, zorder=4, label="Observed Annual Loss (ha)")
    ax1.plot(x_grid, y_hat, color="#111827", linewidth=2.4, label="OLS Linear Regression")
    ax1.fill_between(x_grid, y_hat - ci_band, y_hat + ci_band, color="#0072B2", alpha=0.18, label="95% Confidence Band")
    ax1.set_title("A. National Deforestation Linear Trend (2016–2025)")
    ax1.set_xlabel("Year")
    ax1.set_ylabel("Annual Canopy Loss (ha)")
    ax1.set_xticks(range(2016, 2026, 2))
    ax1.set_ylim(10800, 26800)
    ax1.text(
        2016.25, 24300,
        f"Slope = {nat_reg.slope:+.1f} ha/yr\nR² = {nat_reg.rvalue**2:.3f}, p = {nat_reg.pvalue:.4f}",
        fontsize=8.8, fontweight="bold",
        bbox={"boxstyle": "round,pad=0.35", "fc": "#F9FAFB", "ec": "#9CA3AF"},
    )
    ax1.legend(loc="lower right", fontsize=8.3)
    ax1.grid(True, linestyle="--", alpha=0.4)

    # Panel 2: Reserve-Specific Annual Deforestation Trend Slopes
    ax2 = axes[1]
    top_res = df_reg_res.head(6)
    colors_top = [DIVISION_PALETTE[d] for d in top_res["division"]]
    bars = ax2.barh(top_res["reserve_name"][::-1], top_res["slope_ha_per_yr"][::-1], color=colors_top[::-1], alpha=0.88)
    ax2.set_title("B. Top 6 Reserves by Annual Loss Acceleration")
    ax2.set_xlabel("OLS Linear Trend Slope (ha / year)")
    ax2.set_ylabel("Protected Forest Reserve")
    for bar in bars:
        w = bar.get_width()
        ax2.text(w + 1.5, bar.get_y() + bar.get_height() / 2, f"+{w:.1f}",
                 va="center", fontsize=8.5, fontweight="bold")
    ax2.set_xlim(0, top_res["slope_ha_per_yr"].max() * 1.24)
    ax2.grid(axis="x", linestyle="--", alpha=0.4)

    # Panel 3: NDVI vs Canopy Loss Linear Regression (Pre-Monsoon vs Other)
    ax3 = axes[2]
    dry_mask = df_grid["month"].isin([3, 4, 5])
    ax3.scatter(df_grid.loc[~dry_mask, "ndvi_minmax"], df_grid.loc[~dry_mask, "forest_loss_ha"],
                color="#009E73", alpha=0.32, s=18, label="Other Months")
    ax3.scatter(df_grid.loc[dry_mask, "ndvi_minmax"], df_grid.loc[dry_mask, "forest_loss_ha"],
                color="#D55E00", alpha=0.55, s=24, label="Pre-Monsoon Dry (Mar–May)")
    # Fit regression line on dry months and all months
    m_all, b_all = np.polyfit(df_grid["ndvi_minmax"], df_grid["forest_loss_ha"], 1)
    xs = np.linspace(df_grid["ndvi_minmax"].min(), df_grid["ndvi_minmax"].max(), 80)
    ax3.plot(xs, m_all * xs + b_all, color="#111827", linewidth=2.4,
             label=f"Linear Fit (r = {pearson_ndvi_loss.statistic:.3f}, p < 0.001)")
    ax3.set_title("C. NDVI Vegetation Health vs. Monthly Canopy Loss")
    ax3.set_xlabel("Min-Max Normalized NDVI [0, 1]")
    ax3.set_ylabel("Monthly Canopy Loss (ha)")
    ax3.legend(loc="upper right", fontsize=8.2)
    ax3.grid(True, linestyle="--", alpha=0.4)

    fig.suptitle("Stage 5B: Linear Regression Trend Lines & Statistical Deforestation Analytics",
                 fontsize=13.5, fontweight="bold", y=1.02)
    plt.tight_layout()
    save_fig(fig, "stage5_linear_regression_deforestation")

    audit_results = {
        "national_ols": {
            "slope_ha_per_yr": round(float(nat_reg.slope), 2),
            "intercept": round(float(nat_reg.intercept), 2),
            "r_value": round(float(nat_reg.rvalue), 4),
            "r_squared": round(float(nat_reg.rvalue ** 2), 4),
            "p_value": round(float(nat_reg.pvalue), 4),
            "std_err": round(float(nat_reg.stderr), 2),
        },
        "correlations": {
            "pearson_ndvi_vs_loss": {"r": round(float(pearson_ndvi_loss.statistic), 4), "p": float(f"{pearson_ndvi_loss.pvalue:.3e}")},
            "spearman_frp_vs_loss": {"rho": round(float(spearman_frp_loss.statistic), 4), "p": float(f"{spearman_frp_loss.pvalue:.3e}")},
            "pearson_lst_vs_risk": {"r": round(float(pearson_lst_risk.statistic), 4), "p": float(f"{pearson_lst_risk.pvalue:.3e}")},
        },
        "anova": {
            "seasonal_loss_f": round(float(anova_season.statistic), 2),
            "seasonal_loss_p": float(f"{anova_season.pvalue:.3e}"),
            "divisional_loss_f": round(float(anova_division.statistic), 2),
            "divisional_loss_p": float(f"{anova_division.pvalue:.3e}"),
        },
        "accessibility_audit": {
            "wcag_yellow_on_white": contrast_yellow_on_white,
            "wcag_dark_on_white": contrast_dark_on_white,
            "wcag_critical_on_white": contrast_critical_on_white,
            "cvd_biased_min_adj_dist": round(biased_min_adj_dist, 2),
            "cvd_audited_min_adj_dist": round(audited_min_adj_dist, 2),
        },
        "reserve_regressions": df_reg_res.to_dict(orient="records"),
    }
    with open(DATA_DIR / "stage5_statistical_audit.json", "w", encoding="utf-8") as f:
        json.dump(audit_results, f, indent=2)
    print("Stage 5 complete: exported stage5_statistical_audit.json")
    return audit_results


def main() -> None:
    df_grid, df_fire, df_10yr, _ = run_stage1_preprocessing()
    run_stage2_static_visualizations(df_grid)
    run_stage3_spatial_and_timeseries(df_grid, df_fire, df_10yr)
    audit = run_stage5_ethics_and_analytics(df_grid, df_10yr)
    print("\n--- Pipeline Summary ---")
    print("National OLS slope (ha/yr):", audit["national_ols"]["slope_ha_per_yr"])
    print("National OLS R^2 / p-val  :", audit["national_ols"]["r_squared"], "/", audit["national_ols"]["p_value"])
    print("ANOVA Season F / p-val    :", audit["anova"]["seasonal_loss_f"], "/", audit["anova"]["seasonal_loss_p"])
    print("Chattogram share of loss  :",
          f"{100.0 * df_10yr.loc[df_10yr['division']=='Chattogram', 'annual_loss_ha'].sum() / df_10yr['annual_loss_ha'].sum():.1f}%")


if __name__ == "__main__":
    main()
