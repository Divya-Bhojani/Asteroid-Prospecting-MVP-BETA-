from pathlib import Path

from asteroid_prospecting.data_loader import load_asteroid_csv, summarize_dataset

def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    data_path = project_root / "data" / "raw" / "sample_asteroids.csv"

    asteroid_df = load_asteroid_csv(data_path)
    summary = summarize_dataset(asteroid_df)

    print("Asteroid dataset loaded successfully.")
    print(summary)

    print ("\n First 5 Rows:")
    print(
        asteroid_df[
            [
                "object_fullname",
                "orbit_class",
                "earth_moid_au",
                "absolute_magnitude_h",
                "selected_close_approach_date",
                "selected_close_approach_distance_au",
            ]
        ].head()
    )

if __name__ == "__main__":
    main()