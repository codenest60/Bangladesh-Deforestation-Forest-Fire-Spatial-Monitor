"""
Builds the 8-Slide Viva Presentation (.pptx) for ADS 0613-216 Project 10
Student: Sourav Roy (Roll: 251035025, Section: 251 D1)
"""

from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

ROOT = Path(__file__).resolve().parent.parent
FIG_DIR = ROOT / "figures"
SHOT_DIR = ROOT / "screenshots"
OUT_DIR = Path(__file__).resolve().parent
OUT_DIR.mkdir(parents=True, exist_ok=True)

GUB_DARK = RGBColor(6, 78, 59)       # #064E3B
GUB_MID = RGBColor(6, 95, 70)        # #065F46
GUB_GREEN = RGBColor(21, 128, 61)    # #15803D
GUB_TINT = RGBColor(232, 245, 233)   # #E8F5E9
GOLD = RGBColor(217, 119, 6)         # #D97706
INK = RGBColor(15, 23, 42)           # #0F172A
MUTED = RGBColor(71, 85, 105)        # #475569
WHITE = RGBColor(255, 255, 255)
CANVAS_BG = RGBColor(244, 247, 245)  # #F4F7F5
CARD_BORDER = RGBColor(226, 232, 240)


def set_canvas_bg(slide) -> None:
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = CANVAS_BG
    bg.line.fill.background()


def add_header(slide, title_text: str, subtitle_text: str, slide_num: int) -> None:
    set_canvas_bg(slide)

    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.02))
    bar.fill.solid()
    bar.fill.fore_color.rgb = GUB_DARK
    bar.line.fill.background()

    accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(1.02), Inches(13.333), Inches(0.055))
    accent.fill.solid()
    accent.fill.fore_color.rgb = GOLD
    accent.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.13), Inches(11.3), Inches(0.8))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.size = Pt(21)
    p.font.bold = True
    p.font.color.rgb = WHITE

    p2 = tf.add_paragraph()
    p2.text = subtitle_text
    p2.font.size = Pt(11.5)
    p2.font.color.rgb = RGBColor(209, 250, 229)

    pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(11.85), Inches(0.32), Inches(0.95), Inches(0.36))
    pill.fill.solid()
    pill.fill.fore_color.rgb = RGBColor(4, 120, 87)
    pill.line.color.rgb = RGBColor(167, 243, 208)
    ptf = pill.text_frame
    pp = ptf.paragraphs[0]
    pp.alignment = PP_ALIGN.CENTER
    pp.text = f"{slide_num} / 8"
    pp.font.size = Pt(10.5)
    pp.font.bold = True
    pp.font.color.rgb = WHITE

    foot = slide.shapes.add_textbox(Inches(0.55), Inches(7.15), Inches(12.2), Inches(0.28))
    fp = foot.text_frame.paragraphs[0]
    fp.text = "Green University of Bangladesh  |  ADS 0613-216 Data Visualization Lab  |  Project 10 — Sourav Roy (251035025)"
    fp.font.size = Pt(9.5)
    fp.font.color.rgb = MUTED


def add_card_frame(slide, left, top, width, height, title: str | None = None, fill=WHITE, border=CARD_BORDER):
    rect = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    rect.fill.solid()
    rect.fill.fore_color.rgb = fill
    rect.line.color.rgb = border
    if title:
        tb = slide.shapes.add_textbox(left + Inches(0.16), top + Inches(0.08), width - Inches(0.3), Inches(0.3))
        p = tb.text_frame.paragraphs[0]
        p.text = title
        p.font.size = Pt(11.5)
        p.font.bold = True
        p.font.color.rgb = GUB_MID
    return rect


def add_bullets(slide, left, top, width, height, items, font_size=13, box_bg=WHITE, header=None):
    add_card_frame(slide, left, top, width, height, title=header, fill=box_bg)
    top_offset = Inches(0.36) if header else Inches(0.12)
    tb = slide.shapes.add_textbox(left + Inches(0.16), top + top_offset, width - Inches(0.32), height - top_offset - Inches(0.1))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, (bold_prefix, rest) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(6.5)
        r1 = p.add_run()
        r1.text = "• " + bold_prefix + " "
        r1.font.bold = True
        r1.font.size = Pt(font_size)
        r1.font.color.rgb = GUB_DARK
        r2 = p.add_run()
        r2.text = rest
        r2.font.size = Pt(font_size)
        r2.font.color.rgb = INK


def add_kpi_box(slide, left, top, width, height, value_str, label_str, accent_rgb):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    card.fill.solid()
    card.fill.fore_color.rgb = WHITE
    card.line.color.rgb = CARD_BORDER

    stripe = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left + Inches(0.08), top + Inches(0.06), width - Inches(0.16), Inches(0.06))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = accent_rgb
    stripe.line.fill.background()

    tb = slide.shapes.add_textbox(left + Inches(0.1), top + Inches(0.18), width - Inches(0.2), height - Inches(0.22))
    tf = tb.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    p1.text = value_str
    p1.font.size = Pt(23)
    p1.font.bold = True
    p1.font.color.rgb = INK
    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    p2.text = label_str
    p2.font.size = Pt(10.5)
    p2.font.color.rgb = MUTED


def build_deck() -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # ------------------------------------------------------------------
    # SLIDE 1: TITLE SLIDE
    # ------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    set_canvas_bg(s1)

    top_band = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(2.15))
    top_band.fill.solid()
    top_band.fill.fore_color.rgb = GUB_DARK
    top_band.line.fill.background()

    gold_line = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(2.15), Inches(13.333), Inches(0.08))
    gold_line.fill.solid()
    gold_line.fill.fore_color.rgb = GOLD
    gold_line.line.fill.background()

    logo_path = ROOT / "report/assets/gub_ads_logo_0.jpeg"
    if logo_path.exists():
        s1.shapes.add_picture(str(logo_path), Inches(0.65), Inches(0.28), height=Inches(1.58))

    tb1 = s1.shapes.add_textbox(Inches(2.48), Inches(0.45), Inches(10.2), Inches(1.4))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    p = tf1.paragraphs[0]
    p.text = "Green University of Bangladesh"
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p2 = tf1.add_paragraph()
    p2.text = "Department of Artificial Intelligence and Data Science (ADS)  |  ADS 0613-216 Data Visualization Lab"
    p2.font.size = Pt(13.5)
    p2.font.color.rgb = RGBColor(209, 250, 229)

    add_card_frame(s1, Inches(0.75), Inches(2.58), Inches(11.83), Inches(2.45), fill=GUB_TINT, border=GUB_GREEN)
    tb_t = s1.shapes.add_textbox(Inches(1.05), Inches(2.85), Inches(11.2), Inches(2.0))
    tf_t = tb_t.text_frame
    tf_t.word_wrap = True
    pt0 = tf_t.paragraphs[0]
    pt0.alignment = PP_ALIGN.CENTER
    pt0.text = "PROJECT 10  •  COMPREHENSIVE 5-STAGE VISUAL ANALYTICS PIPELINE"
    pt0.font.size = Pt(12.5)
    pt0.font.bold = True
    pt0.font.color.rgb = GUB_GREEN
    pt1 = tf_t.add_paragraph()
    pt1.alignment = PP_ALIGN.CENTER
    pt1.space_before = Pt(8)
    pt1.text = "Deforestation & Forest Fire Spatial Monitor (Bangladesh)"
    pt1.font.size = Pt(30)
    pt1.font.bold = True
    pt1.font.color.rgb = INK
    pt2 = tf_t.add_paragraph()
    pt2.alignment = PP_ALIGN.CENTER
    pt2.space_before = Pt(8)
    pt2.text = "10 Protected Forest Reserves (2016–2025) • Satellite Thermal Anomalies, Cloud Imputation, Plotly Maps & Streamlit UI"
    pt2.font.size = Pt(14)
    pt2.font.color.rgb = MUTED

    add_card_frame(s1, Inches(1.8), Inches(5.32), Inches(9.73), Inches(1.45), fill=WHITE, border=CARD_BORDER)
    meta = s1.shapes.add_textbox(Inches(2.0), Inches(5.52), Inches(9.33), Inches(1.1))
    tfm = meta.text_frame
    pm = tfm.paragraphs[0]
    pm.alignment = PP_ALIGN.CENTER
    pm.text = "Submitted By: Sourav Roy   |   Student ID: 251035025   |   Section: 251 D1"
    pm.font.size = Pt(16)
    pm.font.bold = True
    pm.font.color.rgb = GUB_DARK
    pm2 = tfm.add_paragraph()
    pm2.alignment = PP_ALIGN.CENTER
    pm2.space_before = Pt(8)
    pm2.text = "Course Instructor: Md. Maruful Islam Maruf   |   Fall 2026   |   November 28, 2026"
    pm2.font.size = Pt(13.5)
    pm2.font.color.rgb = MUTED

    # ------------------------------------------------------------------
    # SLIDE 2: DOMAIN PROBLEM & BANGLADESH FOREST RESERVES
    # ------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    add_header(s2, "1. Bangladesh Forestry Domain Context & Monitoring Scope",
               "Why spatial & seasonal monitoring is critical across Bangladesh's 10 major forest reserves", 2)

    add_kpi_box(s2, Inches(0.55), Inches(1.26), Inches(2.9), Inches(1.12), "180,359 ha", "Monitored Canopy Loss (2016–2025)", RGBColor(213, 94, 0))
    add_kpi_box(s2, Inches(3.65), Inches(1.26), Inches(2.9), Inches(1.12), "92.0%", "Loss Concentrated in Chattogram Div.", RGBColor(220, 38, 38))
    add_kpi_box(s2, Inches(6.75), Inches(1.26), Inches(2.9), Inches(1.12), "2,268", "Cleaned Active MODIS/VIIRS Hotspots", RGBColor(0, 114, 178))
    add_kpi_box(s2, Inches(9.85), Inches(1.26), Inches(2.9), Inches(1.12), "10 Reserves", "CHT, Cox's Bazar, Sundarbans, Sylhet, Sal", GUB_GREEN)

    add_bullets(s2, Inches(0.55), Inches(2.58), Inches(6.05), Inches(4.35), [
        ("Chattogram Hill Tracts Pressure:", "Kassalong (60,400 ha), Pablakhali (35,152 ha), Sangu, Teknaf, Kaptai & Chunati drive 92.0% of total canopy loss due to jhum cultivation & encroachment."),
        ("Pre-Monsoon Dry Fire Window:", "March–April brings >35°C surface temperatures and desiccated litter—triggering intense thermal anomalies even in Sundarbans East (Chandpai)."),
        ("Monsoon Cloud Barrier:", "June–September averages 82.6% cloud cover, masking passive optical NDVI sensors and requiring systematic imputation."),
        ("5-Stage Pipeline Architecture:", "Data Prep -> Static Multi-Dim Vis -> Spatial Map & Time-Series -> Streamlit Dashboard -> Ethics & Regression."),
    ], font_size=13, box_bg=WHITE, header="Key Ecological Drivers & Pipeline Overview")

    add_bullets(s2, Inches(6.8), Inches(2.58), Inches(5.98), Inches(4.35), [
        ("Hill Evergreen (CHT):", "Kassalong RF (23.15°N, 92.30°E), Pablakhali WS (23.20°N, 92.28°E), Sangu WS (21.69°N, 92.17°E)."),
        ("Semi-Evergreen & Coastal:", "Kaptai NP, Chunati WS, Teknaf WS (Cox's Bazar — highest peak fire risk 89.7/100)."),
        ("Tidal Mangrove:", "Sundarbans East / Chandpai (22.22°N, 89.66°E) — low overall loss (3.0%) but vulnerable to dry-season litter fires."),
        ("Sylhet & Deciduous Sal:", "Lawachara NP, Rema-Kalenga WS, and Madhupur NP (highest median LST 31.3°C)."),
    ], font_size=13, box_bg=GUB_TINT, header="Monitored Protected Reserve Network (Bangladesh)")

    # ------------------------------------------------------------------
    # SLIDE 3: STAGE 1 DATA PREP & CLOUD IMPUTATION
    # ------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    add_header(s3, "2. Stage 1: Satellite Data Preparation, Cloud Imputation & NDVI Scaling",
               "Restoring 100% spatio-temporal completeness across 1,200 reserve-month grid cells & 2,268 hotspots", 3)

    add_bullets(s3, Inches(0.55), Inches(1.25), Inches(4.35), Inches(5.65), [
        ("Deduplication & Strings:", "Removed 28 duplicate swath passes + 20 hotspot duplicates; canonicalized 36 irregular reserve strings."),
        ("Cloud-Covered Imputation:", "193 monsoon cloud-masked cells (934 missing optical/LST entries) imputed via chronological reserve-level linear interpolation."),
        ("Outlier & GPS Filtering:", "Masked 18 NDVI glitches (<0 or >10,000) & 14 LST spikes (<5°C or >60°C); dropped 12 off-Bangladesh GPS errors."),
        ("NDVI Normalization:", "Scaled raw MODIS units to [0, 1] reflectance, Min-Max [0, 1] (mean 0.625, median 0.643), and Z-score."),
        ("Derived Indices:", "NBR proxy (B8-B11)/(B8+B11) and composite Fire Risk Score (0–100)."),
    ], font_size=12.2, box_bg=WHITE, header="Stage 1 Cleaning & Feature Steps")

    add_card_frame(s3, Inches(5.08), Inches(1.25), Inches(7.72), Inches(5.65), title="Cloud Cover Imputation Profile & Normalized NDVI Density")
    s3.shapes.add_picture(str(FIG_DIR / "stage1_cloud_imputation_ndvi.png"), Inches(5.22), Inches(1.75), width=Inches(7.44))

    # ------------------------------------------------------------------
    # SLIDE 4: STAGE 2 STATIC & MULTI-DIMENSIONAL VIS
    # ------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    add_header(s4, "3. Stage 2: Heatmaps, Temperature Box Plots & Multi-Spectral Bands",
               "Uncovering March–April seasonal surges, reserve thermal distributions, and NIR–SWIR burn separation", 4)

    add_card_frame(s4, Inches(0.5), Inches(1.22), Inches(6.18), Inches(3.85), title="Monthly Forest Loss Heatmap (10 Reserves × 12 Months)")
    s4.shapes.add_picture(str(FIG_DIR / "stage2_monthly_forest_loss_heatmap.png"), Inches(0.62), Inches(1.60), width=Inches(5.94))

    add_card_frame(s4, Inches(6.8), Inches(1.22), Inches(6.02), Inches(3.85), title="Multi-Spectral Band Scatter Space (B4, B8, B11)")
    s4.shapes.add_picture(str(FIG_DIR / "stage2_multispectral_scatter.png"), Inches(6.92), Inches(1.72), width=Inches(5.78))

    add_bullets(s4, Inches(0.5), Inches(5.2), Inches(12.32), Inches(1.78), [
        ("Monthly Heatmap Finding:", "Kassalong peaks at 1,461.9 ha/mo in April (1,209.3 in March) — over 10x its July monsoon level (136.8 ha/mo)."),
        ("Temperature Box Plots & Multi-Spectral:", "Pre-Monsoon Dry temperatures exceed 35°C across all ecological zones (up to 41.8°C in Kaptai). Healthy dense canopy (high B8 NIR, low B4 Red) cleanly separates from fire-stressed cells (elevated B11 SWIR & high FRP, r_NDVI,B11 = -0.83)."),
    ], font_size=12, box_bg=GUB_TINT)

    # ------------------------------------------------------------------
    # SLIDE 5: STAGE 3 GEOSPATIAL & 10-YEAR TIME-SERIES
    # ------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    add_header(s5, "4. Stage 3: Geospatial Fire Hotspot Mapping & 10-Year Time-Series",
               "Plotly interactive coordinate mapping paired with 2016–2025 canopy loss decomposition", 5)

    add_card_frame(s5, Inches(0.5), Inches(1.22), Inches(6.12), Inches(4.5), title="Plotly Spatial Fire Hotspot Map (2,268 Active Points)")
    s5.shapes.add_picture(str(FIG_DIR / "stage3_mapbox_fire_hotspots.png"), Inches(0.64), Inches(1.62), width=Inches(5.84))

    add_card_frame(s5, Inches(6.75), Inches(1.22), Inches(6.08), Inches(4.5), title="10-Year Canopy Loss Trajectories & Monthly Pulse")
    s5.shapes.add_picture(str(FIG_DIR / "stage3_canopy_loss_10yr_timeseries.png"), Inches(6.88), Inches(1.62), width=Inches(5.82))

    add_bullets(s5, Inches(0.5), Inches(5.84), Inches(12.32), Inches(1.16), [
        ("Spatial Clustering & Temporal Trend:", "Dense high-FRP hotspots cluster along the eastern CHT & Cox's Bazar corridor. National canopy loss spiked in 2017 (21,388 ha), dipped in 2022 (14,060 ha), and resurged through 2023–2025 (21,985 ha), driven by March–April dry windows."),
    ], font_size=11.8, box_bg=WHITE)

    # ------------------------------------------------------------------
    # SLIDE 6: STAGE 4 INTERACTIVE STREAMLIT DASHBOARD
    # ------------------------------------------------------------------
    s6 = prs.slides.add_slide(blank)
    add_header(s6, "5. Stage 4: Interactive Conservation Monitoring Dashboard (Streamlit)",
               "Modern Command-Center UI with Year-Range Sliders, Reserve Selectors, Live Fire Risk Alert Cards & Synchronized Plots", 6)

    add_card_frame(s6, Inches(0.5), Inches(1.22), Inches(6.12), Inches(4.65), title="State 1: National Overview (2016–2025, All 10 Reserves)")
    s6.shapes.add_picture(str(SHOT_DIR / "dashboard_overview_all_reserves.png"), Inches(0.66), Inches(1.58), width=Inches(5.80))

    add_card_frame(s6, Inches(6.75), Inches(1.22), Inches(6.08), Inches(4.65), title="State 2: Filtered CHT Pre-Monsoon Dry (2020–2025)")
    s6.shapes.add_picture(str(SHOT_DIR / "dashboard_cht_filtered_alerts.png"), Inches(6.91), Inches(1.58), width=Inches(5.76))

    add_bullets(s6, Inches(0.5), Inches(5.98), Inches(12.32), Inches(1.04), [
        ("Live Interactive Filtering:", "Filtering from All Reserves (180,359 ha) to Chattogram Pre-Monsoon Dry (2020–2025) flags 6 Critical Alert cards with risk progress bars, updates mean NDVI (0.625 -> 0.391) & LST (29.1 -> 35.3°C), and sharpens OLS trend (+553.9 -> +1,079.1 ha/yr)."),
    ], font_size=11.5, box_bg=GUB_TINT)

    # ------------------------------------------------------------------
    # SLIDE 7: STAGE 5 ETHICS, COLOR AUDIT & REGRESSION
    # ------------------------------------------------------------------
    s7 = prs.slides.add_slide(blank)
    add_header(s7, "6. Stage 5: Color Accessibility Bias Audit & Statistical Analytics",
               "Eliminating Deuteranopia risk-tier collapse and quantifying deforestation acceleration via OLS & ANOVA", 7)

    add_card_frame(s7, Inches(0.5), Inches(1.22), Inches(6.05), Inches(4.42), title="WCAG 2.1 Contrast & Deuteranopia CVD Bias Audit")
    s7.shapes.add_picture(str(FIG_DIR / "stage5_color_contrast_bias_audit.png"), Inches(0.65), Inches(1.62), width=Inches(5.75))

    add_card_frame(s7, Inches(6.68), Inches(1.22), Inches(6.14), Inches(4.42), title="OLS Linear Regression & Deforestation Acceleration")
    s7.shapes.add_picture(str(FIG_DIR / "stage5_linear_regression_deforestation.png"), Inches(6.80), Inches(2.05), width=Inches(5.90))

    add_bullets(s7, Inches(0.5), Inches(5.75), Inches(12.32), Inches(1.25), [
        ("Accessibility Audit & Statistics:", "WCAG contrast improved from 1.53:1 (yellow FAIL) to 17.74:1 (AAA PASS); Deuteranopia min adjacent tier separation jumped 10.5x (12.0 -> 126.3 via Okabe-Ito). National OLS slope = +553.88 ha/yr (Kassalong +190.2 ha/yr); Seasonal ANOVA F = 125.31 (p = 1.41e-70); NDVI vs Loss r = -0.4278."),
    ], font_size=11.8, box_bg=WHITE)

    # ------------------------------------------------------------------
    # SLIDE 8: CONCLUSION & LIVE VIVA DEMO PLAN
    # ------------------------------------------------------------------
    s8 = prs.slides.add_slide(blank)
    add_header(s8, "7. Conservation Insights & Live Dashboard Viva Walkthrough",
               "Actionable takeaways for Bangladesh Forestry & real-time demonstration checklist", 8)

    add_bullets(s8, Inches(0.55), Inches(1.32), Inches(6.02), Inches(5.55), [
        ("1. Pre-Position Fire Suppression:", "Deploy rapid-response teams in Kassalong, Pablakhali, Sangu, Teknaf & Chandpai before March when fire risk crosses 72/100."),
        ("2. Cloud-Resilient Monitoring:", "Temporal linear interpolation preserves continuous NDVI tracking through 82.6% monsoon cloud obstruction."),
        ("3. Ethical Risk Reporting:", "Mandate CVD-safe Okabe-Ito palettes & WCAG AAA contrast on public hazard maps so emergency tiers never merge."),
        ("4. Statistical Accountability:", "Zero-baseline OLS trend lines & confidence bands prevent exaggerated fear-mongering while exposing real 2023–2025 acceleration."),
    ], font_size=13, box_bg=GUB_TINT, header="Conservation & Analytics Recommendations")

    add_bullets(s8, Inches(6.78), Inches(1.32), Inches(6.0), Inches(5.55), [
        ("Live Demo Command:", "Launch with .venv/bin/streamlit run app.py on localhost:8501."),
        ("Filter Operation 1 (Year Slider):", "Slide Year-Range to 2020–2025 -> watch OLS slope & KPI cards recompute live."),
        ("Filter Operation 2 (Division/Season):", "Isolate Chattogram + Pre-Monsoon Dry -> inspect 6 Critical Alert cards & map zoom."),
        ("Filter Operation 3 (Threshold & CVD):", "Adjust Fire Risk Threshold slider & toggle CVD-Safe Palette in Stage 5 tab."),
        ("Code Dissection Ready:", "Modular stage functions documented across pipeline_stages_1_to_5.py & app.py."),
    ], font_size=13, box_bg=WHITE, header="In-Person Dashboard Viva Walkthrough")

    out_pptx = OUT_DIR / "ADS_0613_216_Project10_Presentation_251035025.pptx"
    prs.save(str(out_pptx))
    print(f"Saved polished 8-slide presentation: {out_pptx}")


if __name__ == "__main__":
    build_deck()
