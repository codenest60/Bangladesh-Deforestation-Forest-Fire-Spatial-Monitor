# Viva & Code Dissection Preparation Guide — Project 10 (Roll: 251035025)

Use this checklist to ace the **10-mark In-Person Dashboard Viva Defense** (Course Manual Section 2 & 5.1).

---

## 1. Live Dashboard Demo Flow (`streamlit run app.py`)
1. **Start on National Overview (2016–2025, All 10 Reserves):**
   - Point out KPI metrics: **180,359 ha** total canopy loss, **2,268** cleaned hotspots, **0.625** mean normalized NDVI, **185.0 MW** peak FRP, and **29.1 °C** mean LST.
   - Show the **Live Fire Risk Alert Panel** flagging critical reserves (Teknaf, Kaptai, Kassalong, Madhupur, Chunati, Pablakhali).
2. **Real-Time Filter Demo 1 (Year-Range Slider):**
   - Slide years to **2020–2025** -> explain how the KPI cards and OLS dashed regression line on the right time-series recompute instantaneously.
3. **Real-Time Filter Demo 2 (Division & Season Filters):**
   - Filter **Ecological Division = Chattogram** and **Season = Pre-Monsoon Dry (Mar-May)** -> show mean NDVI dropping from **0.625 to 0.391**, mean LST jumping to **35.3 °C**, and the map zooming automatically into the CHT / Cox's Bazar corridor.
4. **Real-Time Filter Demo 3 (Alert Threshold & Accessibility Toggle):**
   - Adjust **Fire Risk Alert Threshold** slider (e.g., 52 -> 75) to filter Critical-only alerts.
   - Toggle **CVD-Safe Okabe-Ito / Cividis Palette** and navigate to the **Stage 5** tab to explain the WCAG contrast & Deuteranopia audit.

---

## 2. Likely Code Dissection Questions & Exact Answers

### Q1: How did you handle missing cloud-covered grid cells in Stage 1?
- **File & Function:** `pipeline_stages_1_to_5.py` -> `run_stage1_preprocessing()`
- **Method:** In Bangladesh's Monsoon (June–September), cloud cover averages **82.6%**, obscuring optical bands (`ndvi_raw_scaled`, `band_b4_red`, `band_b8_nir`, `band_b11_swir`) and some LST retrievals (`193` cloud-masked cells, `934` missing values total). After sorting chronologically by `["reserve_id", "year", "month"]`, we applied `groupby("reserve_id")[col].transform(lambda s: s.interpolate(method="linear", limit_direction="both"))` with a reserve-month climatology median fallback.
- **Why not global mean imputation?** Global mean would smear dry-season values across monsoon months and mix Chattogram hill NDVI with Sundarbans mangrove NDVI. Reserve-level chronological linear interpolation preserves seasonal phenology.

### Q2: How was NDVI normalized and why?
- Raw satellite NDVI arrives in scaled integer units (`0–10000`, with sensor glitches like `-9999` or `14200`).
- We masked out-of-range readings (`<0` or `>10000`), converted to reflectance (`ndvi_raw_scaled / 10000.0`), and computed both **Min-Max Normalization** (`ndvi_minmax` in `[0, 1]`) for visual comparison and fire-risk scoring, and **Z-Score Standardization** (`ndvi_zscore`) for statistical deviation tracking.

### Q3: How does the Fire Risk Score work in `app.py` / Stage 1?
- Composite score (`0–100`):  
  `0.35 * norm(log1p(thermal_anomaly_count)) + 0.25 * norm(log1p(frp_mw)) + 0.20 * norm(lst_celsius) + 0.20 * (1 - ndvi_minmax)`
- `log1p()` prevents extreme single-month FRP or hotspot spikes from compressing all normal readings near zero.
- Categories: Low (`<=30`), Moderate (`30–52`), High (`52–72`), Critical (`>72`).

### Q4: Which reserves and seasons drive Bangladesh's deforestation, and how did you verify statistically?
- **Chattogram Division** (Kassalong, Pablakhali, Sangu, Teknaf, Kaptai, Chunati) accounts for **92.0%** (`165,901.7 ha`) of total monitored canopy loss (`180,358.9 ha`).
- **One-way ANOVA across seasons:** `F = 125.31, p = 1.406e-70` (March–April pre-monsoon dry season averages **337.2 ha/reserve-month** vs. **49.8 ha** in Monsoon).
- **National OLS Linear Regression (2016–2025):** Slope = **+553.88 ha/year** (`R^2 = 0.2862, p = 0.111`), with Kassalong accelerating fastest at **+190.20 ha/year**.
- **NDVI vs. Canopy Loss Pearson correlation:** `r = -0.4278` (`p = 1.42e-54`).

### Q5: What did your Stage 5 Color Contrast & Bias Audit uncover?
- Programmatic **WCAG 2.1 relative luminance** checks showed bright yellow labels (`#FACC15`) on white achieve only **1.53:1** (FAILS 4.5:1 AA), whereas dark slate (`#111827`) achieves **17.74:1** (AAA PASS).
- Under **Vienot Deuteranopia simulation**, a traditional Red–Yellow–Orange–Red hazard scale collapses to a minimum adjacent-tier color distance of **12.0** (Moderate and High tiers look nearly identical). Switching to the **Okabe-Ito Blue–Amber–Plum** palette increases minimum adjacent-tier separation to **126.3** (**+114.3 gain**).
