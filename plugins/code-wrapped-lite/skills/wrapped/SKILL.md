---
name: wrapped
description: Generate a Spotify-Wrapped-style "year in Claude Code" recap, with stats and a shareable 1080×1080 slide (PNG or HTML), built entirely from the user's local Claude Code history and git commits. Use this whenever the user asks for their Claude Code stats, usage recap, year in review, "wrapped", how much they used Claude this year, their most used model, token counts, peak coding hours, or wants an image to post their Claude usage on X, LinkedIn or elsewhere, even if they don't say "wrapped".
---

# Code Wrapped (lite)

Build a recap of the user's year with Claude Code and render it as one slide they can post. This plugin ships no code. You write a small, throwaway analysis script from the definitions in `references/stats.md`, run it, check the numbers with the user, then build the slide from `references/slide.md`.

People post these publicly, so accuracy and privacy matter more than impressive numbers. Follow the definitions exactly; that is what keeps one person's slide comparable to another's.

## Workflow

1. **Confirm scope.** Use the current year unless the user names one. Ask only if it's unclear whether to scan git repos. Commit stats are the best part, but some people don't want their repos read.
2. **Compute the stats.** Read `references/stats.md`, then write one Python 3 script (standard library only) in a temporary directory, never inside the user's repos. Run it and write the results to `stats.json` in the output folder (default `~/Desktop/code-wrapped-<year>/`).
3. **Show the summary.** Print the headline numbers in a few lines, plus the source of anything that might surprise the user (see "Honest numbers").
4. **Build the slide.** Read `references/slide.md`, write `slide.html` to the output folder, and render `slide.png` with headless Chrome, Chromium, Edge or Brave if one is installed. Look at the PNG yourself before showing it, and fix clipped or overflowing text once.
5. **Hand it over.** Give the PNG path, open it for the user, and offer a short caption: "My {year} in Claude Code: {prompts} prompts, {claude_commits} commits with Claude. Peak hour: {peak_hour}."

## Privacy rules

- Read local files only. Don't send any of this data anywhere.
- Read only the files listed in `references/stats.md`, and nothing else. No stat needs any other file.
- Prompt text is only for counting. Never print, quote or save prompts. The single exception is the most-sent reply, which is limited to prompts of one to three words, such as "yes".
- `stats.json` contains project and repo names, but the slide shows none. Tell the user to check `stats.json` before sharing it.
- If the user asks for a scope label such as "personal", add it as described in `references/slide.md` (for example "personal projects").

## Honest numbers

| Stat | Source | What to say |
|---|---|---|
| Prompts, days, hours, streaks, projects, replies | Claude Code's prompt history (`history.jsonl`) | Covers the whole year. |
| Models, most used model | Session transcripts | Transcripts are kept about 30 days, so this reflects recent use. |
| Recorded tokens | Session transcripts | Only the last ~30 days. Never present this as a yearly total. |
| Commits, lines, tokens of code shipped | `git log`, commits with a co-author trailer naming Claude | Counts what was committed, not what the model processed. Approximate (characters ÷ 3.5). |

A full-year token total isn't stored locally. If the user wants one, say so and point them to their Claude usage page. If they ask for an estimate, label it ("~1.5B est.") and say what it was based on.

Leave out energy, water and tree comparisons: no per-token figures are published and estimates vary 10× or more. The slide uses a text comparison instead (see `references/slide.md`).

## Where it runs

- **Claude Code, in the terminal or in the Code tab of the Claude desktop app:** follow the workflow above. Both use the same Claude Code data folder.
- **Cowork:** your work runs in a virtual machine that sees only the folders the user connects, so the default data folder and output folder aren't there. Ask the user to connect Claude Code's data folder (a hidden folder in their home folder) and use it from where it appears. Write the output to a connected folder so they can open it. If the project paths from the prompt history don't exist there, commit stats are skipped; tell the user that running the recap in Claude Code adds them.
- **A chat that can't see the user's files:** say the recap runs in Claude Code or Cowork, because it reads files on the user's computer. Don't ask them to paste or share their prompt history.

## When data is missing

- **No prompts for the year:** say so. The user may be on another machine, or keep their Claude Code data in a non-default folder. Ask them for the folder rather than searching for it.
- **No commits with Claude:** use the fallback tiles from `references/slide.md`, and mention that commit stats rely on the co-author trailer naming Claude that Claude Code adds to commits by default.
- **No browser for the PNG:** give the user the `slide.html` path to open and screenshot.
