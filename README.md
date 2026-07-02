# Daily Torah Learning — public site

Static site served by GitHub Pages: **https://orrobin.github.io/daily-torah-learning/**

- `index.html` — the read-only page (English/Hebrew toggle, RTL, browser read-aloud).
- `data/en.json`, `data/he.json` — the day's summaries, generated once per day by the
  AI worker and copied here. The page just reads these files; **no server or AI runs
  for visitors**, so the site is safe to share widely and costs nothing per view.

## Refreshing the day's content

On the machine that runs the AI worker (which generates + stores the summaries):

```bash
cd site
python refresh.py
```

This copies the newest stored summaries into `data/` and pushes; GitHub Pages
updates in about a minute.
