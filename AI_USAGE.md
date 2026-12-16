# How we used AI

AI is allowed in this course **if declared**. Each member fills in their own section. Keep it honest: the graders want to see where AI was wrong and what we checked ourselves (Lecture 4, p.20 / p.28).

## Summary (goes on the last slide)
| | |
|---|---|
| **Tools** | Claude (Anthropic, via the Claude app) - *add yours: ChatGPT / Copilot / Gemini, version* |
| **Tasks** | code skeleton (`clean_data.py`, `visualize_data.py`), chart drafts, English/Japanese/Chinese translation of team messages, illustration prompts for slides |
| **One prompt** | "Inspect this USGS CSV: shape, dtypes, NaN per column, min/max, duplicates, event types, rows per year. Then write clean_data.py with a cleaning log and convert UTC to JST." (Huang Yi) |
| **AI was wrong** | First chart title said "no clear long-term trend" although post-2011 counts are visibly higher; we rewrote it to what the numbers show. *(each member adds one)* |
| **We checked** | row counts before/after every cleaning step; UTC->JST conversion on 5 rows by hand; every chart axis starts at 0; every title number re-computed with `value_counts()` |

---

## Huang Yi
- **Tool / version:** Claude (Fable 5.1), Dec 2026
- **What AI did:** wrote the first version of `clean_data.py`, `visualize_data.py`, `notebook.ipynb`, this file and `README.md` from my specification; translated team messages (EN/JA/ZH); will generate illustration prompts for the slides.
- **One real prompt:** "Inspect this USGS CSV: shape, dtypes, NaN per column, min/max, duplicates, event types, rows per year. Then write clean_data.py with a cleaning log (step / why / rows before -> after) and convert UTC to JST."
- **AI was wrong:** the first chart's footnote overlapped the x-axis label; AI's first version of the Q1 line-chart title said "no clear long-term trend" although the post-2011 level is visibly higher than before - I had it rewrite the title to say what the numbers show. *(add more as they happen)*
- **What I checked myself:** ran the notebook Restart -> Run All; counted rows after each step (16,792 -> 16,787); confirmed the 5 removed rows are `type == "nuclear explosion"`; checked 2011 count (3,757 in JST vs 3,754 in UTC - the difference is events near midnight UTC).

## Kosuke Matsuzaki
- **Tool / version:**
- **What AI did:**
- **One real prompt:**
- **AI was wrong:**
- **What I checked myself:**

## Jiajun Li
- **Tool / version:**
- **What AI did:**
- **One real prompt:**
- **AI was wrong:**
- **What I checked myself:**
