---
name: wrapped
description: Generate a Spotify-Wrapped-style "year in Claude Code" recap, with a shareable 1080×1080 slide (PNG + HTML) and stats, built entirely from the user's local Claude Code history and git commits. Use this whenever the user asks for their Claude Code stats, usage recap, year in review, "wrapped", how much they used Claude this year, their most used model, token counts, peak coding hours, or wants a slide or image to post their Claude usage on X, LinkedIn or elsewhere, even if they don't say "wrapped".
---

# Claude Code Wrapped

Builds a recap of the user's year with Claude Code and renders it as a slide they can post. All the counting happens in `scripts/wrapped.py`, so the numbers stay the same from run to run. Your job is to run it, check the result with the user, and adjust the slide if they ask.

## Run it

```bash
python3 "${CLAUDE_PLUGIN_ROOT:-<skill-dir>/../..}/skills/wrapped/scripts/wrapped.py" --out ~/Desktop/code-wrapped-<year>
```

Useful flags:
- `--year 2026`: defaults to the current year.
- `--label personal`: adds "personal projects" to the slide. Offer it when the user says the stats cover personal or side projects.
- `--author "Other Name"`: extra git author names or emails to count. Use it when the user commits under more than one identity.
- `--no-git`: skips commit stats when the user doesn't want their repos scanned.
- `--no-png`: HTML only.

The script writes `stats.json`, `slide.html` and, when Chrome, Chromium, Edge or Brave is installed, `slide.png`. On macOS, open the PNG with `open`. Look at the PNG yourself before showing it, to catch clipped text.

## Where each number comes from

Explain this when the user asks, or when a number looks surprising. Being honest about sources matters more than a bigger number, because people post these publicly.

| Stat | Source | Caveat |
|---|---|---|
| Prompts, active days, streaks, hours, weekdays, projects, replies | `~/.claude/history.jsonl` | Covers the whole year. Prompt text is used only for counts. |
| Models, most used model | Session transcripts plus each project's last session in `~/.claude.json` | Transcripts are deleted after about 30 days, so this reflects recent use. |
| Recorded tokens | Session transcripts | Only the last ~30 days. Never present it as a yearly total. |
| Commits, lines, tokens of code shipped | `git log` in repos where Claude Code was used, filtered to commits with a `Co-Authored-By: Claude` trailer | Counts what was committed, not what the model processed. Lockfiles and generated files are excluded. Tokens are approximate (characters ÷ 3.5). |

A full-year token total is not stored anywhere locally. If the user wants one, explain that and suggest the Anthropic Console usage page (for API keys) or the account's usage settings. If the user asks for an estimate, label it as one ("~1.5B est.") and say what it was extrapolated from. Don't put an unlabelled guess on a slide meant for posting.

Avoid energy, water and tree comparisons. No per-token figures are published, and public estimates vary 10× or more. Text comparisons hold up better: the slide compares code characters to *Harry Potter and the Philosopher's Stone* (~430K characters).

## Before the user shares it

1. Show the summary the script prints, then the PNG.
2. Point out anything that could identify private work. The slide shows no repo names by default, but `stats.json` lists top projects and repos. Tell the user not to share that file publicly unless they've checked it.
3. Offer a short caption, for example: "My {year} in Claude Code: {prompts} prompts, {commits} commits with Claude. Peak hour: {hour}."

## Editing the slide

For text changes the user asks for (a different book reference, a title tweak, removing a tile), edit `slide.html` in the output folder and re-render with the same headless Chrome command the script uses:

```bash
"<chrome>" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 \
  --window-size=1080,1080 --virtual-time-budget=6000 --screenshot=<out>/slide.png file://<out>/slide.html
```

Keep the slide at 1080×1080 so it fits both X and LinkedIn. If a change makes a tile wrap past three lines, shorten the text rather than the font size.

## If something is missing

- **No `history.jsonl` or no prompts for the year:** say so plainly. The user may be on a different machine, or using a custom `CLAUDE_CONFIG_DIR`. The script respects that variable.
- **No commits with Claude:** the slide falls back to non-git tiles automatically. Mention that commit stats need the `Co-Authored-By: Claude` trailer Claude Code adds by default.
- **No browser for the PNG:** give the user the `slide.html` path to open and screenshot.
