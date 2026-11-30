#!/usr/bin/env python3
"""Claude Code Wrapped: build a yearly recap slide from local Claude Code data.

Reads only local files and never sends data anywhere:
  ~/.claude/history.jsonl           every prompt you typed (time + project)
  ~/.claude/projects/**/*.jsonl     session transcripts (models, tokens; kept ~30 days)
  ~/.claude.json                    lifetime counters and per-project last-session model usage
  git log in each project you used Claude Code in   commits co-authored with Claude

Writes <out>/stats.json, <out>/slide.html and, when Chrome/Chromium is found, <out>/slide.png.
Prompt text is used only for counts. The output never contains full prompts.
"""
import argparse, collections as C, datetime as D, glob, html, json, os, re, shutil, subprocess, sys

HOME = os.path.expanduser("~")
CLAUDE_DIR = os.environ.get("CLAUDE_CONFIG_DIR", os.path.join(HOME, ".claude"))
HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "..", "assets", "slide.html")

GENERATED = re.compile(r"(package-lock\.json|yarn\.lock|pnpm-lock\.yaml|Cargo\.lock|poetry\.lock|uv\.lock|go\.sum|"
                       r"\.pbxproj$|\.lock$|\.min\.(js|css)$|\.svg$|\.ipynb$|\.csv$|\.tsv$|\.map$|\.snap$|/dist/|/build/|/vendor/)")
CHARS_PER_TOKEN = 3.5
HP1_CHARS = 430_000  # Harry Potter and the Philosopher's Stone: ~77K words
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]


def load_jsonl(path):
    try:
        with open(path, encoding="utf-8", errors="ignore") as f:
            for line in f:
                try:
                    yield json.loads(line)
                except ValueError:
                    continue
    except OSError:
        return


def pretty_model(mid):
    """claude-opus-4-5-20251101 -> Opus 4.5 ; claude-opus-5[1m] -> Opus 5"""
    m = re.match(r"claude-(?:3-5-|3-7-)?([a-z]+)-?([\d-]*)", mid.split("[")[0])
    if not m:
        return mid
    fam, ver = m.group(1).capitalize(), m.group(2)
    parts = [p for p in ver.split("-") if p and len(p) < 4]  # drop date suffix
    return f"{fam} {'.'.join(parts)}".strip()


def human(n):
    for div, suf in ((1e9, "B"), (1e6, "M"), (1e3, "K")):
        if n >= div:
            v = n / div
            return f"{v:.1f}{suf}" if v < 100 else f"{v:.0f}{suf}"
    return str(int(n))


def hour_label(h):
    return "12 AM" if h == 0 else f"{h} AM" if h < 12 else "12 PM" if h == 12 else f"{h-12} PM"


# ---------------------------------------------------------------- history
def prompt_stats(year):
    rows = []
    for r in load_jsonl(os.path.join(CLAUDE_DIR, "history.jsonl")):
        ts = r.get("timestamp")
        if not ts:
            continue
        t = D.datetime.fromtimestamp(ts / 1000)
        if t.year == year:
            rows.append((t, (r.get("display") or "").strip(), r.get("project") or ""))
    rows.sort()
    if not rows:
        return None, []
    s = {"prompts": len(rows)}
    days = sorted({t.date() for t, _, _ in rows})
    s["active_days"] = len(days)
    best, cur, bstart, start = 1, 1, days[0], days[0]
    for a, b in zip(days, days[1:]):
        cur, start = (cur + 1, start) if (b - a).days == 1 else (1, b)
        if cur > best:
            best, bstart = cur, start
    s["streak_days"], s["streak_start"] = best, str(bstart)
    by_day = C.Counter(t.date() for t, _, _ in rows)
    d, n = by_day.most_common(1)[0]
    s["busiest_day"], s["busiest_day_prompts"] = str(d), n
    hours = [0] * 24
    wd = [0] * 7
    months = [0] * 12
    for t, _, _ in rows:
        hours[t.hour] += 1; wd[t.weekday()] += 1; months[t.month - 1] += 1
    s["hours"], s["weekdays"], s["months"] = hours, wd, months
    s["peak_hour"] = max(range(24), key=lambda h: hours[h])
    s["night_share"] = round(100 * sum(hours[h] for h in (22, 23, 0, 1, 2, 3, 4)) / len(rows))
    s["weekend_share"] = round(100 * (wd[5] + wd[6]) / len(rows))
    s["top_weekday"] = WEEKDAYS[max(range(7), key=lambda i: wd[i])]
    s["top_month"] = MONTHS[max(range(12), key=lambda i: months[i])]
    s["top_month_prompts"] = max(months)
    projects = C.Counter(os.path.basename(p.rstrip("/")) for _, _, p in rows if p)
    s["projects"] = len(projects)
    s["top_projects"] = projects.most_common(5)
    text = [d for _, d, _ in rows if d and not d.startswith("/")]
    s["words_typed"] = sum(len(d.split()) for d in text)
    low = [d.lower() for d in text]
    s["please"] = sum(1 for d in low if re.search(r"\bplease\b|\bpls\b", d))
    s["thanks"] = sum(1 for d in low if re.search(r"\b(thanks|thank you|thx|ty)\b", d))
    s["questions"] = sum(1 for d in text if d.endswith("?"))
    # most-sent short reply: only 1-3 word prompts, normalized, so nothing personal leaks
    short = C.Counter(re.sub(r"[^\w\s']", "", d).strip() for d in low if 0 < len(d.split()) <= 3)
    short = [(k, v) for k, v in short.most_common(10) if k and not k.startswith("image")]
    s["top_reply"], s["top_reply_count"] = (short[0] if short else ("", 0))
    s["slash_commands"] = C.Counter(d.split()[0] for _, d, _ in rows if d.startswith("/") and " " not in d.split()[0][1:]).most_common(5)
    project_paths = sorted({p for _, _, p in rows if p})
    return s, project_paths


# ---------------------------------------------------------------- transcripts + config
def model_stats(year, project_paths):
    msgs, tokens, seen, first, last = C.Counter(), C.Counter(), set(), None, None
    for f in glob.glob(os.path.join(CLAUDE_DIR, "projects", "**", "*.jsonl"), recursive=True):
        for r in load_jsonl(f):
            m = r.get("message") or {}
            if r.get("type") != "assistant" or not isinstance(m, dict):
                continue
            mid = m.get("model")
            ts = r.get("timestamp") or ""
            if not mid or mid == "<synthetic>" or not ts.startswith(str(year)):
                continue
            key = m.get("id") or r.get("uuid")
            if key in seen:
                continue
            seen.add(key)
            msgs[pretty_model(mid)] += 1
            u = m.get("usage") or {}
            for k in ("input_tokens", "output_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"):
                tokens[k] += u.get(k) or 0
            first = min(first or ts, ts); last = max(last or ts, ts)
    snap = C.Counter()
    counters = {}
    try:
        with open(os.path.join(HOME, ".claude.json")) as f:
            cfg = json.load(f)
    except (OSError, ValueError):
        cfg = {}
    # lastModelUsage is undated (it is each project's most recent session), so trust it only for the current year
    active = set(project_paths) if year == D.date.today().year else set()
    for path, v in (cfg.get("projects") or {}).items():
        if path not in active:
            continue
        for mid, u in (v.get("lastModelUsage") or {}).items():
            snap[pretty_model(mid)] += (u.get("outputTokens") or 0) + (u.get("inputTokens") or 0)
    for k in ("numStartups", "promptQueueUseCount", "btwUseCount", "firstStartTime"):
        if k in cfg:
            counters[k] = cfg[k]
    models = sorted(set(msgs) | {k for k, v in snap.items() if v})
    if msgs:
        top = msgs.most_common(1)[0][0]
    elif snap:
        top = snap.most_common(1)[0][0]
    else:
        top = None
    return {
        "models": models, "top_model": top, "model_messages": dict(msgs),
        "recorded_tokens": sum(tokens.values()), "recorded_output_tokens": tokens["output_tokens"],
        "recorded_from": (first or "")[:10], "recorded_to": (last or "")[:10],
        "lifetime_counters": counters,
    }


# ---------------------------------------------------------------- git
def git(*args):
    try:
        return subprocess.run(["git", *args], capture_output=True, text=True, errors="ignore", timeout=120).stdout
    except (OSError, subprocess.SubprocessError):
        return ""


def git_stats(year, project_paths, extra_authors):
    if not shutil.which("git"):
        return None
    roots = set()
    for p in project_paths:
        if os.path.isdir(p):
            top = git("-C", p, "rev-parse", "--show-toplevel").strip()
            if top:
                roots.add(top)
    total = claude = add = rem = chars = 0
    by_repo, months, kinds = C.Counter(), [0] * 12, C.Counter()
    for root in sorted(roots):
        authors = set(extra_authors)
        for k in ("user.name", "user.email"):
            v = git("-C", root, "config", k).strip()
            if v:
                authors.add(v)
        if not authors:
            continue
        cmd = ["-C", root, "log", "--all", "--no-merges", f"--since={year}-01-01", f"--until={year + 1}-01-01",
               "--format=%x1e%ad%x1f%s%x1f%B%x1f", "--date=short", "-p", "--unified=0", "--no-color", "--no-ext-diff"]
        cmd += [f"--author={re.escape(a)}" for a in authors]
        for block in git(*cmd).split("\x1e")[1:]:
            parts = block.split("\x1f", 3)
            if len(parts) < 4:
                continue
            date, subj, body, diff = parts
            total += 1
            if "co-authored-by: claude" not in body.lower():
                continue
            claude += 1
            by_repo[os.path.basename(root)] += 1
            months[int(date[5:7]) - 1] += 1
            kinds[re.split(r"[(:!]", subj, maxsplit=1)[0].strip().lower()[:12]] += 1
            path = ""
            for line in diff.split("\n"):
                if line.startswith("+++ "):
                    path = line[6:] if line.startswith("+++ b/") else ""
                elif line.startswith("--- "):
                    continue
                elif path and not GENERATED.search(path):
                    if line.startswith("+"):
                        add += 1; chars += len(line) - 1
                    elif line.startswith("-"):
                        rem += 1
    if not roots:
        return None
    return {"repos_scanned": len(roots), "commits": total, "claude_commits": claude,
            "lines_added": add, "lines_removed": rem, "code_chars": chars,
            "code_tokens": round(chars / CHARS_PER_TOKEN), "claude_commits_by_month": months,
            "claude_commits_by_repo": by_repo.most_common(5), "commit_types": kinds.most_common(5)}


# ---------------------------------------------------------------- render
def persona(s):
    h = s["peak_hour"]
    if s["night_share"] >= 40 or h >= 22 or h < 5:
        return "The Midnight Shipper"
    if s["weekend_share"] >= 45:
        return "The Weekend Warrior"
    if 5 <= h < 10:
        return "The Dawn Deployer"
    if 10 <= h < 18:
        return "The 9-to-5 Pair Programmer"
    return "The Evening Builder"


def tile(label, value, desc, cls="", extra=""):
    return (f'<div class="t {cls}"><span class="k">{html.escape(label)}</span>'
            f'<span class="v">{value}</span>{extra}<span class="d">{desc}</span></div>')


def build_html(year, s, m, g, label):
    e = html.escape
    tiles = []
    if m["top_model"]:
        chips = f'<div class="chips"><span class="chip on">{len(m["models"])} model{"s" if len(m["models"]) != 1 else ""} this year</span></div>'
        tiles.append(tile("Most used model", e(m["top_model"]), e(" · ".join(m["models"])), "clay", chips))
    if g and g["code_tokens"]:
        copies = g["code_chars"] / HP1_CHARS
        book = (f"about {round(copies)} {'copy' if round(copies) == 1 else 'copies'} of" if copies >= 1.5
                else f"about {round(copies * 100)}% of")
        tiles.append(tile("Tokens of code shipped", f'<span class="c">~{human(g["code_tokens"])}</span> tokens',
                          f'{human(g["code_chars"])} characters. That’s {book} <i>Harry Potter and the Philosopher’s Stone</i>, written as code.'))
    elif m["recorded_tokens"]:
        tiles.append(tile("Tokens processed", f'<span class="c">{human(m["recorded_tokens"])}</span>',
                          f'Recorded {e(m["recorded_from"])} to {e(m["recorded_to"])}. Claude Code keeps detailed session logs for about 30 days.'))
    tiles.append(tile("Peak hour", f'<span class="c">{hour_label(s["peak_hour"])}</span>',
                      f'{s["night_share"]}% of prompts sent between 10 PM and 5 AM. Persona: {persona(s)}.'))
    if g and g["claude_commits"]:
        tiles.append(tile("Shipped together", f'<span class="c">+{g["lines_added"]:,}</span> lines',
                          f'−{g["lines_removed"]:,} removed. Busiest month: {s["top_month"]}, {s["top_month_prompts"]:,} prompts.'))
    else:
        bd = D.date.fromisoformat(s["busiest_day"])
        tiles.append(tile("Biggest day", f'<span class="c">{s["busiest_day_prompts"]}</span> prompts',
                          f'{bd.strftime("%A, %b")} {bd.day}. Busiest month: {s["top_month"]}.'))
    tiles.append(tile("Favorite day", e(s["top_weekday"]),
                      f'Weekends were {s["weekend_share"]}% of my year. Best streak: {s["streak_days"]} days in a row.'))
    if s["top_reply"]:
        sorry = " Sorry, Clawd." if s["please"] > 3 * max(s["thanks"], 1) else ""
        tiles.append(tile("Most-sent reply", f'<span class="c">“{e(s["top_reply"])}”</span> × {s["top_reply_count"]}',
                          f'“please” {s["please"]} times. “thanks” {s["thanks"]} times.{sorry}'))
    else:
        tiles.append(tile("Words typed", f'<span class="c">{s["words_typed"]:,}</span>',
                          f'{s["questions"]} questions asked along the way.'))
    tiles = tiles[:6]
    if len(tiles) % 2:
        tiles.append(tile("Questions asked", f'<span class="c">{s["questions"]:,}</span>', f'{s["words_typed"]:,} words typed in total.'))

    proj_label = f"{label} projects" if label else "projects"
    hero = [(f'{s["prompts"]:,}', "prompts"), (str(s["active_days"]), "active days"), (str(s["projects"]), proj_label)]
    hero.append((f'{g["claude_commits"]:,}', "commits w/ Claude") if g and g["claude_commits"]
                else (str(round(s["prompts"] / s["active_days"])), "prompts / day"))
    hero_html = "".join(f'<div><span class="n">{n}</span><span class="l">{e(l)}</span></div>' for n, l in hero)

    last = D.date.today() if D.date.today().year == year else D.date(year, 12, 31)
    flag = f" --{re.sub(r'[^a-z0-9]+', '-', label.lower()).strip('-')}-projects" if label else ""
    foot_scope = f"my {e(label)} projects, from local Claude Code data" if label else "from my local Claude Code data"
    with open(TEMPLATE, encoding="utf-8") as f:
        tpl = f.read()
    return (tpl.replace("{{YEAR}}", str(year)).replace("{{FLAG}}", e(flag)).replace("{{HERO}}", hero_html)
               .replace("{{TILES}}", "\n".join(tiles))
               .replace("{{FOOT}}", f"Jan 1 – {last.strftime('%b')} {last.day}, {year} · {foot_scope}"))


def find_chrome():
    cands = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
             "/Applications/Chromium.app/Contents/MacOS/Chromium",
             "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
             "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"]
    cands += [shutil.which(n) or "" for n in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "chrome")]
    return next((c for c in cands if c and os.path.exists(c)), None)


def render_png(html_path, png_path):
    chrome = find_chrome()
    if not chrome:
        return False
    subprocess.run([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                    "--window-size=1080,1080", "--virtual-time-budget=6000", f"--screenshot={png_path}",
                    "file://" + os.path.abspath(html_path)], capture_output=True, timeout=90)
    return os.path.exists(png_path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--year", type=int, default=D.date.today().year)
    ap.add_argument("--out", default=None, help="output directory (default ./code-wrapped-<year>)")
    ap.add_argument("--label", default="", help='optional scope label, e.g. "personal" -> "personal projects"')
    ap.add_argument("--author", action="append", default=[], help="extra git author name/email to count (repeatable)")
    ap.add_argument("--no-git", action="store_true", help="skip git commit stats")
    ap.add_argument("--no-png", action="store_true", help="skip PNG rendering")
    a = ap.parse_args()

    s, paths = prompt_stats(a.year)
    if not s:
        sys.exit(f"No Claude Code prompts found for {a.year} in {CLAUDE_DIR}/history.jsonl.")
    m = model_stats(a.year, paths)
    g = None if a.no_git else git_stats(a.year, paths, a.author)

    out = a.out or os.path.join(os.getcwd(), f"code-wrapped-{a.year}")
    os.makedirs(out, exist_ok=True)
    json.dump({"year": a.year, "prompts": s, "models": m, "git": g}, open(os.path.join(out, "stats.json"), "w"), indent=2, default=str)
    html_path = os.path.join(out, "slide.html")
    open(html_path, "w", encoding="utf-8").write(build_html(a.year, s, m, g, a.label))
    png = os.path.join(out, "slide.png")
    made_png = False if a.no_png else render_png(html_path, png)

    print(f"Claude Code Wrapped {a.year}")
    print(f"  prompts {s['prompts']:,} · active days {s['active_days']} · projects {s['projects']} · streak {s['streak_days']}d")
    print(f"  peak hour {hour_label(s['peak_hour'])} ({s['night_share']}% at night) · top day {s['top_weekday']} · persona {persona(s)}")
    print(f"  top model {m['top_model'] or 'unknown'} · models {', '.join(m['models']) or 'none recorded'}")
    if m["recorded_tokens"]:
        print(f"  recorded tokens {human(m['recorded_tokens'])} ({m['recorded_from']} to {m['recorded_to']}; only recent sessions are kept)")
    if g:
        print(f"  commits {g['commits']} ({g['claude_commits']} with Claude) · +{g['lines_added']:,}/−{g['lines_removed']:,} · ~{human(g['code_tokens'])} code tokens")
    print(f"  top reply “{s['top_reply']}” ×{s['top_reply_count']} · please {s['please']} · thanks {s['thanks']}")
    print(f"\nWrote {out}/stats.json and {html_path}")
    print(f"PNG: {png}" if made_png else "PNG: skipped (no Chrome/Chromium/Edge found). Open slide.html and screenshot it.")


if __name__ == "__main__":
    main()
