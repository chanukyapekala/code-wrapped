# Code Wrapped

Your year with Claude Code, Wrapped-style. Ask Claude for your wrapped and you get a 1080×1080 slide to post on X or LinkedIn, plus the stats behind it.

It's a fun, summarized way to get to know how you actually use Claude Code: when you code, which models you lean on, and how much you ship together.

**Everything runs locally.** The plugin reads your Claude Code history and your git logs on your own machine. Nothing is uploaded. Full prompt text never appears in the output.

## What's on the slide

- Prompts, active days, projects, and commits co-authored with Claude
- Most used model and every model you used
- Tokens of code shipped, compared to *Harry Potter and the Philosopher's Stone*
- Peak coding hour and a persona (The Midnight Shipper, The Weekend Warrior, ...)
- Lines added and removed, favorite day, best streak
- Your most-sent reply ("yes" × 233) and your please-to-thanks ratio

## Two editions

| Plugin | What it ships | Best for |
|---|---|---|
| `code-wrapped` | A fixed Python script and slide template | Identical numbers on every run |
| `code-wrapped-lite` | Markdown instructions only | Environments that only allow instruction-only plugins |

## Install

```
/plugin marketplace add chanukyapekala/code-wrapped
/plugin install code-wrapped@code-wrapped
# or the instructions-only edition:
/plugin install code-wrapped-lite@code-wrapped
```

Then ask: **"show me my Claude Code wrapped"** or run `/code-wrapped:wrapped`.

Or run the script directly, without Claude:

```bash
python3 plugins/code-wrapped/skills/wrapped/scripts/wrapped.py --year 2026 --label personal --out ~/Desktop/wrapped
```

Requirements: Python 3.8+, git (optional, for commit stats), and Chrome, Chromium, Edge or Brave (optional, for the PNG).

## Where the numbers come from

| Stat | Source |
|---|---|
| Prompts, hours, days, streaks, projects | `~/.claude/history.jsonl` (full year) |
| Models, recorded tokens | Session transcripts in `~/.claude/projects/` (kept about 30 days) |
| Commits, lines, code tokens | `git log` of repos you used Claude Code in, commits with a `Co-Authored-By: Claude` trailer |

Claude Code doesn't keep a full-year token count locally, so the slide shows tokens of code you actually shipped, which can be verified. Check `stats.json` before sharing it, because it lists your top project names.

## Privacy

Everything runs locally and nothing is uploaded. See the [privacy policy](https://github.com/chanukyapekala/code-wrapped/blob/main/PRIVACY.md) for exactly what's read and saved.

Unofficial fan project. Not affiliated with Anthropic.

## License

MIT
