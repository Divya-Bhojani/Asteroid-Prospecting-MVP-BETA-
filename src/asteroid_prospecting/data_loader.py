from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS = [
    "object_fullname",
    "primary_designation",
    "neo",
    "pha",
    "orbit_class",
    "semi_major_axis_au",
    "eccentricity",
    "inclination_deg",
    "earth_moid_au",
    "absolute_magnitude_h",
    "data_arc_span_days",
    "condition_code",
    "observations_used_total",
    "selected_close_approach_body",
    "selected_close_approach_date",
    "selected_close_approach_distance_au",
    "selected_close_approach_relative_velocity_km_s",
]

NUMERIC_COLUMNS = [
    "semi_major_axis_au",
    "eccentricity",
    "inclination_deg",
    "perihelion_au",
    "aphelion_au",
    "orbital_period_years",
    "earth_moid_au",
    "absolute_magnitude_h",
    "estimated_diameter_km",
    "diameter_uncertainty_km",
    "albedo",
    "data_arc_span_days",
    "condition_code",
    "observations_used_total",
    "selected_close_approach_distance_au",
    "selected_close_approach_relative_velocity_km_s",
]


DATE_COLUMNS = ["selected_close_approach_date",]

def load_asteroid_csv(file_path: str | Path) -> pd.DataFrame:

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Could not find CSV file: {path}")

    df = pd.read_csv(path)

    df = df.dropna(how="all").copy()

    df.columns = df.columns.str.strip()

    validate_required_columns(df)

    df = convert_numeric_columns(df)
    df = convert_date_columns(df)

    return df

def validate_required_columns(df: pd.DataFrame) -> None:

    missing_columns = [col for col in REQUIRED_COLUMNS if col not in df.columns]

    if missing_columns:
        raise ValueError(
            "Missing required columns in asteroid dataset: " + ",".join(missing_columns)
                         )
def convert_numeric_columns(df: pd.DataFrame) -> pd.DataFrame:

    df = df.copy()

    for col in NUMERIC_COLUMNS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    return df

def convert_date_columns(df: pd.DataFrame) -> pd.DataFrame:

    df = df.copy()

    for col in DATE_COLUMNS:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce", dayfirst=True)

    return df

def summarize_dataset(df: pd.DataFrame) -> dict:

    summary = {
        "rows": len(df),
        "columns": len(df.columns),
        "neo_count": int((df["neo"] == "Y").sum()) if "neo" in df.columns else None,
        "pha_count": int((df["pha"] == "Y").sum()) if "pha" in df.columns else None,
        "orbit_classes": sorted(df["orbit_class"].dropna().unique().tolist())
        if "orbit_class" in df.columns
        else [],
    }

    return summary
