// Owner: Kosuke Matsuzaki. Data + cleaning. The cleaning table is generated from clean_data.py.

# Data: 16,792 earthquakes around Japan, 2000-2025, from USGS
- Source: USGS ComCat API (public domain), downloaded by the teacher
- Query box: latitude 24-46, longitude 122-150, magnitude >= 4.5, 2000-01-01 to 2025-12-31
- Size: 16,792 rows x 22 columns. One row = one earthquake
- Columns we use: time, latitude, longitude, depth, mag, place, type
- Not in the data: JMA shaking intensity (shindo). We use magnitude classes instead
notes: 1 minute. Show df.head() on screen if asked.

# Cleaning log: only 5 rows removed, but every step is recorded
table: cleaning
- Times converted from UTC to JST before any time question (2011: 3,754 events in UTC, 3,757 in JST)
notes: 1 minute. Point at the nuclear-explosion step and the UTC->JST step.
