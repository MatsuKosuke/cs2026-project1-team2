# (Draft) README written by Jiajun for his stand-alone Q3 script

Kept for the record; the script itself is `docs/jiajun_q3_draft.ipynb`. The team version of Q3 lives in `visualize_data.py` (functions `plot_counts_by_day_night`, `plot_counts_by_weekday`, `plot_counts_by_hour`, `plot_map_by_season`).

---

# Earthquake Analysis — Q3: Day/Night, Weekday & Seasonal Distribution

Analysis of earthquake occurrences in and around Japan, focusing on **temporal patterns** (time of day, day of week, season) and their **spatial distribution** by season. Built as part of a group data-analysis project.

---

## Data

- **Source**: [USGS Earthquake Hazards Program](https://earthquake.usgs.gov/) — earthquake catalog exported as `query.csv`
- **Region**: Japan and surrounding areas (Honshu, Hokkaido, Kyushu, Shikoku, Okinawa, Kuril Islands, Korean Peninsula, etc.)
- **Magnitude range**: 4.5 ≤ M < 10
- **Timestamps**: originally UTC; converted to **JST (Asia/Tokyo)** for all temporal analysis
- **Required columns**: `time`, `latitude`, `longitude`, `mag`

Place `query.csv` in the same directory as the notebook before running.

---

## Environment

| Package | Purpose |
|---|---|
| `pandas` | Data loading and manipulation |
| `numpy` | Numeric operations |
| `matplotlib` | Plotting |
| `cartopy` | Map rendering (coastlines, borders, projections) |

Install:

```bash
pip install pandas numpy matplotlib cartopy
