# Interview Notes

Study notes for QA lead, SDET and performance-testing interviews: keywords to say, a 30-second answer, explanations,
questions with full answers, code that is compiled and tested, and draw.io diagrams.

**Read it:** <https://alladdinkumar.github.io/interview-notes/>

Every topic is a folder with a `notes.md` (edit this) and a `notes.pdf` (read this, it is made from the Markdown).

## Add your own notes

- **From any device:** open the site and choose **Add a note**. Pick a folder or type a new one. Each device needs a GitHub
  token pasted in once. The page explains how.
- **On this computer:** make a folder, put a `.md` file in it, then double-click `Build.bat`.
- New folders and notes appear on the site and get a PDF without any setup.
- **Pictures:** put the file beside the note and write `![what it shows](name.png)`.

## Work on it

| Command | What it does |
|---|---|
| `Build.bat` | Makes the pages and any PDF whose Markdown changed, then opens the site from `site/` |
| `python tools/lint.py` | Checks that every topic is complete |
| `python tools/check_code.py` | Compiles and runs every code file |
| `python tools/progress.py` | Refreshes the table in `PROGRESS.md` |
| `python tools/jd_topics.py <folder>` | Counts topics in saved job descriptions, publishing totals only |

The plan is in [PLAN.md](PLAN.md) and what is finished in [PROGRESS.md](PROGRESS.md).
Fonts in `web/fonts` are under the SIL Open Font License.
