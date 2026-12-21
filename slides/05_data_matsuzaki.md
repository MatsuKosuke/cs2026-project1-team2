// Owner: Data + cleaning. The cleaning table is generated from clean_data.py.

# Data: 16,792 events around Japan (2000–2025)
- Source: USGS ComCat API (public domain)
- Query box: latitude 24–46, longitude 122–150, magnitude >= 4.5, 2000-01-01 to 2025-12-31
- Size: 16,792 rows x 22 columns. One row = one event
- Columns we use: time, latitude, longitude, depth, mag, place, type
- Limit: JMA shaking intensity (shindo) is unavailable. This analysis uses magnitude
notes: 1 minute. Show df.head() on screen if asked.

# Cleaning removed 5 events, leaving 16,787 earthquakes
table: cleaning
- Removed 5 nuclear-explosion events
- Converted UTC to JST before analysing time patterns (2011: 3,754 events in UTC, 3,757 in JST)
notes: 1 minute. Point at the nuclear-explosion step and the UTC->JST step.