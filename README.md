# Team 2 - The Earthquake God's Daily Routine
CS Fundamentals (Tohoku University), Group Project 1. Presentation: Lecture 7, Wed 23 Dec 2026.

Members: **Huang Yi** (coordinator, Q1), **Kosuke Matsuzaki** (data keeper, Q2), **Jiajun Li** (story editor / map, Q3)

## Question
Do earthquakes around Japan follow a *schedule*? We check four time scales and finish with what that means for staying prepared.

| # | Question | Owner |
|---|----------|-------|
| Q1 | Does the number of earthquakes (M>=4.5) change from year to year? | Huang Yi |
| Q2 | Does any season have more earthquakes, and is that stable across years? | Kosuke Matsuzaki |
| Q3 | Do earthquakes happen more by day than by night (JST), or on certain weekdays? | Jiajun Li |

## Data
- Source: [USGS ComCat](https://earthquake.usgs.gov/fdsnws/event/1/) (public domain). Query: lat 24-46, lon 122-150, M>=4.5, 2000-01-01 to 2025-12-31.
- File: `data/query.csv` - 16,792 rows x 22 columns. **One row = one earthquake.** `data/download_data.py` re-downloads it.
- After cleaning: 16,787 earthquakes (5 nuclear-explosion events removed). Times converted from UTC to JST.
- Limits: magnitude only (no JMA shaking intensity); M>=4.5 only; 2011 contains the Tohoku earthquake and thousands of aftershocks.

## How to run
```bash
pip install -r requirements.txt
jupyter notebook notebook.ipynb     # Restart -> Run All
```
or `python clean_data.py` (prints the cleaning log) and `python visualize_data.py` (saves charts to `figures/`).

## Files
```
README.md            this file
AI_USAGE.md          how we used AI (tools, prompts, mistakes we caught)
CONTRIBUTIONS.md     who did what, and %
data/query.csv       the data; data/download_data.py re-downloads it
clean_data.py        load + clean + cleaning log + JST time features
visualize_data.py    chart helpers; one function per chart
notebook.ipynb       imports the .py files and puts everything together
figures/             PNG charts used in the slides
slides.pdf           the presentation (added before the deadline)
```

## How we work
- `main` is always runnable. Work on a branch (`q2-season`, `q3-daynight`, `slides`), open a Pull Request, another member merges.
- Chart rules: title = the message (with a number), labels with units, bars from 0, one highlight colour, same colour for the same group everywhere.
- Every chart function lives in `visualize_data.py` and saves a PNG into `figures/`.
