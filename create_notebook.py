"""
Builds `Bangladesh_Forest_Visual_Analytics_Pipeline.ipynb` from modular stages
so both `.py` and `.ipynb` formats are available for submission & live viva defense.
"""

from pathlib import Path
import nbformat as nbf

ROOT = Path(__file__).resolve().parent
nb = nbf.v4.new_notebook()

cells = [
    nbf.v4.new_markdown_cell(
        "# ADS 0613-216: Data Visualization Lab — Project 10\n"
        "## Deforestation & Forest Fire Spatial Monitor (Bangladesh)\n\n"
        "- **Student Name:** Sourav Roy\n"
        "- **Student ID (Roll):** `251035025`\n"
        "- **Section:** `251 D1`\n"
        "- **Course:** ADS 0613-216 (Fall 2026) — Green University of Bangladesh\n"
        "- **Instructor:** Md. Maruful Islam Maruf\n\n"
        "This notebook implements Stages 1, 2, 3, and 5 of the mandatory 5-stage visual analytics pipeline "
        "(Stage 4 is served via the interactive Streamlit dashboard in `app.py`)."
    ),
    nbf.v4.new_code_cell(
        "from pathlib import Path\n"
        "import json\n"
        "import pandas as pd\n"
        "from IPython.display import Image, display\n\n"
        "import generate_dataset\n"
        "import pipeline_stages_1_to_5 as pipe\n\n"
        "print('Loaded Bangladesh Forest Analytics Pipeline modules successfully.')"
    ),
    nbf.v4.new_markdown_cell(
        "## Stage 1: Data Preparation, Cloud-Covered Grid Imputation & NDVI Normalization\n"
        "- Loads raw MODIS/VIIRS thermal anomaly and Sentinel multi-spectral grid records.\n"
        "- Standardizes reserve strings and removes duplicate satellite swath passes.\n"
        "- Masks raw sensor glitches (`ndvi_raw_scaled < 0` or `> 10000`, `lst_celsius < 5` or `> 60`) "
        "and imputes cloud-covered monsoon grid cells via reserve-level chronological linear interpolation.\n"
        "- Normalizes NDVI to `[0, 1]` Min-Max (`ndvi_minmax`) and Z-score (`ndvi_zscore`)."
    ),
    nbf.v4.new_code_cell(
        "df_grid, df_fire, df_10yr, cleaning_summary = pipe.run_stage1_preprocessing()\n"
        "display(cleaning_summary)\n"
        "display(Image(filename='figures/stage1_cloud_imputation_ndvi.png'))"
    ),
    nbf.v4.new_markdown_cell(
        "## Stage 2: Advanced Static & Multi-Dimensional Visualizations\n"
        "- **Monthly Forest Loss Heatmap:** 10 Bangladesh forest reserves x 12 months highlighting March–April dry peak.\n"
        "- **Temperature Distribution Box Plots:** Land Surface Temperature (LST °C) across reserves.\n"
        "- **Multi-Spectral Band Scatter Plots:** Red (B4) vs. NIR (B8) and SWIR (B11) vs. NIR (B8) with FRP & NDVI coloring.\n"
        "- **Correlation Matrix & Parallel Coordinates:** Multi-dimensional ecological profile across divisions."
    ),
    nbf.v4.new_code_cell(
        "pipe.run_stage2_static_visualizations(df_grid)\n"
        "for fname in [\n"
        "    'figures/stage2_monthly_forest_loss_heatmap.png',\n"
        "    'figures/stage2_temperature_boxplot_reserves.png',\n"
        "    'figures/stage2_multispectral_scatter.png',\n"
        "    'figures/stage2_correlation_parallel_coords.png',\n"
        "]:\n"
        "    display(Image(filename=fname))"
    ),
    nbf.v4.new_markdown_cell(
        "## Stage 3: Geospatial Plotly Map & 10-Year Canopy Loss Time-Series\n"
        "- Maps active MODIS/VIIRS fire hotspot coordinates across Bangladesh using Plotly (`px.scatter_map` / `go.Scattermap`).\n"
        "- Plots 10-year (2016–2025) annual division trajectories and 120-month seasonal canopy loss rolling trends."
    ),
    nbf.v4.new_code_cell(
        "pipe.run_stage3_spatial_and_timeseries(df_grid, df_fire, df_10yr)\n"
        "display(Image(filename='figures/stage3_mapbox_fire_hotspots.png'))\n"
        "display(Image(filename='figures/stage3_canopy_loss_10yr_timeseries.png'))"
    ),
    nbf.v4.new_markdown_cell(
        "## Stage 4: Interactive Conservation Monitoring Dashboard (Streamlit)\n"
        "Run in terminal to launch the live interactive dashboard:\n"
        "```bash\n"
        "streamlit run app.py\n"
        "```"
    ),
    nbf.v4.new_markdown_cell(
        "## Stage 5: Data Ethics, Color Accessibility Audit & Statistical Regression Analytics\n"
        "- Audits satellite hazard maps for WCAG 2.1 contrast ratio compliance and Deuteranopia (CVD) separability.\n"
        "- Fits OLS linear regression trend lines for national and reserve-level deforestation rates, plus ANOVA and correlation tests."
    ),
    nbf.v4.new_code_cell(
        "audit = pipe.run_stage5_ethics_and_analytics(df_grid, df_10yr)\n"
        "print(json.dumps(audit['national_ols'], indent=2))\n"
        "print(json.dumps(audit['anova'], indent=2))\n"
        "display(Image(filename='figures/stage5_color_contrast_bias_audit.png'))\n"
        "display(Image(filename='figures/stage5_linear_regression_deforestation.png'))"
    ),
]

nb["cells"] = cells
out_path = ROOT / "Bangladesh_Forest_Visual_Analytics_Pipeline.ipynb"
with open(out_path, "w", encoding="utf-8") as f:
    nbf.write(nb, f)
print(f"Created notebook: {out_path}")
