# Code Wrapped (lite)

Your year with Claude Code, Wrapped-style. It's a fun, summarized way to get to know how you actually use Claude Code: when you code, which models you lean on, and how much you ship together.

This is the instructions-only edition of [code-wrapped](https://github.com/chanukyapekala/code-wrapped). It ships no code. Claude reads the stat definitions and slide spec in `skills/wrapped/references/`, writes a throwaway analysis script, and builds your slide. The full edition bundles a fixed script, so its numbers are identical on every run. This edition follows the same definitions, but small differences between runs are possible.

## Install

```
/plugin marketplace add chanukyapekala/code-wrapped
/plugin install code-wrapped-lite@code-wrapped
```

## Use

Ask Claude: **"show me my Claude Code wrapped"**, or run `/code-wrapped-lite:wrapped`.

## Privacy

See the [privacy policy](https://github.com/chanukyapekala/code-wrapped/blob/main/PRIVACY.md) for exactly what's read and saved.


Everything is read locally: `~/.claude/history.jsonl`, session transcripts and `git log`. It never opens settings, account or credential files. Nothing is uploaded, and prompts are only counted, never quoted. Check `stats.json` before sharing it, because it lists your project names.

Unofficial fan project. Not affiliated with Anthropic.
