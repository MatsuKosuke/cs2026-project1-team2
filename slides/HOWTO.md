# How to add your slides (read me first) / スライドの作り方 / 投影片怎麼做

**You only touch two things: your `.md` file in `slides/` and your PNGs in `figures/`.**
Then run `python build_slides.py`. The whole deck (`slides.pptx` + `slides.pdf`) is rebuilt.

## English

### 1. Which file is mine?
| File | Owner |
|---|---|
| `00_opening_huang.md` | Huang Yi |
| `05_data_matsuzaki.md` | Matsuzaki (data + cleaning; the table is generated) |
| `10_q1_huang.md` | Huang Yi |
| `20_q2_matsuzaki.md` | Matsuzaki |
| `30_q3_jiajun.md` | Jiajun |
| `90_closing_jiajun_huang.md` | Jiajun (limits, conclusion) + Huang Yi (learned, contributions, AI) |

Files are read in name order; the numbers decide the slide order. Do not rename files.

### 2. The format (only 7 kinds of line)
```
# The title of the slide = your finding with a number      <- starts a new slide
layout: chart                                                 <- optional: title | section | chart | text | table
chart: q2_counts_by_season.png                                <- a file in figures/
image: god.png                                                <- optional decoration from assets/
- Finding: one sentence with a number
- Evidence: what the chart shows
- Limit: what the data cannot show
notes: what you will say (speaker notes, not shown on the slide)
// a comment - ignored
```
Rules: a slide with `chart:` shows the picture on the left and the bullets on the right.
Max ~6 bullets. Title under 95 characters. Write `Finding:`, `Evidence:`, `Limit:` - they are coloured automatically.
To add a slide: add another `# Title` block. To remove one: delete the block.

### 3. Build and check
```bash
python build_slides.py --check     # only checks your files, prints problems with file:line
python build_slides.py             # builds slides.pptx (+ slides.pdf if LibreOffice is installed)
```
If it says `ERROR [20_q2_matsuzaki.md:8] chart 'x.png' not found in figures/`, the file name is wrong or
you forgot to run `python visualize_data.py`. Fix and run again. WARNINGs do not stop the build.
No LibreOffice? Open `slides.pptx` in PowerPoint and *Save as PDF* -> `slides.pdf` (Huang Yi does this for the final version).

### 4. Commit
`git add slides/<your file>.md figures/<your png>` -> commit -> push your branch -> Pull Request.
Do **not** commit `slides.pptx` / `slides.pdf` in your PR; Huang Yi builds and commits the final ones on 22 Dec.

---

## 日本語

**触るのは2つだけ：`slides/` の自分の `.md` と `figures/` の自分の PNG。** その後 `python build_slides.py` を実行すると、スライド全体（`slides.pptx` と `slides.pdf`）が作り直されます。

- 自分のファイル：上の表を参照（松崎さん＝`05_data_matsuzaki.md` と `20_q2_matsuzaki.md`）。ファイル名は変えない。番号が順番です。
- 書式：`# タイトル` で新しいスライド。`chart: ファイル名.png`（figures/ 内）。`- Finding: …` `- Evidence: …` `- Limit: …` の箇条書き（最大6行）。`notes:` は発表メモ（スライドには出ません）。`//` はコメント。
- タイトルは「数字入りの結論」を英語で、95文字以内。
- 確認：`python build_slides.py --check` → 問題があれば `ファイル名:行番号` で表示されます。
- ビルド：`python build_slides.py`。`ERROR … chart 'x.png' not found` と出たら、ファイル名の間違いか `python visualize_data.py` の実行忘れです。
- コミットするのは自分の `.md` と PNG だけ。`slides.pptx` / `slides.pdf` は PR に含めないでください（最終版は Huang が 12/22 に作ります）。

---

## 中文

**你只碰兩樣東西：`slides/` 裡你自己的 `.md`，和 `figures/` 裡你自己的 PNG。** 然後執行 `python build_slides.py`，整份投影片（`slides.pptx` + `slides.pdf`）會重新生成。

- 你的檔案：看上面的表（Jiajun＝`30_q3_jiajun.md`，以及 `90_closing_jiajun_huang.md` 的 Limits/Conclusion 兩頁）。不要改檔名，數字決定順序。
- 格式：`# 標題` 開始一張新投影片。`chart: 檔名.png`（放在 figures/）。`- Finding: …` `- Evidence: …` `- Limit: …` 條列（最多 6 條）。`notes:` 是講稿備忘（不會顯示在投影片上）。`//` 是註解。
- 標題用英文寫「帶數字的結論」，95 字元以內。
- 檢查：`python build_slides.py --check` → 有問題會印出 `檔名:行號`。
- 產出：`python build_slides.py`。如果出現 `ERROR … chart 'x.png' not found`，就是檔名打錯或忘了跑 `python visualize_data.py`。
- 只 commit 你的 `.md` 和 PNG。`slides.pptx` / `slides.pdf` 不要放進 PR（最終版由 Huang 在 12/22 產出並 commit）。
