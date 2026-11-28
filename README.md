# ADS 0613-216: Data Visualization Lab — Project 10

**Title:** Deforestation & Forest Fire Spatial Monitor (Bangladesh)  
**Student Name:** Sourav Roy  
**Student ID:** `251035025`  
**Section:** `251 D1`  
**Course:** ADS 0613-216 Data Visualization Lab (Fall 2026)  
**University:** Green University of Bangladesh (Dept. of Artificial Intelligence and Data Science)  
**Instructor:** Md. Maruful Islam Maruf  

---

## Project Structure

- `generate_dataset.py` — Generates deterministic (`seed=251035025`) Bangladesh forestry satellite telemetry (`data/bangladesh_satellite_grid_raw.csv`, 1,228 rows) and active fire hotspot records (`data/bangladesh_fire_hotspots_raw.csv`, 2,300 rows) across 10 major Bangladesh protected forest reserves (2016–2025).
- `pipeline_stages_1_to_5.py` — Complete, documented Python pipeline implementing:
  - **Stage 1:** Deduplication, string canonicalization, outlier masking, chronological linear interpolation for 193 cloud-covered monsoon grid cells, Min-Max `[0, 1]` & Z-score NDVI normalization, and composite Fire Risk Score calculation.
  - **Stage 2:** Monthly forest loss heatmap, Land Surface Temperature (LST) reserve box plots, multi-spectral scatter analysis (Red B4, NIR B8, SWIR B11), correlation heatmap, and parallel coordinates.
  - **Stage 3:** Plotly interactive map (`px.scatter_map` / `go.Scattermap`) of 2,268 cleaned fire hotspots and 10-year canopy loss time-series trends.
  - **Stage 5:** WCAG 2.1 contrast & Deuteranopia CVD bias audit + OLS linear regression trend lines, Pearson/Spearman correlations, and seasonal/divisional ANOVA.
- `Bangladesh_Forest_Visual_Analytics_Pipeline.ipynb` — Jupyter Notebook companion mirroring Stages 1, 2, 3, and 5.
- `app.py` — **Stage 4** interactive Streamlit Conservation Monitoring Dashboard with Year-Range Sliders, Ecological Division & Forest Reserve selectors, Season filters, Fire Risk Alert Threshold slider, live Fire Risk Alert Cards, and CVD-Safe Palette toggle.
- `data/` — Raw and cleaned CSV deliverables (`bangladesh_forest_reserves_cleaned.csv`, `bangladesh_fire_hotspots_cleaned.csv`, `bangladesh_canopy_loss_10yr.csv`, `data_cleaning_summary.csv`, `stage5_statistical_audit.json`).
- `figures/` — High-resolution (300 DPI PNG + vector PDF + interactive HTML map) outputs for all stages.
- `screenshots/` — Saved live Streamlit dashboard state PNG screenshots.
- `report/` — GUB-formatted LaTeX report (`main.tex`) and compiled PDF (`ADS_0613_216_Project10_Report_251035025.pdf`).
- `presentation/` — 8-slide PowerPoint deck (`ADS_0613_216_Project10_Presentation_251035025.pptx`) + generator script (`build_presentation.py`).

---

## Quick Run Instructions

1. **Activate virtual environment & run Stage 1–3 & 5 pipeline:**
   ```bash
   .venv/bin/python pipeline_stages_1_to_5.py
   ```
2. **Launch Stage 4 Interactive Streamlit Dashboard (for Live Viva):**
   ```bash
   .venv/bin/streamlit run app.py
   ```
3. **Compile LaTeX Report (optional re-build):**
   ```bash
   tectonic report/main.tex --outdir report
   ```
4. **Rebuild 8-Slide Presentation (optional):**
   ```bash
   .venv/bin/python presentation/build_presentation.py
   ```
