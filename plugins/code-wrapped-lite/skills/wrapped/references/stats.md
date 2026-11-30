# Stat definitions

Compute every stat exactly as defined here. Results should match the full `code-wrapped` plugin, so two people's slides mean the same thing.

`CLAUDE_DIR` is `$CLAUDE_CONFIG_DIR` if set, otherwise `~/.claude`. Read files line by line and skip lines that aren't valid JSON. Use local time for all dates and hours.

## Contents
1. Prompt stats (history.jsonl)
2. Model and token stats (transcripts, ~/.claude.json)
3. Git stats
4. Persona
5. stats.json shape

## 1. Prompt stats: `CLAUDE_DIR/history.jsonl`

Each line is one prompt the user typed: `{"display": str, "timestamp": int (ms since epoch), "project": str (absolute path), "pastedContents": {...}}`.

Trim whitespace from `display` first. Every check below uses the trimmed text. Keep rows whose local date falls in the target year. Then:

| Stat | Definition |
|---|---|
| `prompts` | Number of rows. |
| `active_days` | Distinct dates. |
| `streak_days`, `streak_start` | Longest run of consecutive active dates, and its first date. |
| `busiest_day`, `busiest_day_prompts` | Date with the most rows (earliest date wins ties). |
| `hours[24]`, `weekdays[7]`, `months[12]` | Row counts by hour, by weekday (Monday = 0), and by month. |
| `peak_hour` | Hour with the most rows (lowest hour wins ties). |
| `night_share` | Percentage of rows in hours 22, 23, 0, 1, 2, 3, 4, rounded to a whole number. |
| `weekend_share` | Percentage of rows on Saturday or Sunday, rounded. |
| `top_weekday`, `top_month`, `top_month_prompts` | Names (for example "Saturday", "April") and the top month's count. |
| `projects` | Distinct project folder names (last path segment). |
| `top_projects` | Top 5 as `[[name, count], ...]`. Goes in stats.json only, never on the slide. |

Text stats use only rows whose `display` doesn't start with `/` (slash commands are excluded):

| Stat | Definition |
|---|---|
| `words_typed` | Sum of whitespace-separated words. |
| `please` | Rows matching `\bplease\b` or `\bpls\b`, case-insensitive. |
| `thanks` | Rows matching `\b(thanks|thank you|thx|ty)\b`, case-insensitive. |
| `questions` | Rows whose trimmed text ends with `?`. |
| `top_reply`, `top_reply_count` | Lowercase each row and strip every character that isn't a letter, digit, whitespace or `'`. Keep rows with 1–3 words, trim them, and count. Skip results starting with "image". Take the most common. |

## 2. Model and token stats

### Session transcripts: `CLAUDE_DIR/projects/**/*.jsonl` (recursive)

Use lines where `type == "assistant"` and `message.model` exists and isn't `"<synthetic>"`. Keep lines whose ISO `timestamp` starts with the target year. Deduplicate on `message.id`, falling back to the line's `uuid`, because one response is often written across several lines.

- **Model messages:** count per pretty model name (see below).
- **Recorded tokens:** sum `input_tokens`, `output_tokens`, `cache_read_input_tokens` and `cache_creation_input_tokens` from `message.usage`. Keep output separately. Record the first and last dates seen as `recorded_from` and `recorded_to`.

### `~/.claude.json` (current year only)

`projects[<path>].lastModelUsage` maps model IDs to `{inputTokens, outputTokens, ...}` for that project's **most recent session**, with no date. Use it only when the target year is the current year, and only for projects that appear in this year's history. Add input and output tokens per pretty model name. For a past year, ignore it completely, or older recaps would show this year's models.

Also copy these lifetime counters if present: `numStartups`, `promptQueueUseCount`, `btwUseCount`, `firstStartTime`. They're all-time totals, so say so wherever they appear.

### Results

- `models`: sorted union of model names from transcripts and the snapshot (snapshot models only if they have tokens).
- `top_model`: the model with the most transcript messages. If there are none, the model with the most snapshot tokens. Otherwise null.

### Pretty model names

Remove any `[...]` suffix, then match `claude-(?:3-5-|3-7-)?([a-z]+)-?([\d-]*)`. Capitalize the family. Split the version on `-`, drop parts with four or more characters (date stamps), and join the rest with `.`.

- `claude-opus-4-5-20251101` → Opus 4.5
- `claude-haiku-4-5-20251001` → Haiku 4.5
- `claude-opus-5[1m]` → Opus 5

## 3. Git stats

Skip this section if git isn't installed or the user declined.

1. **Find repos.** For each distinct `project` path from this year's history that still exists, run `git -C <path> rev-parse --show-toplevel`. Deduplicate the results.
2. **Find the author.** For each repo, the author set is `git config user.name` and `git config user.email` in that repo, plus any extra identities the user gives. Pass each one as its own `--author=<regex-escaped value>` flag; git ORs them.
3. **Read the log.** Run:
   `git -C <repo> log --all --no-merges --since=<year>-01-01 --until=<year+1>-01-01 --date=short -p --unified=0 --no-color --no-ext-diff --format=%x1e%ad%x1f%s%x1f%B%x1f <author flags>`
   Split the output on `\x1e`. Each record splits on `\x1f` into date, subject, body and diff. Count every record towards `commits`.
4. **Keep Claude commits.** A commit is a Claude commit if its body contains `co-authored-by: claude` (case-insensitive). For those:
   - Add to `claude_commits`, plus per-repo and per-month counts.
   - Walk the diff. A `+++ b/<path>` line sets the current file (`+++ /dev/null` means none). Skip `--- ` lines. If the current file is not generated, count each `+` line in `lines_added`, add its length minus 1 to `code_chars`, and count each `-` line in `lines_removed`.
5. **Skip generated files.** A path is generated if it matches:
   `package-lock\.json|yarn\.lock|pnpm-lock\.yaml|Cargo\.lock|poetry\.lock|uv\.lock|go\.sum|\.pbxproj$|\.lock$|\.min\.(js|css)$|\.svg$|\.ipynb$|\.csv$|\.tsv$|\.map$|\.snap$|/dist/|/build/|/vendor/`
6. **Tokens:** `code_tokens = round(code_chars / 3.5)`.

## 4. Persona

Check these in order and use the first that matches:

1. `night_share >= 40`, or `peak_hour >= 22`, or `peak_hour < 5` → **The Midnight Shipper**
2. `weekend_share >= 45` → **The Weekend Warrior**
3. `5 <= peak_hour < 10` → **The Dawn Deployer**
4. `10 <= peak_hour < 18` → **The 9-to-5 Pair Programmer**
5. Otherwise → **The Evening Builder**

## 5. stats.json shape

```json
{
  "year": 2026,
  "prompts": { "prompts": 0, "active_days": 0, "streak_days": 0, "streak_start": "", "busiest_day": "",
               "busiest_day_prompts": 0, "hours": [], "weekdays": [], "months": [], "peak_hour": 0,
               "night_share": 0, "weekend_share": 0, "top_weekday": "", "top_month": "", "top_month_prompts": 0,
               "projects": 0, "top_projects": [], "words_typed": 0, "please": 0, "thanks": 0,
               "questions": 0, "top_reply": "", "top_reply_count": 0, "persona": "" },
  "models": { "models": [], "top_model": null, "model_messages": {}, "recorded_tokens": 0,
              "recorded_output_tokens": 0, "recorded_from": "", "recorded_to": "", "lifetime_counters": {} },
  "git": null
}
```

When git ran, `git` holds `repos_scanned`, `commits`, `claude_commits`, `lines_added`, `lines_removed`, `code_chars`, `code_tokens`, `claude_commits_by_month` (a list of 12 counts, January first) and `claude_commits_by_repo` (top 5 as `[[repo, count], ...]`).
