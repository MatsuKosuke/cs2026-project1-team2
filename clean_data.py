"""clean_data.py - load and clean the USGS earthquake catalogue (Japan, 2000-2025, M>=4.5).

Team 2, CS Fundamentals. Written by Huang Yi (specification, decisions, checks) with AI
assistance for the pandas syntax; see AI_USAGE.md.

Usage
-----
    from clean_data import load_clean
    df, log = load_clean()      # df: cleaned table, log: cleaning log (DataFrame)

Design
------
* ONE entry point (load_clean) and ONE cleaning log. The log is produced BY the code, not
  written by hand, so the numbers on the "Cleaning" slide always match the code
  (Lecture 4, p.8: "step / why / rows before -> after").
* "Look first, then clean" (Lecture 4, p.5). Before writing this file we ran
  df.shape, df.dtypes, df.isna().sum(), df.describe(), df.duplicated().sum().
  What we saw decided every step below; the results are quoted in the comments.
* Every decision that could be argued about (season boundaries, day/night hours,
  magnitude classes) is a named constant at the top, so it can be changed in one place
  and discussed in the presentation.

DECISION LOG (newest at the bottom)
-----------------------------------
2026-12-16  Huang Yi  First version.
  - Looked at the raw file: 16,792 rows x 22 cols; time/lat/lon/depth/mag/place have
    0 NaN; nst 5,252 NaN, dmin 9,448 NaN, horizontalError 10,183 NaN, magError 9,619 NaN
    (quality metadata, unused). 0 duplicate rows, 0 duplicate ids. type: 16,787
    'earthquake' + 5 'nuclear explosion'. status: all 'reviewed'.
  - Decided to remove the 5 nuclear explosions (North Korean tests fall inside the
    query box). Only step that removes rows: 16,792 -> 16,787.
  - Decided to drop unused COLUMNS instead of rows with NaN (Lecture 4, p.7: dropna()
    on the whole table would have thrown away rows for columns we never use).
  - Decided to convert UTC -> JST before any time analysis. Check: 2011 has 3,754
    events in UTC but 3,757 in JST - the 3 events near midnight UTC moved year.
  - Decided NOT to remove 2011 (Tohoku + aftershocks). It is real data, not dirt.
    It is handled in the charts (highlight + an "excluding 2011" view), not here.
  - Season = Japanese meteorological seasons (Dec-Feb winter), so a month table is
    used, not pandas quarters. Day = 06:00-17:59 JST (arbitrary; constant below).
  - Magnitude classes follow USGS wording (light/moderate/strong) merged into three
    groups, because this dataset has magnitude only, no JMA shaking intensity.
"""
from pathlib import Path

import pandas as pd

DATA_PATH = Path(__file__).parent / "data" / "query.csv"

# ---------------------------------------------------------------------------
# Constants - the decisions. Change them here, nowhere else.
# ---------------------------------------------------------------------------

# Columns the three questions need. Everything else in the file is data-quality
# metadata (nst, gap, dmin, rms, horizontalError, depthError, magError, magNst,
# net, updated, status, locationSource, magSource) with many NaN but no use for us.
KEEP_COLS = ["id", "time", "latitude", "longitude", "depth", "mag", "magType", "place", "type"]

# Japanese meteorological seasons. Winter crosses the year (Dec, Jan, Feb),
# so we map by month instead of using calendar quarters.
SEASON_OF_MONTH = {12: "Winter", 1: "Winter", 2: "Winter",
                   3: "Spring", 4: "Spring", 5: "Spring",
                   6: "Summer", 7: "Summer", 8: "Summer",
                   9: "Autumn", 10: "Autumn", 11: "Autumn"}
SEASON_ORDER = ["Spring", "Summer", "Autumn", "Winter"]      # display order in charts
WEEKDAY_ORDER = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

# Day / night boundary in JST. 06:00-17:59 = day, 18:00-05:59 = night.
# This is a judgement call; if the conclusion changes with 07-19, we must say so.
DAY_START, DAY_END = 6, 18

# Sanity ranges: the USGS query box and physically possible values.
# Deepest earthquake ever recorded ~750 km; max magnitude in file is 9.1.
MAG_RANGE = (4.5, 10.0)
DEPTH_RANGE = (0.0, 800.0)
LAT_RANGE = (24.0, 46.0)
LON_RANGE = (122.0, 150.0)


def load_raw(path: Path = DATA_PATH) -> pd.DataFrame:
    """Read the CSV exactly as downloaded. No changes here - 'look first'."""
    return pd.read_csv(path)


def magnitude_class(mag: float) -> str:
    """Three magnitude groups (the data has no shaking intensity, only magnitude).

    USGS classes: 4.0-4.9 light, 5.0-5.9 moderate, 6.0-6.9 strong, 7.0+ major.
    The file starts at 4.5, and 7.0+ is rare (tens of events), so we merge 6.0+.
    """
    if mag < 5.0:
        return "Minor (4.5-4.9)"
    if mag < 6.0:
        return "Moderate (5.0-5.9)"
    return "Strong (6.0+)"


def add_time_features(df: pd.DataFrame) -> pd.DataFrame:
    """Convert UTC -> JST and derive the columns the time questions need.

    WHY: USGS publishes times in UTC (the 'Z' at the end of the time string).
    All our questions ask about Japan local time: 'day or night', 'which weekday',
    'which season'. Without the conversion, every event between 00:00 and 08:59 JST
    would be counted on the previous day, and night/day counts would be wrong.
    CHECK: 2011 has 3,754 rows in UTC and 3,757 in JST (events near midnight UTC on
    31 Dec 2010 / 2011 move year). That difference is the conversion working.
    """
    df = df.copy()
    df["time_utc"] = pd.to_datetime(df["time"], utc=True)          # parse, keep tz
    df["time_jst"] = df["time_utc"].dt.tz_convert("Asia/Tokyo")    # UTC+9, no DST
    df["year"] = df["time_jst"].dt.year
    df["month"] = df["time_jst"].dt.month
    # ordered Categorical so groupby/plots sort Spring..Winter, not alphabetically
    df["season"] = pd.Categorical(df["month"].map(SEASON_OF_MONTH), SEASON_ORDER, ordered=True)
    df["hour"] = df["time_jst"].dt.hour
    df["weekday"] = pd.Categorical(df["time_jst"].dt.strftime("%a"), WEEKDAY_ORDER, ordered=True)
    df["is_day"] = df["hour"].between(DAY_START, DAY_END - 1)      # 6..17 inclusive
    df["day_night"] = df["is_day"].map({True: "Day (06-18 JST)", False: "Night (18-06 JST)"})
    df["mag_class"] = df["mag"].apply(magnitude_class)
    return df


def clean(raw: pd.DataFrame):
    """Apply the cleaning steps and return (clean_df, cleaning_log).

    Each step records: what we did, why, rows before -> after. Steps that remove
    nothing are still recorded: 'we checked and found nothing' is part of the evidence.
    """
    log = []

    def record(step, why, before, after):
        log.append({"step": step, "why": why, "rows_before": before, "rows_after": after})

    df = raw
    n = len(df)

    # ---- Step 1: duplicates -------------------------------------------------
    # Dirty-data type 2 (Lecture 4, p.6). We compare on 'id' (USGS unique event id),
    # not on whole rows, because 'updated' changes when USGS revises an event, so two
    # copies of the same earthquake could differ in that column.
    # OBSERVED: 0 duplicates. Recorded anyway.
    df = df.drop_duplicates(subset="id")
    record("Remove duplicate event ids",
           "The same earthquake must not be counted twice (checked on USGS id)", n, len(df))
    n = len(df)

    # ---- Step 2: non-earthquake events --------------------------------------
    # The 'type' column has 16,787 'earthquake' and 5 'nuclear explosion'
    # (North Korean nuclear tests, ~41N 129E, inside our lat/lon box).
    # They are not earthquakes; keeping them would add 5 fake events near Hokkaido's
    # latitude. This is the ONLY step that removes rows: 16,792 -> 16,787.
    df = df[df["type"] == "earthquake"]
    record("Keep only type == 'earthquake'",
           "The file contains 5 'nuclear explosion' events (North Korea tests); they are not earthquakes",
           n, len(df))
    n = len(df)

    # ---- Step 3: missing values in REQUIRED columns only --------------------
    # Dirty-data type 1. We drop rows only when a column our questions need is
    # missing. We do NOT call df.dropna() on the whole table: with ~50% NaN in the
    # quality columns that would delete about half the rows for no reason (p.7).
    # OBSERVED: 0 NaN in these five columns, so nothing is removed.
    df = df.dropna(subset=["time", "latitude", "longitude", "depth", "mag"])
    record("Drop rows missing time/lat/lon/depth/mag",
           "Every question needs these columns (in this file none are missing)", n, len(df))
    n = len(df)

    # ---- Step 4: drop unused COLUMNS (not rows) -----------------------------
    # nst (5,252 NaN), gap (1,381), dmin (9,448), horizontalError (10,183),
    # depthError (4,426), magError (9,619), magNst (2,857) describe how well the
    # event was located, not the event itself. No question uses them.
    # Dropping the columns costs zero information for us; dropping rows would.
    df = df[KEEP_COLS]
    record("Drop unused quality columns (nst, gap, dmin, errors ...)",
           "They have many NaN but no question uses them; dropping rows would lose data for nothing",
           n, len(df))

    # ---- Step 5: time zone and derived columns ------------------------------
    # Wrong-type / wrong-reference data: 'time' is a text column in UTC.
    # See add_time_features() for the reasoning and the 3,754 vs 3,757 check.
    df = add_time_features(df)
    record("Convert time UTC -> JST, add year/month/season/weekday/hour/day_night/mag_class",
           "Time questions are about Japan local time; USGS publishes UTC", n, len(df))

    # ---- Step 6: impossible values ------------------------------------------
    # Dirty-data type 5. describe() showed: mag 4.5-9.1, depth 0-683 km,
    # lat 24.0-46.0, lon 122.0-150.0 - all inside the query box and physically
    # possible, so nothing is removed. The check stays so that a re-downloaded
    # file with a bad row cannot pass silently.
    ok = (df["mag"].between(*MAG_RANGE) & df["depth"].between(*DEPTH_RANGE)
          & df["latitude"].between(*LAT_RANGE) & df["longitude"].between(*LON_RANGE))
    df = df[ok]
    record("Check impossible values (mag, depth, lat, lon ranges)",
           "describe() shows all values inside the query box; nothing removed", n, len(df))

    # NOT a cleaning step, on purpose: 2011 (3,757 events, ~7x a normal year) is the
    # Tohoku earthquake and its aftershocks. Real data stays. Charts handle it.

    return df.reset_index(drop=True), pd.DataFrame(log)


def load_clean(path: Path = DATA_PATH):
    """The one function other files should call."""
    return clean(load_raw(path))


if __name__ == "__main__":
    # Quick self-check: python clean_data.py
    raw = load_raw()
    df, log = load_clean()
    print("raw:", raw.shape, "-> clean:", df.shape)
    print(log.to_string(index=False))
    print(df[["time_utc", "time_jst", "mag", "season", "weekday", "day_night", "mag_class"]].head())
    # the UTC vs JST check quoted in the docstring
    utc_2011 = (pd.to_datetime(raw["time"], utc=True).dt.year == 2011).sum()
    print("2011 events: UTC", utc_2011, "/ JST", (df["year"] == 2011).sum())
