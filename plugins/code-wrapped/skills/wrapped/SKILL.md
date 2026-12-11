---
name: wrapped
description: Generate a Spotify-Wrapped-style "year in Claude Code" recap, with a shareable 1080×1080 slide (PNG + HTML) and stats, built entirely from the user's local Claude Code history and git commits. Use this whenever the user asks for their Claude Code stats, usage recap, year in review, "wrapped", how much they used Claude this year, their most used model, token counts, peak coding hours, or wants a slide or image to post their Claude usage on X, LinkedIn or elsewhere, even if they don't say "wrapped".
---

# Claude Code Wrapped

Builds a recap of the user's year with Claude Code and renders it as a slide they can post. All the counting happens in `scripts/wrapped.py`, so the numbers stay the same from run to run. Your job is to run it, check the result with the user, and adjust the slide if they ask.

## Run it

Run `scripts/wrapped.py` from this skill's folder with Python 3, passing `--out ~/Desktop/code-wrapped-<year>`.

Useful flags:
- `--year 2026`: defaults to the current year.
- `--label personal`: adds "personal projects" to the slide. Offer it when the user says the stats cover personal or side projects.
- `--author "Other Name"`: extra git author names or emails to count. Use it when the user commits under more than one identity.
- `--no-git`: skips commit stats when the user doesn't want their repos scanned.
- `--no-png`: HTML only.
- `--data <folder>`: Claude Code's data folder, when it isn't in the default place (for example a folder the user connected in Cowork).

The script writes `stats.json`, `slide.html` and, when Chrome, Chromium, Edge or Brave is installed, `slide.png`. Open the PNG for the user. Look at the PNG yourself before showing it, to catch clipped text.

## Where each number comes from

Explain this when the user asks, or when a number looks surprising. Being honest about sources matters more than a bigger number, because people post these publicly.

| Stat | Source | Caveat |
|---|---|---|
| Prompts, active days, streaks, hours, weekdays, projects, replies | Claude Code's prompt history (`history.jsonl`) | Covers the whole year. Prompt text is used only for counts. |
| Models, most used model | Session transcripts | Transcripts are deleted after about 30 days, so this reflects recent use. |
| Recorded tokens | Session transcripts | Only the last ~30 days. Never present it as a yearly total. |
| Commits, lines, tokens of code shipped | `git log` in repos where Claude Code was used, filtered to commits with a co-author trailer naming Claude | Counts what was committed, not what the model processed. Lockfiles and generated files are excluded. Tokens are approximate (characters ÷ 3.5). |

A full-year token total is not stored anywhere locally. If the user wants one, explain that and suggest their Claude usage page. If the user asks for an estimate, label it as one ("~1.5B est.") and say what it was extrapolated from. Don't put an unlabelled guess on a slide meant for posting.

Avoid energy, water and tree comparisons. No per-token figures are published, and public estimates vary 10× or more. Text comparisons hold up better: the slide compares code characters to *Harry Potter and the Philosopher's Stone* (~430K characters).

## Before the user shares it

1. Show the summary the script prints, then the PNG.
2. Point out anything that could identify their projects. The slide shows no repo names by default, but `stats.json` lists top projects and repos. Tell the user not to share that file publicly unless they've checked it.
3. Offer a short caption, for example: "My {year} in Claude Code: {prompts} prompts, {commits} commits with Claude. Peak hour: {hour}."

## Editing the slide

For text changes the user asks for (a different book reference, a title tweak, removing a tile), edit `slide.html` in the output folder and re-render it the way the script does: a headless Chromium-based browser with a 1080×1080 window, a device scale factor of 2, hidden scrollbars and a virtual time budget of 6000 ms, screenshotting the local `slide.html` into `slide.png`.

Keep the slide at 1080×1080 so it fits both X and LinkedIn. If a change makes a tile wrap past three lines, shorten the text rather than the font size.

## Where it runs

- **Claude Code, in the terminal or in the Code tab of the Claude desktop app:** run the script as above. Both use the same Claude Code data folder.
- **Cowork:** your work runs in a virtual machine that sees only the folders the user connects, so the default data folder and `~/Desktop` aren't the user's. Ask the user to connect Claude Code's data folder (a hidden folder in their home folder), pass it with `--data`, and pass a connected folder as `--out` so they can open the result. If the project paths from the prompt history don't exist there, the script skips commit stats; tell the user that running it in Claude Code adds them.
- **A chat that can't see the user's files:** say the recap runs in Claude Code or Cowork, because it reads files on the user's computer. Don't ask them to paste or share their prompt history.

## If something is missing

- **No `history.jsonl` or no prompts for the year:** say so plainly. The user may be on a different machine, or keep their Claude Code data in a non-default folder.
- **No commits with Claude:** the slide falls back to non-git tiles automatically. Mention that commit stats need the co-author trailer naming Claude that Claude Code adds to commits by default.
- **No browser for the PNG:** give the user the `slide.html` path to open and screenshot.
