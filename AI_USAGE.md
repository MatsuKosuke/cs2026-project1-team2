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
- **Tool / version:** ChatGPT (OpenAI), GPT-6 Luna, Dec 2026
- **What AI did:** Helped translate team messages and slides, assisted with coding, explained Git operations, and helped organize the workflow.
- **One real prompt:** '現在，添付のようにデータの可視化のためのコードを作成しています．この中に加える想定で，季節ごとの地震の回数を数える関数を，以下の書き始めに従って作ってみてください．関数以外に必要なものがあればそれも生成してほしいですが，私があとで修正できるよう，すべての部分に対して意味を教えてください．
def plot_counts_by_season(df, filename="q2_counts_by_season.png"):'
- **AI was wrong:** The initial code combined counting and plotting in one function. I noticed this when reviewing the code and asked AI to separate the two functions.
- **What I checked myself:** Error-free execution of `notebook.ipynb` with Restart → Run All; agreement between the total seasonal count (16,787) and the cleaned dataset size (16,792 minus 5 removed rows); exclusion of all 2011 records when requested; and bar chart y-axes starting at zero.

## Jiajun Li
- **Tool / version:**
- **What AI did:**
- **One real prompt:**
- **AI was wrong:**
- **What I checked myself:**
