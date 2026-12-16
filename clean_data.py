"""clean_data.py - load and clean the USGS earthquake catalogue (Japan, 2000-2025, M>=4.5).

Owner: Team 2 (skeleton by Huang Yi; cleaning log maintained by the data keeper).

Usage
-----
    from clean_data import load_clean
    df, log = load_clean()          # df: cleaned table, log: cleaning log (DataFrame)

Every cleaning step is recorded in CLEANING_LOG as (step, why, rows_before, rows_after)
so the table can be pasted into the notebook and onto one slide (Lecture 4, p.8).
"""
from pathlib import Path

import pandas as pd

DATA_PATH = Path(__file__).parent / "data" / "query.csv"

# Columns the questions need. Everything else is data-quality metadata (nst, gap, dmin ...)
# that has many NaN but is not used, so we drop the COLUMNS, not the rows.
KEEP_COLS = ["id", "time", "latitude", "longitude", "depth", "mag", "magType", "place", "type"]

# Japanese meteorological seasons
SEASON_OF_MONTH = {12: "Winter", 1: "Winter", 2: "Winter",
                   3: "Spring", 4: "Spring", 5: "Spring",
                   6: "Summer", 7: "Summer", 8: "Summer",
                   9: "Autumn", 10: "Autumn", 11: "Autumn"}
SEASON_ORDER = ["Spring", "Summer", "Autumn", "Winter"]
WEEKDAY_ORDER = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
DAY_START, DAY_END = 6, 18          # 06:00-17:59 JST = day, otherwise night


def load_raw(path: Path = DATA_PATH) -> pd.DataFrame:
    return pd.read_csv(path)


def magnitude_class(mag: float) -> str:
    """USGS-style classes, merged into three groups for our questions."""
    if mag < 5.0:
        return "Minor (4.5-4.9)"
    if mag < 6.0:
        return "Moderate (5.0-5.9)"
    return "Strong (6.0+)"


def add_time_features(df: pd.DataFrame) -> pd.DataFrame:
    """USGS times are UTC. All time questions (season, weekday, day/night) use JST."""
    df = df.copy()
    df["time_utc"] = pd.to_datetime(df["time"], utc=True)
    df["time_jst"] = df["time_utc"].dt.tz_convert("Asia/Tokyo")
    df["year"] = df["time_jst"].dt.year
    df["month"] = df["time_jst"].dt.month
    df["season"] = pd.Categorical(df["month"].map(SEASON_OF_MONTH), SEASON_ORDER, ordered=True)
    df["hour"] = df["time_jst"].dt.hour
    df["weekday"] = pd.Categorical(df["time_jst"].dt.strftime("%a"), WEEKDAY_ORDER, ordered=True)
    df["is_day"] = df["hour"].between(DAY_START, DAY_END - 1)
    df["day_night"] = df["is_day"].map({True: "Day (06-18 JST)", False: "Night (18-06 JST)"})
    df["mag_class"] = df["mag"].apply(magnitude_class)
    return df


def clean(raw: pd.DataFrame):
    """Return (clean_df, cleaning_log)."""
    log = []

    def record(step, why, before, after):
        log.append({"step": step, "why": why, "rows_before": before, "rows_after": after})

    df = raw
    n = len(df)

    # 1. duplicates (none expected, but we check and record it)
    df = df.drop_duplicates(subset="id")
    record("Remove duplicate event ids", "The same earthquake must not be counted twice", n, len(df)); n = len(df)

    # 2. non-earthquake events
    df = df[df["type"] == "earthquake"]
    record("Keep only type == 'earthquake'",
           "The file contains 5 'nuclear explosion' events (North Korea tests); they are not earthquakes", n, len(df)); n = len(df)

    # 3. required columns must be present
    df = df.dropna(subset=["time", "latitude", "longitude", "depth", "mag"])
    record("Drop rows missing time/lat/lon/depth/mag",
           "Every question needs these columns (in this file none are missing)", n, len(df)); n = len(df)

    # 4. drop unused quality columns (columns, not rows)
    df = df[KEEP_COLS]
    record("Drop unused quality columns (nst, gap, dmin, errors ...)",
           "They have many NaN but no question uses them; dropping rows would lose data for nothing", n, len(df))

    # 5. time features
    df = add_time_features(df)
    record("Convert time UTC -> JST, add year/month/season/weekday/hour/day_night/mag_class",
           "Time questions are about Japan local time; USGS publishes UTC", n, len(df))

    # 6. sanity ranges (recorded even when nothing is removed)
    ok = df["mag"].between(4.5, 10) & df["depth"].between(0, 800) & \
        df["latitude"].between(24, 46) & df["longitude"].between(122, 150)
    df = df[ok]
    record("Check impossible values (mag, depth, lat, lon ranges)",
           "describe() shows all values inside the query box; nothing removed", n, len(df))

    return df.reset_index(drop=True), pd.DataFrame(log)


def load_clean(path: Path = DATA_PATH):
    return clean(load_raw(path))


if __name__ == "__main__":
    df, log = load_clean()
    print(df.shape)
    print(log.to_string(index=False))
    print(df[["time_jst", "mag", "season", "weekday", "day_night", "mag_class"]].head())
