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
