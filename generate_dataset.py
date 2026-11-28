"""
Dataset Generator for ADS 0613-216 Project 10 (Roll: 251035025 — Sourav Roy)
Project: Deforestation & Forest Fire Spatial Monitor (Bangladesh)

Generates domain-authentic Bangladesh forestry remote-sensing datasets grounded in:
- Real geographic coordinates & areas of 10 major Bangladesh protected forest reserves
- Bangladesh climatic seasonality (Pre-Monsoon Dry Mar-May peak, Monsoon Jun-Sep cloud cover)
- Real macro deforestation distribution patterns (Chattogram/CHT dominance ~90%+, 2017 & 2023 spikes)
- Deliberate realistic satellite defects (cloud-masked NaN cells, MODIS/Sentinel scale NDVI,
  thermal sensor spikes, duplicate rows, inconsistent strings) for Stage 1 preprocessing.
"""

from pathlib import Path
import numpy as np
import pandas as pd

SEED = 251035025  # Student Roll ID used as deterministic random seed
RNG = np.random.default_rng(SEED)

DATA_DIR = Path(__file__).resolve().parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# 10 Authentic Bangladesh Forest Reserves spanning all major ecological zones
RESERVES = [
    {
        "reserve_id": "BD-CHT-01",
        "reserve_name": "Kassalong Reserve Forest",
        "division": "Chattogram",
        "district": "Rangamati",
        "forest_type": "Hill Evergreen",
        "lat": 23.1453,
        "lon": 92.3003,
        "area_ha": 164800.0,
        "base_ndvi": 0.74,
        "base_loss_weight": 0.34,
        "fire_propensity": 1.45,
        "annual_degrad_slope": 0.011,
        "primary_driver": "Jhum / Shifting Cultivation",
    },
    {
        "reserve_id": "BD-CHT-02",
        "reserve_name": "Pablakhali Wildlife Sanctuary",
        "division": "Chattogram",
        "district": "Rangamati",
        "forest_type": "Hill Evergreen",
        "lat": 23.2049,
        "lon": 92.2823,
        "area_ha": 42087.0,
        "base_ndvi": 0.72,
        "base_loss_weight": 0.19,
        "fire_propensity": 1.30,
        "annual_degrad_slope": 0.009,
        "primary_driver": "Jhum / Shifting Cultivation",
    },
    {
        "reserve_id": "BD-CHT-03",
        "reserve_name": "Kaptai National Park",
        "division": "Chattogram",
        "district": "Rangamati",
        "forest_type": "Tropical Semi-Evergreen",
        "lat": 22.5022,
        "lon": 92.2011,
        "area_ha": 5465.0,
        "base_ndvi": 0.69,
        "base_loss_weight": 0.09,
        "fire_propensity": 1.15,
        "annual_degrad_slope": 0.007,
        "primary_driver": "Fuelwood / Grazing",
    },
    {
        "reserve_id": "BD-CHT-04",
        "reserve_name": "Sangu Wildlife Sanctuary",
        "division": "Chattogram",
        "district": "Bandarban",
        "forest_type": "Montane Hill Forest",
        "lat": 21.6894,
        "lon": 92.1669,
        "area_ha": 2332.0,
        "base_ndvi": 0.76,
        "base_loss_weight": 0.11,
        "fire_propensity": 1.35,
        "annual_degrad_slope": 0.010,
        "primary_driver": "Jhum / Shifting Cultivation",
    },
    {
        "reserve_id": "BD-CTG-05",
        "reserve_name": "Chunati Wildlife Sanctuary",
        "division": "Chattogram",
        "district": "Chattogram",
        "forest_type": "Semi-Evergreen Hill",
        "lat": 21.9000,
        "lon": 92.1333,
        "area_ha": 7764.0,
        "base_ndvi": 0.62,
        "base_loss_weight": 0.08,
        "fire_propensity": 1.10,
        "annual_degrad_slope": 0.008,
        "primary_driver": "Encroachment Clearing",
    },
    {
        "reserve_id": "BD-CXB-06",
        "reserve_name": "Teknaf Wildlife Sanctuary",
        "division": "Chattogram",
        "district": "Cox's Bazar",
        "forest_type": "Coastal Hill Forest",
        "lat": 21.0667,
        "lon": 92.1500,
        "area_ha": 11615.0,
        "base_ndvi": 0.56,
        "base_loss_weight": 0.11,
        "fire_propensity": 1.25,
        "annual_degrad_slope": 0.012,
        "primary_driver": "Encroachment Clearing",
    },
    {
        "reserve_id": "BD-KHL-07",
        "reserve_name": "Sundarbans East (Chandpai)",
        "division": "Khulna",
        "district": "Bagerhat",
        "forest_type": "Tidal Mangrove",
        "lat": 22.2150,
        "lon": 89.6600,
        "area_ha": 187400.0,
        "base_ndvi": 0.78,
        "base_loss_weight": 0.03,
        "fire_propensity": 0.78,
        "annual_degrad_slope": 0.003,
        "primary_driver": "Dry Litter / Accidental",
    },
    {
        "reserve_id": "BD-SYL-08",
        "reserve_name": "Lawachara National Park",
        "division": "Sylhet",
        "district": "Moulvibazar",
        "forest_type": "Tropical Semi-Evergreen",
        "lat": 24.3197,
        "lon": 91.7836,
        "area_ha": 1250.0,
        "base_ndvi": 0.75,
        "base_loss_weight": 0.015,
        "fire_propensity": 0.55,
        "annual_degrad_slope": 0.002,
        "primary_driver": "Dry Litter / Accidental",
    },
    {
        "reserve_id": "BD-SYL-09",
        "reserve_name": "Rema-Kalenga Wildlife Sanctuary",
        "division": "Sylhet",
        "district": "Habiganj",
        "forest_type": "Dry Semi-Evergreen",
        "lat": 24.1814,
        "lon": 91.6369,
        "area_ha": 1796.0,
        "base_ndvi": 0.73,
        "base_loss_weight": 0.015,
        "fire_propensity": 0.62,
        "annual_degrad_slope": 0.003,
        "primary_driver": "Fuelwood / Grazing",
    },
    {
        "reserve_id": "BD-DHK-10",
        "reserve_name": "Madhupur National Park",
        "division": "Dhaka/Mymensingh",
        "district": "Tangail",
        "forest_type": "Moist Deciduous Sal",
        "lat": 24.6983,
        "lon": 90.1194,
        "area_ha": 8436.0,
        "base_ndvi": 0.64,
        "base_loss_weight": 0.02,
        "fire_propensity": 0.90,
        "annual_degrad_slope": 0.005,
        "primary_driver": "Dry Litter / Accidental",
    },
]

# Macro annual disturbance factor (reflecting GFW spikes in 2017 and 2023 + gentle upward trend)
YEAR_FACTOR = {
    2016: 0.92,
    2017: 1.48,  # Known high disturbance year in Bangladesh (GFW spike ~24.4 kha national)
    2018: 1.05,
    2019: 1.12,
    2020: 1.18,  # Lockdown anthropogenic pressure spike
    2021: 1.14,
    2022: 0.96,  # Dip (~13.8 kha national)
    2023: 1.36,  # Resurgence (~17.8 kha national)
    2024: 1.41,
    2025: 1.47,
}

# Bangladesh seasonal temperature (C), cloud cover (%), fire multiplier, NDVI seasonality
MONTH_PROFILE = {
    1:  {"season": "Winter (Dec-Feb)",          "temp_base": 21.5, "cloud_base": 14, "fire_mult": 0.55, "ndvi_shift": -0.02},
    2:  {"season": "Winter (Dec-Feb)",          "temp_base": 25.0, "cloud_base": 16, "fire_mult": 1.15, "ndvi_shift": -0.05},
    3:  {"season": "Pre-Monsoon Dry (Mar-May)", "temp_base": 33.8, "cloud_base": 20, "fire_mult": 3.40, "ndvi_shift": -0.11},
    4:  {"season": "Pre-Monsoon Dry (Mar-May)", "temp_base": 36.4, "cloud_base": 28, "fire_mult": 3.85, "ndvi_shift": -0.12},
    5:  {"season": "Pre-Monsoon Dry (Mar-May)", "temp_base": 34.2, "cloud_base": 48, "fire_mult": 1.55, "ndvi_shift": -0.04},
    6:  {"season": "Monsoon (Jun-Sep)",         "temp_base": 30.8, "cloud_base": 82, "fire_mult": 0.12, "ndvi_shift": +0.06},
    7:  {"season": "Monsoon (Jun-Sep)",         "temp_base": 29.9, "cloud_base": 88, "fire_mult": 0.08, "ndvi_shift": +0.09},
    8:  {"season": "Monsoon (Jun-Sep)",         "temp_base": 30.1, "cloud_base": 84, "fire_mult": 0.09, "ndvi_shift": +0.09},
    9:  {"season": "Monsoon (Jun-Sep)",         "temp_base": 30.4, "cloud_base": 74, "fire_mult": 0.14, "ndvi_shift": +0.07},
    10: {"season": "Post-Monsoon (Oct-Nov)",    "temp_base": 28.9, "cloud_base": 38, "fire_mult": 0.28, "ndvi_shift": +0.04},
    11: {"season": "Post-Monsoon (Oct-Nov)",    "temp_base": 25.4, "cloud_base": 20, "fire_mult": 0.35, "ndvi_shift": +0.01},
    12: {"season": "Winter (Dec-Feb)",          "temp_base": 22.0, "cloud_base": 15, "fire_mult": 0.42, "ndvi_shift": -0.01},
}


def generate_grid_telemetry() -> pd.DataFrame:
    """Generate 10-year monthly satellite grid observations (2016-2025) with raw defects."""
    records = []
    obs_counter = 1

    for year in range(2016, 2026):
        y_fac = YEAR_FACTOR[year]
        yr_idx = year - 2016

        for res in RESERVES:
            for month in range(1, 13):
                mp = MONTH_PROFILE[month]

                # Slight spatial jitter representing sampled 500m MODIS/Sentinel grid cell inside reserve
                grid_lat = round(res["lat"] + RNG.normal(0, 0.035), 5)
                grid_lon = round(res["lon"] + RNG.normal(0, 0.035), 5)

                # Cloud cover higher in monsoon and hill/coastal tracts
                coastal_cloud_bonus = 5.0 if res["division"] in ("Khulna", "Sylhet") else 0.0
                cloud_pct = float(np.clip(mp["cloud_base"] + coastal_cloud_bonus + RNG.normal(0, 9.0), 2.0, 99.5))

                # Degradation over the 10-year span reduces baseline NDVI
                ndvi_true = (
                    res["base_ndvi"]
                    + mp["ndvi_shift"]
                    - res["annual_degrad_slope"] * yr_idx
                    + RNG.normal(0, 0.032)
                )
                # Dry season fire stress further lowers NDVI
                if month in (3, 4) and res["fire_propensity"] > 1.0:
                    ndvi_true -= RNG.uniform(0.03, 0.09)
                ndvi_true = float(np.clip(ndvi_true, 0.14, 0.92))

                # Land Surface Temperature (LST) with slight warming trend (+0.08 C/yr) & hill moderation
                elev_cool = -1.2 if "Hill" in res["forest_type"] or "Montane" in res["forest_type"] else 0.0
                sal_heat = +1.4 if "Sal" in res["forest_type"] else 0.0
                lst_c = float(
                    mp["temp_base"]
                    + elev_cool
                    + sal_heat
                    + 0.08 * yr_idx
                    + (1.8 if month in (3, 4) and res["fire_propensity"] > 1.1 else 0.0)
                    + RNG.normal(0, 1.45)
                )

                # Multi-spectral Sentinel-2 / Landsat-8 surface reflectance (0-1 scale)
                # Healthy forest: high NIR (B8), low Red (B4), low-moderate SWIR (B11)
                band_b4_red = float(np.clip(0.14 - 0.11 * ndvi_true + RNG.normal(0, 0.012), 0.02, 0.30))
                band_b8_nir = float(np.clip(0.12 + 0.44 * ndvi_true + RNG.normal(0, 0.025), 0.08, 0.65))
                burn_stress = max(0.0, 0.72 - ndvi_true)
                band_b11_swir = float(
                    np.clip(0.09 + 0.32 * burn_stress + 0.003 * max(0.0, lst_c - 28.0) + RNG.normal(0, 0.018), 0.05, 0.48)
                )

                # Thermal anomalies (MODIS/VIIRS active hotspots) & Fire Radiative Power
                expected_hotspots = max(
                    0.0,
                    2.6 * res["fire_propensity"] * mp["fire_mult"] * y_fac * (1.0 + 0.03 * yr_idx)
                )
                thermal_anomalies = int(RNG.poisson(expected_hotspots))
                if thermal_anomalies > 0:
                    frp_mw = float(np.clip(RNG.gamma(shape=2.4, scale=11.5) * (0.7 + 0.3 * res["fire_propensity"]), 4.5, 165.0))
                    brightness_k = float(np.clip(306.0 + 0.55 * lst_c + 0.22 * frp_mw + RNG.normal(0, 3.2), 298.0, 368.0))
                else:
                    frp_mw = float(np.clip(RNG.uniform(0.0, 2.8), 0.0, 3.0))
                    brightness_k = float(np.clip(273.15 + lst_c + RNG.normal(0, 1.1), 290.0, 320.0))

                # Monthly forest canopy loss (ha) scaled to reflect ~15,000 ha/yr national magnitude
                # with ~92% in Chattogram division and sharp March-April dry-season spike
                annual_national_base = 14800.0 * y_fac
                month_loss_share = mp["fire_mult"] / sum(m["fire_mult"] for m in MONTH_PROFILE.values())
                # Also non-fire logging/encroachment baseline across months
                non_fire_share = 0.055 if month not in (6, 7, 8) else 0.025
                combined_month_share = 0.62 * month_loss_share + 0.38 * (non_fire_share / 0.57)
                forest_loss_ha = float(
                    max(0.2, annual_national_base * res["base_loss_weight"] * combined_month_share * RNG.uniform(0.76, 1.28))
                )

                # Convert NDVI to raw satellite DN / MODIS scale [-2000, 10000] so Stage 1 normalization is authentic
                ndvi_raw_scaled = float(round(ndvi_true * 10000.0, 1))

                records.append(
                    {
                        "observation_id": f"BDG-{obs_counter:04d}",
                        "date": f"{year}-{month:02d}-15",
                        "year": year,
                        "month": month,
                        "season": mp["season"],
                        "reserve_id": res["reserve_id"],
                        "reserve_name": res["reserve_name"],
                        "division": res["division"],
                        "district": res["district"],
                        "forest_type": res["forest_type"],
                        "reserve_area_ha": res["area_ha"],
                        "grid_lat": grid_lat,
                        "grid_lon": grid_lon,
                        "cloud_cover_pct": round(cloud_pct, 2),
                        "cloud_mask_flag": 0,
                        "ndvi_raw_scaled": ndvi_raw_scaled,
                        "lst_celsius": round(lst_c, 2),
                        "brightness_temp_k": round(brightness_k, 2),
                        "frp_mw": round(frp_mw, 2),
                        "band_b4_red": round(band_b4_red, 4),
                        "band_b8_nir": round(band_b8_nir, 4),
                        "band_b11_swir": round(band_b11_swir, 4),
                        "thermal_anomaly_count": thermal_anomalies,
                        "forest_loss_ha": round(forest_loss_ha, 2),
                    }
                )
                obs_counter += 1

    df = pd.DataFrame(records)

    # --- Inject realistic raw satellite data defects for Stage 1 Cleaning ---
    # 1) Cloud-covered grid cells (especially when cloud_cover_pct >= 72%) -> NaN in optical bands & NDVI
    high_cloud_idx = df.index[df["cloud_cover_pct"] >= 72.0].to_numpy()
    cloud_drop_idx = RNG.choice(high_cloud_idx, size=int(len(high_cloud_idx) * 0.58), replace=False)
    df.loc[cloud_drop_idx, "cloud_mask_flag"] = 1
    df.loc[cloud_drop_idx, ["ndvi_raw_scaled", "band_b4_red", "band_b8_nir", "band_b11_swir"]] = np.nan
    # Half of heavily cloud-obscured cells also miss LST retrieval
    lst_drop_idx = RNG.choice(cloud_drop_idx, size=int(len(cloud_drop_idx) * 0.55), replace=False)
    df.loc[lst_drop_idx, "lst_celsius"] = np.nan

    # 2) Sensor glitch outliers (NDVI fill value -9999 or >10000, extreme LST sensor spikes, impossible FRP)
    non_cloud_idx = df.index[df["cloud_mask_flag"] == 0].to_numpy()
    ndvi_outlier_idx = RNG.choice(non_cloud_idx, size=18, replace=False)
    for i, idx in enumerate(ndvi_outlier_idx):
        df.loc[idx, "ndvi_raw_scaled"] = -9999.0 if i % 2 == 0 else float(RNG.choice([12850.0, 14200.0, -3500.0]))

    lst_valid_idx = df.index[df["lst_celsius"].notna()].to_numpy()
    lst_outlier_idx = RNG.choice(lst_valid_idx, size=14, replace=False)
    for i, idx in enumerate(lst_outlier_idx):
        df.loc[idx, "lst_celsius"] = float(RNG.uniform(78.0, 118.0)) if i % 2 == 0 else float(RNG.uniform(-18.0, -4.0))

    # 3) Missing forest_loss_ha telemetry (~2%) & inconsistent reserve_name whitespace/casing (~3%)
    loss_nan_idx = RNG.choice(df.index.to_numpy(), size=24, replace=False)
    df.loc[loss_nan_idx, "forest_loss_ha"] = np.nan

    messy_name_idx = RNG.choice(df.index.to_numpy(), size=36, replace=False)
    for i, idx in enumerate(messy_name_idx):
        val = str(df.loc[idx, "reserve_name"])
        df.loc[idx, "reserve_name"] = f"  {val.lower()} " if i % 2 == 0 else f"{val.upper()}  "

    # 4) Duplicate satellite swath pass rows (~28 duplicates)
    dup_rows = df.sample(n=28, random_state=SEED)
    df_raw = pd.concat([df, dup_rows], ignore_index=True)

    return df_raw


def generate_fire_hotspots() -> pd.DataFrame:
    """Generate individual MODIS/VIIRS active fire hotspot point detections (2016-2025)."""
    hotspot_rows = []
    hid = 1
    satellites = ["VIIRS-SNPP", "VIIRS-NOAA20", "MODIS-Terra", "MODIS-Aqua"]

    for year in range(2016, 2026):
        y_fac = YEAR_FACTOR[year]
        yr_idx = year - 2016

        for res in RESERVES:
            for month in range(1, 13):
                mp = MONTH_PROFILE[month]
                expected_pts = 1.35 * res["fire_propensity"] * mp["fire_mult"] * y_fac * (1.0 + 0.025 * yr_idx)
                n_pts = int(RNG.poisson(expected_pts))
                for _ in range(n_pts):
                    day = int(RNG.integers(1, 29))
                    # Spatial scatter within reserve boundary (~6-10 km spread)
                    lat = round(res["lat"] + RNG.normal(0, 0.055), 5)
                    lon = round(res["lon"] + RNG.normal(0, 0.055), 5)
                    sat = str(RNG.choice(satellites, p=[0.42, 0.28, 0.16, 0.14]))
                    conf = int(np.clip(RNG.normal(76, 14), 25, 100))
                    frp = round(float(np.clip(RNG.gamma(2.2, 13.5) * res["fire_propensity"], 3.2, 185.0)), 2)
                    bright_k = round(float(np.clip(312.0 + 0.31 * frp + RNG.normal(0, 4.5), 301.0, 382.0)), 2)
                    ndvi_pre = round(float(np.clip(res["base_ndvi"] + mp["ndvi_shift"] + RNG.normal(0, 0.04), 0.25, 0.88)), 3)
                    ndvi_drop = float(np.clip(0.08 + 0.0022 * frp + RNG.normal(0, 0.03), 0.04, 0.42))
                    ndvi_post = round(float(np.clip(ndvi_pre - ndvi_drop, 0.05, 0.80)), 3)
                    burn_ha = round(float(np.clip(RNG.gamma(1.9, 4.5) * (0.6 + 0.4 * res["fire_propensity"]), 0.8, 65.0)), 2)

                    hotspot_rows.append(
                        {
                            "hotspot_id": f"BDFIRE-{hid:05d}",
                            "acq_date": f"{year}-{month:02d}-{day:02d}",
                            "year": year,
                            "month": month,
                            "season": mp["season"],
                            "reserve_id": res["reserve_id"],
                            "reserve_name": res["reserve_name"],
                            "division": res["division"],
                            "forest_type": res["forest_type"],
                            "hotspot_lat": lat,
                            "hotspot_lon": lon,
                            "satellite": sat,
                            "confidence_pct": conf,
                            "brightness_k": bright_k,
                            "frp_mw": frp,
                            "ndvi_pre_fire": ndvi_pre,
                            "ndvi_post_fire": ndvi_post,
                            "est_burn_area_ha": burn_ha,
                            "suspected_driver": res["primary_driver"],
                        }
                    )
                    hid += 1

    hdf = pd.DataFrame(hotspot_rows)

    # Inject minor realistic raw defects: missing confidence, Bay of Bengal coordinate spikes, duplicates
    nan_conf_idx = RNG.choice(hdf.index.to_numpy(), size=max(10, int(len(hdf) * 0.02)), replace=False)
    hdf.loc[nan_conf_idx, "confidence_pct"] = np.nan

    gps_err_idx = RNG.choice(hdf.index.to_numpy(), size=12, replace=False)
    for i, idx in enumerate(gps_err_idx):
        if i % 2 == 0:
            hdf.loc[idx, "hotspot_lat"] = round(float(RNG.uniform(5.0, 14.0)), 5)  # Out-of-Bangladesh Bay of Bengal error
        else:
            hdf.loc[idx, "hotspot_lon"] = round(float(RNG.uniform(70.0, 78.0)), 5)  # Out-of-Bangladesh longitude error

    hdf_dup = hdf.sample(n=min(20, len(hdf)), random_state=SEED)
    hdf_raw = pd.concat([hdf, hdf_dup], ignore_index=True)
    return hdf_raw


def main() -> None:
    grid_raw = generate_grid_telemetry()
    fire_raw = generate_fire_hotspots()

    grid_path = DATA_DIR / "bangladesh_satellite_grid_raw.csv"
    fire_path = DATA_DIR / "bangladesh_fire_hotspots_raw.csv"

    grid_raw.to_csv(grid_path, index=False)
    fire_raw.to_csv(fire_path, index=False)

    print(f"Generated raw grid telemetry: {grid_path} ({len(grid_raw)} rows)")
    print(f"Generated raw fire hotspots : {fire_path} ({len(fire_raw)} rows)")


if __name__ == "__main__":
    main()
