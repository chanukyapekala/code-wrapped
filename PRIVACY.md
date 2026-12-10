# Privacy

Applies to both editions of code-wrapped: `code-wrapped` and `code-wrapped-lite`.

**In short:** everything runs on your machine. The plugin reads some local files to count things, saves the results next to you, and sends nothing to the plugin's author or any other service.

## What it reads

| Data | Why | Kept? |
|---|---|---|
| Claude Code prompt history (`~/.claude/history.jsonl`) | To count prompts, active days, hours, streaks and projects | Only counts, plus your most common reply of 1–3 words (for example "yes"). Prompt text is never saved. Pasted content is ignored. |
| Claude Code session logs (`~/.claude/projects/`) | To find which models you used and recent token counts | Only model names and token totals |
| Git history of repos you used Claude Code in | To count commits co-authored with Claude and the lines they changed | Only counts |
| Your git author name and email (from each repo's git settings) | To filter git history to your own commits | Never saved or shown |

It never opens Claude Code's settings, account or credential files, or any other file that holds keys.

## What it saves

Everything is written to a folder you choose, on your machine:

- `stats.json`: counts, plus project and repo folder names. Check it before sharing.
- `slide.png` / `slide.html`: aggregate numbers only. No names, emails, file paths or prompts.

Nothing is sent to the plugin's author. There's no analytics or telemetry, and no account is needed.

## Network

- The slide uses fonts already on your computer and loads nothing from the internet. Neither edition makes network requests.
- **Lite edition:** Claude runs the analysis in your Claude Code session, so the script's output (aggregate stats) becomes part of that conversation like any other command output, under your existing Claude Code terms. The instructions keep raw prompts and credentials out of it.

## Deleting your data

Delete the output folder. The plugin keeps no other copies.

## Contact

Open an issue at https://github.com/chanukyapekala/code-wrapped/issues.
