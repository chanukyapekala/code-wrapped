# Slide spec

One 1080×1080 slide, dark, warm and typographic. The square fits both X and LinkedIn. Write it as a single self-contained `slide.html` with inline CSS and no scripts. The only external resource allowed is the Google Fonts stylesheet.

## Look

| Token | Value | Use |
|---|---|---|
| ink | `#141413` | Page background |
| ink-2 | `#262624` | Tile background |
| paper | `#F0EEE6` | Main text |
| muted | `#A8A49A` | Labels, descriptions, footer |
| line | `#3A3935` | Hairlines in the hero row |
| clay | `#D97757` | Accent: highlighted numbers, the model tile, the mark |
| clay-ink | `#1F1410` | Text on the clay tile |

Fonts (Google Fonts, always with fallbacks):
- **Serif:** Source Serif 4 (400, 600), for the title, big numbers and tile values. Fallback: Georgia, serif.
- **Sans:** DM Sans (400), for descriptions. Fallback: Helvetica, Arial, sans-serif.
- **Mono:** JetBrains Mono (400, 600), for the command line, uppercase labels and footer. Fallback: Menlo, monospace.

## Layout, top to bottom

The page is a fixed 1080×1080 box with padding of 54px top, 64px sides and 44px bottom. It's a vertical flex column with a 22px gap.

1. **Header row.** Left side:
   - A mono line at 20px in muted, with a clay `$`: `$ claude /wrapped --year {year}`. If there's a scope label, append ` --{label}-projects`, for example `--personal-projects`.
   - The title below it: serif 70px, line-height 1, letter-spacing −0.025em, on two lines. `My {year} in` in paper, then `Claude Code` in clay.

   Right side: a 150px-wide pixel **gift-box mark**: a clay box with a paper ribbon and bow, drawn as an inline SVG of rectangles with `shape-rendering="crispEdges"`. Draw your own simple box with a lid and ribbon. Don't draw Anthropic's Clawd mascot or any logo, because this plugin isn't affiliated with Anthropic.
2. **Hero row.** Four equal columns between 1px top and bottom hairlines, with 1px hairlines between the columns. Each column has a serif 54px number above a mono 15px uppercase label (letter-spacing 0.08em, muted):
   - prompts
   - active days
   - projects, or "{label} projects" when there's a scope label
   - commits w/ Claude, or prompts / day when there are no Claude commits
3. **Tile grid.** Two columns, three rows, 16px gap, filling the remaining height. Each tile has the ink-2 background, a 10px radius, 18px × 24px padding, and its content centred vertically. Inside each tile:
   - a mono 15px uppercase muted label
   - a serif 42px value (weight 600), where the important part is wrapped in clay
   - a sans 18px muted description of at most three lines
4. **Footer row.** Mono 15px muted, with text at both ends. Left: `Jan 1 – {Mon} {D}, {year} · from my local Claude Code data`, using today's date for the current year and Dec 31 otherwise. With a scope label: `· my {label} projects, from local Claude Code data`. Right: `Unofficial fan recap`.

## Tiles, in order

Use the first six that apply. If an odd number applies, add **Questions asked** (value `{questions}`, description `{words_typed} words typed in total.`).

1. **Most used model** (only if `top_model`). Give this tile the clay background and clay-ink text.
   - Value: `{top_model}`.
   - Below the value, a pill chip (mono 14px, clay-ink background, paper text) reading `{n} models this year` (singular for 1).
   - Description: the model list joined with ` · `.
2. **Tokens of code shipped** (if `code_tokens > 0`).
   - Value: `~{human(code_tokens)} tokens`.
   - Description: `{human(code_chars)} characters. That’s about {N} copies of <i>Harry Potter and the Philosopher’s Stone</i>, written as code.`
   - The book is about 430,000 characters. N = round(code_chars / 430000). If that ratio is below 1.5, write `about {pct}% of` instead.
   - **Otherwise, Tokens processed** (if recorded tokens > 0): value `{human(recorded_tokens)}`, description `Recorded {from} to {to}. Claude Code keeps detailed session logs for about 30 days.`
3. **Peak hour.** Value `{h AM/PM}` in clay. Description: `{night_share}% of prompts sent between 10 PM and 5 AM. Persona: {persona}.`
4. **Shipped together** (if `claude_commits > 0`). Value `+{lines_added:,} lines`, with the number in clay. Description: `−{lines_removed:,} removed. Busiest month: {top_month}, {top_month_prompts:,} prompts.`
   **Otherwise, Biggest day:** value `{busiest_day_prompts} prompts`, description `{Weekday, Mon D}. Busiest month: {top_month}.`
5. **Favorite day.** Value `{top_weekday}`. Description: `Weekends were {weekend_share}% of my year. Best streak: {streak_days} days in a row.`
6. **Most-sent reply** (if `top_reply`). Value `“{top_reply}” × {count}`, with the quoted reply in clay. Description: `“please” {please} times. “thanks” {thanks} times.` Add ` Sorry, Claude.` when please > 3 × max(thanks, 1).
   **Otherwise, Words typed:** value `{words_typed:,}`, description `{questions} questions asked along the way.`

`human(n)`: use B, M or K with one decimal below 100 and none at 100 or above (654K, 72.7M, 1.5B). HTML-escape every value that comes from data.

## Render

```bash
"<browser>" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 \
  --window-size=1080,1080 --virtual-time-budget=6000 \
  --screenshot=<out>/slide.png file://<out>/slide.html
```

Look for a browser at these macOS paths: `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome`, then Chromium, Microsoft Edge and Brave Browser in the same form. On other systems, look on `PATH` for `google-chrome`, `google-chrome-stable`, `chromium`, `chromium-browser`, `microsoft-edge` and `chrome`.

The output is 2160×2160. If text overflows a tile or the footer is cut off, shorten the description rather than shrinking the type, then render once more.
