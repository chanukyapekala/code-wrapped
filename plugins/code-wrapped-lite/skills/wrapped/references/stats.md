# Stat definitions

Compute every stat exactly as defined here. Results should match the full `code-wrapped` plugin, so two people's slides mean the same thing.

The data folder is Claude Code's local data folder in the user's home directory, unless the user has told you their Claude Code data lives in another folder. Read files line by line and skip lines that aren't valid JSON. Use local time for all dates and hours.

Read only the files named here, and nothing else. None of the stats need any other file.

## Contents
1. Prompt stats (history.jsonl)
2. Model and token stats (transcripts)
3. Git stats
4. Persona
5. stats.json shape

## 1. Prompt stats: `history.jsonl` in the data folder

Each line is one prompt the user typed: `{"display": str, "timestamp": int (ms since epoch), "project": str (absolute path), "pastedContents": {...}}`. Ignore `pastedContents`: no stat uses it.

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

### Session transcripts: `projects/**/*.jsonl` in the data folder (recursive)

Use lines where `type == "assistant"` and the `message` object has a `model` field that isn't `"<synthetic>"`. Keep lines whose ISO `timestamp` starts with the target year. Deduplicate on the `id` field inside `message`, falling back to the line's `uuid`, because one response is often written across several lines.

- **Model messages:** count per pretty model name (see below).
- **Recorded tokens:** sum `input_tokens`, `output_tokens`, `cache_read_input_tokens` and `cache_creation_input_tokens` from the `usage` object inside `message`. Keep output separately. Record the first and last dates seen as `recorded_from` and `recorded_to`.

### Results

- `models`: sorted model names seen in the transcripts.
- `top_model`: the model with the most transcript messages, or null if there are none.

### Pretty model names

Remove any `[...]` suffix, then match `claude-(?:3-5-|3-7-)?([a-z]+)-?([\d-]*)`. Capitalize the family. Split the version on `-`, drop parts with four or more characters (date stamps), and join the rest with `.`.

- `claude-opus-4-5-20251101` → Opus 4.5
- `claude-haiku-4-5-20251001` → Haiku 4.5
- `claude-opus-5[1m]` → Opus 5

## 3. Git stats

Skip this section if git isn't installed or the user declined.

1. **Find repos.** For each distinct `project` path from this year's history that still exists, ask git for the top-level folder of the repository it belongs to, and skip paths that aren't in one. Deduplicate the results.
2. **Find the author.** For each repo, the author set is the name and email git uses for new commits in that repo, plus any extra identities the user gives. Filter the log with one author filter per identity, with regex special characters escaped; git keeps commits that match any of them.
3. **Read the log.** For each repo, read the log across all branches, without merge commits, for commits dated from January 1 of the target year up to but not including January 1 of the next year. For each commit, get its short date, subject, full raw message and its patch with zero lines of context, as plain text (no color, no external diff tool). Separate commits and fields with control characters that can't appear in commit text, so each record splits cleanly into date, subject, body and diff. Count every record towards `commits`.
4. **Keep Claude commits.** A commit is a Claude commit if its body has a co-author trailer naming Claude (match case-insensitively). For those:
   - Add to `claude_commits`, plus per-repo and per-month counts.
   - Walk the diff. A `+++ b/<path>` line sets the current file (`+++ /dev/null` means none). Skip `--- ` lines. If the current file is not generated, count each `+` line in `lines_added`, add its length minus 1 to `code_chars`, and count each `-` line in `lines_removed`.
5. **Skip generated files.** A path is generated if it matches:
   `-lock[.]json$|-lock[.]yaml$|[.]lock$|go[.]sum$|[.]pbxproj$|[.]min[.]js$|[.]min[.]css$|[.]svg$|[.]ipynb$|[.]csv$|[.]tsv$|[.]map$|[.]snap$|/dist/|/build/|/vendor/`
6. **Tokens:** `code_tokens = round(code_chars / 3.5)`.

## 4. Persona

Check these in order and use the first that matches:

1. `night_share >= 40`, or `peak_hour >= 22`, or `peak_hour < 5` → **The Midnight Shipper**
2. `weekend_share >= 45` → **The Weekend Warrior**
3. `5 <= peak_hour < 10` → **The Dawn Deployer**
4. `10 <= peak_hour < 18` → **The 9-to-5 Pair Programmer**
5. Otherwise → **The Evening Builder**

## 5. stats.json shape

Write one JSON object with four keys, in this order:

- `year`: the target year, as a number.
- `prompts`: an object with `prompts`, `active_days`, `streak_days`, `streak_start`, `busiest_day`, `busiest_day_prompts`, `hours`, `weekdays`, `months`, `peak_hour`, `night_share`, `weekend_share`, `top_weekday`, `top_month`, `top_month_prompts`, `projects`, `top_projects`, `words_typed`, `please`, `thanks`, `questions`, `top_reply`, `top_reply_count` and `persona`. Counts are numbers, dates and names are strings, and `hours`, `weekdays`, `months` and `top_projects` are lists.
- `models`: an object with `models` (a list), `top_model` (null when there are none), `model_messages` (an object of counts per model), `recorded_tokens`, `recorded_output_tokens`, `recorded_from` and `recorded_to`.
- `git`: null when git didn't run.

When git ran, `git` holds `repos_scanned`, `commits`, `claude_commits`, `lines_added`, `lines_removed`, `code_chars`, `code_tokens`, `claude_commits_by_month` (a list of 12 counts, January first) and `claude_commits_by_repo` (top 5 as `[[repo, count], ...]`).
