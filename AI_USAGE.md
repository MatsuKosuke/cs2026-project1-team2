# How we used AI

AI is allowed in this course **if declared**. Each member fills in their own section. Keep it honest: the graders want to see where AI was wrong and what we checked ourselves (Lecture 4, p.20 / p.28).

## Summary (goes on the last slide)
| | |
|---|---|
| **Tools** | Claude (Anthropic; Huang Yi), ChatGPT GPT-6 Luna (OpenAI; Matsuzaki), an AI coding assistant for the Q3 draft script (Jiajun) |
| **Tasks** | code skeleton (`clean_data.py`, `visualize_data.py`, `build_slides.py`), chart drafts, Q2 and Q3 chart functions, Git help, English/Japanese/Chinese translation of team messages |
| **One prompt** | "Inspect this USGS CSV: shape, dtypes, NaN per column, min/max, duplicates, event types, rows per year. Then write clean_data.py with a cleaning log and convert UTC to JST." (Huang Yi) |
| **AI was wrong** | Q1: first title said "no clear long-term trend" although post-2011 counts are visibly higher - rewritten. Q2: counting and plotting were fused in one function - separated. Q3: the draft script read the wrong file path (FileNotFoundError), re-did the cleaning and needed cartopy - rewritten inside the team framework. |
| **We checked** | row counts before/after every cleaning step; UTC->JST conversion on 5 rows by hand; every chart axis starts at 0; every title number re-computed with `value_counts()` |

---

## Huang Yi
- **Tool / version:** Claude (Fable 5.1), Dec 2026
- **What AI did:** wrote the first version of `clean_data.py`, `visualize_data.py`, `notebook.ipynb`, this file and `README.md` from my specification; translated team messages (EN/JA/ZH); wrote the first version of `build_slides.py` and ported Jiajun's Q3 draft into `visualize_data.py` from my specification.
- **One real prompt:** "Inspect this USGS CSV: shape, dtypes, NaN per column, min/max, duplicates, event types, rows per year. Then write clean_data.py with a cleaning log (step / why / rows before -> after) and convert UTC to JST."
- **AI was wrong:** the first chart's footnote overlapped the x-axis label; AI's first version of the Q1 line-chart title said "no clear long-term trend" although the post-2011 level is visibly higher than before - I had it rewrite the title to say what the numbers show.; the Q3 slide title it drafted stated a cause ("the sensors hear better at night") - changed to "consistent with a detection effect".
- **What I checked myself:** ran the notebook Restart -> Run All; counted rows after each step (16,792 -> 16,787); confirmed the 5 removed rows are `type == "nuclear explosion"`; checked 2011 count (3,757 in JST vs 3,754 in UTC - the difference is events near midnight UTC).

## Kosuke Matsuzaki
- **Tool / version:** ChatGPT (OpenAI), GPT-6 Luna, Dec 2026
- **What AI did:** Helped translate team messages and slides, assisted with coding, explained Git operations, and helped organize the workflow.
- **One real prompt:** '現在，添付のようにデータの可視化のためのコードを作成しています．この中に加える想定で，季節ごとの地震の回数を数える関数を，以下の書き始めに従って作ってみてください．関数以外に必要なものがあればそれも生成してほしいですが，私があとで修正できるよう，すべての部分に対して意味を教えてください．
def plot_counts_by_season(df, filename="q2_counts_by_season.png"):'
- **AI was wrong:** The initial code combined counting and plotting in one function. I noticed this when reviewing the code and asked AI to separate the two functions.
- **What I checked myself:** Error-free execution of `notebook.ipynb` with Restart → Run All; agreement between the total seasonal count (16,787) and the cleaned dataset size (16,792 minus 5 removed rows); exclusion of all 2011 records when requested; and bar chart y-axes starting at zero.

## Jiajun Li
- **Tool / version:** an AI coding assistant (ChatGPT; exact model version not recorded).
- **What AI did:** produced a first stand-alone Q3 script - day/night, weekday, hour, and a 2x2 season map with region boxes - plus a README for it. Both are kept in `docs/` (`jiajun_q3_draft.ipynb`, `jiajun_q3_draft_README.md`); the ideas from this draft are the basis of the Q3 functions in `visualize_data.py`.
- **One real prompt:** "Write a stand-alone Python script for the Q3 analysis: day/night, weekday, hour, and a 2x2 season map with region boxes; also write a README for it."
- **AI was wrong:** the draft expected `query.csv` next to the notebook rather than in `data/`, so it stopped with `FileNotFoundError` before producing charts; it also repeated the cleaning with its own rules and relied on `cartopy`, which is hard to install. The team noticed this in review on 21 Dec and rebuilt the same analysis inside the shared framework - a good example of why AI output needs to be run and checked before it is committed.
- **What I checked myself:** I ran the script, confirmed the input path should be `data/query.csv`, checked the produced charts and the Q3 day/night, weekday, hour, and season numbers against the shared framework, and reviewed the draft README before it was moved to `docs/`.
