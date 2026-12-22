// Owner: Jiajun Li. Q3 - day/night, weekday, map.

# Q3 · Day, night and weekday
layout: section
- Do earthquakes prefer a time of day or a day of the week? (We expected: no.)

# Night has 11% more recorded earthquakes than day (8,826 vs 7,961)
chart: q3_day_night_M45.png
- Finding: Night (18-06 JST) has 8,826 recorded earthquakes, day has 7,961 - about 11% more at night. Excluding 2011 the gap is still 9%.
- Evidence: bar chart of all M>=4.5 events, 2000-2025, Japan time.
- Limit: this is the count of *recorded* earthquakes, not of earthquakes that happened. See next slide.
notes: We expected no difference. There is one - so we did not stop here, we asked why.

# At M>=5.5 the gap vanishes (559 vs 536): consistent with a detection effect, not a night preference
chart: q3_day_night_M55.png
- Finding: the night surplus comes only from the smallest magnitudes (4.5-5.4). Strong earthquakes are equal day and night.
- Evidence: the same chart with M>=5.5 only.
- Limit: this pattern matches the known "detection effect" (daytime human noise hides small quakes), but we have no noise data - we cannot prove the cause. Correlation, not causation.
notes: Key slide. Only small quakes show the gap; strong ones do not. That is what a detection effect looks like: daytime noise hides small events. We say 'consistent with', not 'caused by'.

# No weekly rhythm: 1,721 (Fri) to 2,020 (Wed) earthquakes per weekday, excluding 2011
chart: q3_weekday_no2011.png
- Finding: all seven weekdays are within about 16% of each other, with no weekly pattern.
- Evidence: bar chart by weekday (JST), 2011 excluded because the Tohoku aftershocks fall on a few specific days.
- Limit: earthquakes come in clusters (aftershocks), so day-to-day counts are not independent and we did no statistical test.
notes: Without 2011 the spread is 16%; counts are not independent because of aftershock clusters, so no test.

# Same places every season: the Tohoku offshore box holds 29-32% of each season's quakes (excl. 2011)
chart: map_by_season.png
- Finding: every season traces the same lines - the Japan Trench off Tohoku, the Kuril and Ryukyu arcs. Season changes the count, not the place.
- Evidence: 2x2 scatter maps of longitude/latitude, colour = magnitude class.
- Limit: M>=4.5 only; "regions" are rough boxes. With 2011, spring's Tohoku share is 62% - one sequence, not a season effect.
notes: Season changes how many, not where. The lines are the Japan Trench, the Kuril arc and the Ryukyu arc.
