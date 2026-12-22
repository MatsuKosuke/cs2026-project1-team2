// Owner: Kosuke Matsuzaki. Q2 - season.
// Replace the TODO bullets. The chart: file names must exist in figures/.

# Q2 · Season
layout: section
- Does any season have more earthquakes, and is that stable from year to year?

# Spring has the most earthquakes overall: 5,589 of 16,787
chart: q2_counts_by_season.png
- Finding: Spring accounts for about 33.3% of all recorded earthquakes.
- Evidence: Spring has 5,589 events, more than any other season.
- Limit: The 2011 Tohoku earthquake and its aftershocks may influence the total.
notes: We first counted all earthquakes of magnitude 4.5 or greater from 2000 to 2025.

// # Spring also leads for M7+ earthquakes: 11 of 33 events
// chart: q2_counts_by_season_M7.png
// - Finding: Spring has the highest count even when we focus on M7+ earthquakes.
// - Evidence: Spring has 11 events, while the other seasons have 7 to 8 each.
// - Limit: There are only 33 events, so the seasonal comparison is sensitive to a few earthquakes.
// notes: We raised the magnitude threshold to 7.0 and kept all years.

# Without 2011 the seasons are close: 2,918 (spring) to 3,480 (autumn)
chart: q2_counts_by_season_no2011.png
- Finding: The large gap between spring and the other seasons becomes smaller.
- Evidence: With 2011 excluded, the seasonal counts range from about 2,900 to 3,480.
- Limit: Excluding 2011 also removes earthquakes unrelated to the Tohoku sequence.
notes: We returned to M4.5+ and excluded 2011 to see how much that year influenced the overall counts.

# The busiest season changes: autumn leads in 9 of 26 years, summer 7, spring 6, winter 4
chart: q2_season_share_by_year.png
- Finding: No single season has the highest share in every year.
- Evidence: Summer has the highest share in 2000, while winter leads in 2010.
- Limit: Yearly shares can be influenced by aftershock sequences.
notes: Each bar represents one year in JST. The segments show the percentage of earthquakes in each season.
