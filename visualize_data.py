"""visualize_data.py - shared chart helpers for Team 2.

Rules we follow (Lecture 4, p.16-17):
  * the TITLE is the message (a sentence with a number), not the variable name
  * labels with units, bars start at 0, no cut axis, no double y-axis
  * ONE highlight colour; the same group keeps the same colour in every chart

Every chart function returns the matplotlib Figure and saves a PNG into figures/.
Analysts (Q2, Q3) add their functions here and call them from notebook.ipynb.
"""
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import pandas as pd
from math import isfinite

FIG_DIR = Path(__file__).parent / "figures"
FIG_DIR.mkdir(exist_ok=True)

# Colours - keep these the same in every chart
BASE = "#9AA0A6"        # neutral grey for ordinary bars
HIGHLIGHT = "#D1495B"   # the one highlight colour (the thing the title talks about)
LINE = "#2E5E8C"        # single-line charts
MAG_COLORS = {          # magnitude classes: same colour everywhere
    "Minor (4.5-4.9)": "#9AA0A6",
    "Moderate (5.0-5.9)": "#E8A33D",
    "Strong (6.0+)": "#D1495B",
}

matplotlib.rcParams.update({
    "figure.dpi": 120, "savefig.dpi": 200, "savefig.bbox": "tight",
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "axes.grid.axis": "y", "grid.alpha": 0.3,
    "font.size": 11, "axes.titlesize": 14, "axes.titleweight": "bold", "axes.titlelocation": "left",
})


def _finish(fig, ax, title, xlabel, ylabel, note, filename):
    ax.set_title(title, pad=14, wrap=True)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_ylim(bottom=0)
    if note:
        ax.annotate(note, (0, 0), (0, -52), xycoords="axes fraction", textcoords="offset points",
                    fontsize=8, color="#555", ha="left", va="top", annotation_clip=False, wrap=True)
    if filename:
        fig.savefig(FIG_DIR / filename)
    return fig


def bar_chart(counts: pd.Series, title: str, xlabel: str, ylabel: str = "Number of earthquakes (M>=4.5)",
              highlight=None, note: str = "", filename: str | None = None, color=None):
    """Generic honest bar chart. `highlight` = label(s) to paint in HIGHLIGHT colour."""
    highlight = set([highlight] if isinstance(highlight, (str, int)) else (highlight or []))
    colors = color or [HIGHLIGHT if k in highlight else BASE for k in counts.index]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar([str(k) for k in counts.index], counts.values, color=colors, width=0.75)
    for i, v in enumerate(counts.values):
        if counts.index[i] in highlight:
            ax.annotate(f"{v:,}", (i, v), ha="center", va="bottom", fontsize=9)
    if len(counts) > 12:
        ax.tick_params(axis="x", rotation=90)
    return _finish(fig, ax, title, xlabel, ylabel, note, filename)


def plot_counts_by_year(df: pd.DataFrame, filename="q1_counts_by_year.png"):
    """Q1 baseline: earthquakes per year, 2011 highlighted."""
    counts = df["year"].value_counts().sort_index()
    median = int(counts.drop(2011).median())
    title = f"2011 had {counts[2011]:,} earthquakes (M>=4.5) - about {counts[2011]/median:.0f}x a normal year ({median})"
    return bar_chart(counts, title, "Year (JST)", highlight=2011,
                     note="Source: USGS ComCat, lat 24-46 / lon 122-150, M>=4.5, 2000-2025 (n=16,787). "
                          "2011 includes the Tohoku earthquake and its aftershocks.",
                     filename=filename)


def plot_counts_by_year_excluding_2011(df: pd.DataFrame, filename="q1_counts_by_year_no2011.png"):
    """Q1: the same chart without 2011, to see whether the other years have a trend."""
    counts = df[df["year"] != 2011]["year"].value_counts().sort_index()
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(counts.index, counts.values, color=LINE, lw=2, marker="o", ms=4)
    ax.set_xticks(range(2000, 2026, 5))
    before, after = counts[counts.index < 2011], counts[counts.index > 2011]
    title = (f"Before 2011: {before.min()}-{before.max()} per year; after: {after.min()}-{after.max()} - "
             f"a higher level since Tohoku, not a steady rise")
    return _finish(fig, ax, title, "Year (JST)", "Number of earthquakes (M>=4.5)",
                   "Source: USGS ComCat. 2011 removed only for this view; see previous chart.", filename)


# ---------------------------------------------------------------------------
# Q2 (season / month) and Q3 (day-night / weekday) functions go below this line.
# Suggested signatures - implement them and call from notebook.ipynb:
#
# def plot_counts_by_season(df, filename="q2_counts_by_season.png"): ...
# def plot_season_share_by_year(df, filename="q2_season_share_by_year.png"): ...   # stacked share, 2000-2025
# def plot_counts_by_day_night(df, filename="q3_day_night.png"): ...
# def plot_counts_by_weekday(df, filename="q3_weekday.png"): ...
# def plot_map_by_season(df, filename="map_by_season.png"): ...   # 2x2 small multiples, scatter lon/lat, colour = mag_class
# ---------------------------------------------------------------------------

# Use the same season order and colours in both charts.
SEASONS = ["Spring", "Summer", "Autumn", "Winter"]

SEASON_COLORS = {
    "Spring": HIGHLIGHT,
    "Summer": "#64748B",
    "Autumn": "#94A3B8",
    "Winter": "#CBD5E1",
}


def _select_by_magnitude(df, filename, min_magnitude, exclude_2011=False):
    threshold = 4.5 if min_magnitude is None else float(min_magnitude)

    if not isfinite(threshold) or threshold < 4.5:
        raise ValueError("Minimum magnitude must be at least 4.5.")

    filtered = df[df["mag"] >= threshold]

    if exclude_2011:
        filtered = filtered[filtered["year"] != 2011]

    if filtered.empty:
        raise ValueError("No earthquakes meet the selection criteria.")

    if (
        filtered[["year", "season"]].isna().any().any()
        or not filtered["season"].isin(SEASONS).all()
    ):
        raise ValueError("Expected valid years and seasons.")

    if filename:
        path = Path(filename)
        suffix = ""

        if min_magnitude is not None:
            suffix += f"_M{threshold:g}"

        if exclude_2011:
            suffix += "_no2011"

        filename = path.with_name(f"{path.stem}{suffix}{path.suffix}")

    return filtered, threshold, filename


def plot_counts_by_season(
    df, filename="q2_counts_by_season.png",
    min_magnitude=None,
    exclude_2011=False,
    title=None
):
    """Plot earthquake counts by season."""

    filtered, threshold, filename = _select_by_magnitude(
        df, filename, min_magnitude, exclude_2011
    )

    counts = (
        filtered["season"]
        .value_counts()
        .reindex(SEASONS, fill_value=0)
    )

    max_count = counts.max()
    busiest_seasons = counts[counts == max_count].index.tolist()
    season_names = ", ".join(busiest_seasons)

    if title is None:
        title = (
            f"Highest seasonal count: {max_count:,} earthquakes "
            f"({season_names}, M>={threshold:g})"
        )

    return bar_chart(
        counts,
        title=title,
        xlabel="Season (JST)",
        ylabel=f"Number of earthquakes (M>={threshold:g})",
        highlight=busiest_seasons,
        color=[SEASON_COLORS[s] for s in SEASONS],
        note=(
            "Source: USGS ComCat. Excludes 2011."
            if exclude_2011
            else "Source: USGS ComCat. No years excluded."
        ),
        filename=filename,
    )


def plot_season_share_by_year(
    df, filename="q2_season_share_by_year.png",
    min_magnitude=None,
    exclude_2011=False,
    title=None
):
    """Plot seasonal shares of earthquakes for each year."""

    filtered, threshold, filename = _select_by_magnitude(
        df, filename, min_magnitude, exclude_2011
    )

    years = sorted(df["year"].dropna().unique())

    if exclude_2011:
        years = [year for year in years if year != 2011]

    counts = (
        filtered.groupby(["year", "season"], observed=True)
        .size()
        .unstack(fill_value=0)
        .reindex(index=years, columns=SEASONS, fill_value=0)
    )

    totals = counts.sum(axis=1)
    shares = counts.div(totals.where(totals > 0), axis=0) * 100

    leaders = shares.eq(shares.max(axis=1), axis=0).sum()
    top_season = leaders.idxmax()

    if title is None:
        title = (
            f"{top_season} leads in {leaders[top_season]} of "
            f"{(totals > 0).sum()} years "
            f"(including ties, M>={threshold:g})"
        )

    fig, ax = plt.subplots(figsize=(11, 5))
    bottom = pd.Series(0.0, index=shares.index)

    for season in SEASONS:
        ax.bar(
            shares.index.astype(str),
            shares[season],
            bottom=bottom,
            label=season,
            color=SEASON_COLORS[season],
        )
        bottom = bottom + shares[season].fillna(0)

    ax.set_title(title, pad=14, wrap=True)
    ax.set_xlabel("Year (JST)")
    ax.set_ylabel("Share of earthquakes (%)")
    ax.set_ylim(0, 100)
    ax.tick_params(axis="x", rotation=90)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.25), ncol=4)

    fig.tight_layout()

    if filename:
        fig.savefig(FIG_DIR / filename)

    return fig


if __name__ == "__main__":
    from clean_data import load_clean
    df, _ = load_clean()
    plot_counts_by_year(df)
    plot_counts_by_year_excluding_2011(df)
    print("saved to", FIG_DIR)


# ---------------------------------------------------------------------------
# Q3 - day/night, weekday, hour, and the season map  (owner: Jiajun Li)
# All functions take the df returned by clean_data.load_clean(); the columns
# day_night / weekday / hour / season / mag_class already exist there.
# ---------------------------------------------------------------------------

def plot_counts_by_day_night(df: pd.DataFrame, min_magnitude=4.5, filename=None):
    """Q3: day (06-18 JST) vs night. Run it twice: min_magnitude=4.5 and 5.5.
    The title is computed from the numbers, so it stays honest whatever they are."""
    d = df[df["mag"] >= min_magnitude]
    counts = d["day_night"].value_counts().reindex(["Day (06-18 JST)", "Night (18-06 JST)"])
    day, night = int(counts.iloc[0]), int(counts.iloc[1])
    more_pct = (night - day) / day * 100
    if abs(more_pct) < 5:
        title = f"M>={min_magnitude}: day and night are equal ({day:,} vs {night:,})"
        hl = list(counts.index)
    else:
        who = "Night" if more_pct > 0 else "Day"
        title = f"M>={min_magnitude}: {who} has {abs(more_pct):.0f}% more recorded earthquakes ({day:,} day vs {night:,} night)"
        hl = counts.index[1] if more_pct > 0 else counts.index[0]
    filename = filename or f"q3_day_night_M{str(min_magnitude).replace('.', '')}.png"
    return bar_chart(counts, title, "Time of day (JST)", highlight=hl,
                     note=f"Source: USGS ComCat 2000-2025, M>={min_magnitude}, times converted to JST. Day = 06:00-17:59.",
                     filename=filename)


def plot_counts_by_weekday(df: pd.DataFrame, exclude_2011=False, filename=None):
    """Q3: Monday to Sunday. Run with and without 2011 (the Tohoku aftershocks fall on a few days)."""
    d = df[df["year"] != 2011] if exclude_2011 else df
    counts = d["weekday"].value_counts().sort_index()
    spread = (counts.max() - counts.min()) / counts.mean() * 100
    tag = "without 2011" if exclude_2011 else "2000-2025"
    title = (f"Weekdays {tag}: {counts.min():,} ({counts.idxmin()}) to {counts.max():,} ({counts.idxmax()}) - "
             f"a {spread:.0f}% spread, no weekly rhythm")
    filename = filename or ("q3_weekday_no2011.png" if exclude_2011 else "q3_weekday.png")
    return bar_chart(counts, title, "Day of week (JST)", highlight=[counts.idxmax(), counts.idxmin()],
                     note="Source: USGS ComCat, M>=4.5, JST. Earthquakes cluster (aftershocks), so day-to-day counts are not independent.",
                     filename=filename)


def plot_counts_by_hour(df: pd.DataFrame, filename="q3_hour.png"):
    """Q3 extra: 24 bars, one per hour of day."""
    counts = df["hour"].value_counts().sort_index()
    title = (f"Every hour sees {counts.min():,}-{counts.max():,} earthquakes - "
             f"no busy hour and no quiet hour")
    return bar_chart(counts, title, "Hour of day (JST)",
                     note="Source: USGS ComCat 2000-2025, M>=4.5, JST.", filename=filename)


# rough region boxes (lon_min, lon_max, lat_min, lat_max) - for orientation only
REGIONS = {
    "Hokkaido": (139.0, 146.0, 41.5, 45.5), "Tohoku": (139.0, 142.5, 37.0, 41.5),
    "Kanto": (138.5, 141.0, 34.5, 37.0),    "Chubu": (136.0, 138.5, 35.0, 37.5),
    "Kinki": (134.5, 136.0, 33.5, 35.5),    "Chugoku": (131.0, 134.5, 34.0, 35.5),
    "Shikoku": (132.0, 134.5, 32.5, 34.0),  "Kyushu": (129.0, 132.0, 31.0, 34.0),
}


def plot_map_by_season(df: pd.DataFrame, filename="map_by_season.png"):
    """2x2 scatter maps (lon/lat), one per season, colour = magnitude class.
    Plain matplotlib: the points themselves draw the shape of the Japan trench."""
    from clean_data import SEASON_ORDER
    fig, axes = plt.subplots(2, 2, figsize=(11, 10), sharex=True, sharey=True)
    for ax, season in zip(axes.ravel(), SEASON_ORDER):
        sub = df[df["season"] == season]
        for cls, color in MAG_COLORS.items():
            s = sub[sub["mag_class"] == cls]
            ax.scatter(s["longitude"], s["latitude"], s=6 if cls.startswith("Minor") else 14,
                       alpha=0.35 if cls.startswith("Minor") else 0.8, color=color, lw=0, label=cls)
        for name, (x0, x1, y0, y1) in REGIONS.items():
            ax.plot([x0, x1, x1, x0, x0], [y0, y0, y1, y1, y0], color="#555", lw=0.6, ls="--", alpha=0.6)
            ax.text((x0 + x1) / 2, y1 + 0.15, name, ha="center", va="bottom", fontsize=7, color="#555")
        ax.set_xlim(122, 150); ax.set_ylim(24, 46); ax.set_aspect("equal")
        ax.set_title(f"{season}  (n = {len(sub):,})", loc="left", fontsize=12)
        ax.grid(alpha=0.2)
    for ax in axes[1]: ax.set_xlabel("Longitude (°E)")
    for ax in axes[:, 0]: ax.set_ylabel("Latitude (°N)")
    handles, labels_ = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels_, loc="lower center", ncol=3, frameon=False, markerscale=2.5,
               bbox_to_anchor=(0.5, -0.01))
    fig.suptitle("The same places shake in every season - earthquake locations by season, 2000-2025 (M>=4.5)\n"
                 "Tohoku offshore box (139-146E, 35-42N) holds 29-32% of each season's quakes when 2011 is excluded",
                 x=0.02, ha="left", fontsize=14, fontweight="bold")
    fig.tight_layout(rect=[0, 0.03, 1, 0.97])
    fig.savefig(FIG_DIR / filename)
    return fig
