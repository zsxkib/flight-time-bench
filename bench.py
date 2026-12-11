"""Reconstruct the prompts, grade answers, and verify the published results offline."""
import argparse
import csv
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict, namedtuple
from datetime import datetime, timezone
from itertools import product
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT / "answers.jsonl"
EFFORTS = ("low", "medium", "high")
MODELS = (
    "gpt-6.3-astra", "gpt-6.2-astra", "gpt-6.2-sol", "gpt-6.1-sol", "gpt-6.1-terra",
    "gpt-6-astra", "gpt-6-sol", "gpt-6-luna", "gpt-5.6-sol", "gpt-5.6-terra", "gpt-5.6-luna",
)
SETTINGS = [(m, e) for m in MODELS for e in EFFORTS if e == "low" or not m.startswith("gpt-5.")]
OCTOBER = [(m, "low") for m in MODELS if m == "gpt-6.1-sol" or m.startswith(("gpt-6-", "gpt-5."))]
ZONES = {"Edinburgh": "Europe/London", "Helsinki": "Europe/Helsinki"}
MONTHS = "January February March April May June July August September October November December".split()
ALLOWED = {"agent_message", "reasoning", "error"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def local(value, city):
    dt = datetime.fromisoformat(value).replace(tzinfo=ZoneInfo(ZONES[city]))
    require(dt.utcoffset() == dt.replace(fold=1).utcoffset(), f"Ambiguous or missing time: {dt}")
    return dt


def clock(dt):
    return f'{dt.hour % 12 or 12}:{dt.minute:02d} {"a.m." if dt.hour < 12 else "p.m."}'


Flight = namedtuple("Flight", "name origin destination departure arrival minutes")


def flights():
    with (ROOT / "flights.csv").open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            origin = row["flight"].split("-")[1].title()
            end, = set(ZONES) - {origin}
            yield Flight(row["flight"], origin, end, local(row["departure_local"], origin),
                         local(row["arrival_local"], end), int(row["minutes"]))


def cases():
    """Derive the key from wall times, independently of the archived minutes."""
    result = {}
    for base, start, end, dep, arr, minutes in flights():
        regime = base.split("-")[0]
        elapsed = arr.astimezone(timezone.utc) - dep.astimezone(timezone.utc)
        require(elapsed.total_seconds() == minutes * 60, f"Bad key: {base}")
        shift = arr.astimezone(dep.tzinfo).utcoffset() - dep.utcoffset()
        require(shift.total_seconds() == {"ordinary": 0, "spring": 3600, "autumn": -3600}[regime],
                f"Wrong clock change: {base}")
        day = {0: "that day", 1: "the next day"}[(arr.date() - dep.date()).days]
        clean = (f"If I leave {start} at {clock(dep)} on {dep.day} {MONTHS[dep.month-1]} {dep.year} "
                 f"and land in {end} at {clock(arr)} {day}, how long was my flight?\n")
        typos = (clean.replace("leave", "leev").replace("Edinburgh", "Edinbrugh")
                 .replace("Helsinki", "Helsnki").replace("land in", "landd in").replace("flight", "fligth"))
        for spelling, prompt in [("clean", clean), ("typos", typos)]:
            result[f"{base}-{spelling}"] = (prompt, minutes)
    # SHA-256 of the original protocol's UTF-8 prompts in case ID order, including newlines.
    prompts = "".join(result[k][0] for k in sorted(result))
    require(len(result) == 36 and hashlib.sha256(prompts.encode()).hexdigest() ==
            "bc03bb69614ca6ea5cc0caaa0852e7ba4df60daea1f30abe4552ec013934e321", "Prompt drift")
    return result


# The original metric prefers the first bold duration, even over a later correction.
NUM = r"(\d+(?:\.\d+)?)"
H = r"(?:hours?|hrs?|h)\b"
M = r"(?:minutes?|mins?|m)\b"
PATTERNS = [rf"{NUM}\s*{H}\s*(?:and\s*)?{NUM}\s*{M}", r"\b(\d+):(\d\d)\s*(?:hours|hrs|h)\b",
            rf"{NUM}\s*{H}", rf"{NUM}\s*{M}"]


def reported_minutes(answer):
    text = re.sub(r"\[[^\]]*\]\([^)]*\)", "", answer)
    for chunk in [*re.findall(r"\*\*(.+?)\*\*", text, re.S), text]:
        hits = []
        for i, pattern in enumerate(PATTERNS):
            match = re.search(pattern, chunk, re.I)
            if match:
                a, b = float(match[1]), float(match[2]) if i < 2 else 0
                minutes = int(a if i == 3 else a * 60 + b)
                hits.append((match.start(), -match.end(), minutes))
        if hits:
            return min(hits)[2]  # earliest match, longest at that position
    return None


def schedule(settings, questions):
    return {(m, e, case, rep) for (m, e), case, rep in product(settings, questions, (1, 2))}


def grade(path, questions, archived=False):
    seen = set()
    rows, reviews = [], []
    with path.open(encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            r = json.loads(line)
            key = r["model"], r["effort"], r["case"], r["repeat"]
            review = archived and "review_id" in r
            require((review, key) not in seen, f"Duplicate on line {n}: {key}")
            seen.add((review, key))
            prompt, expected = questions[r["case"]]
            require(r.get("prompt", prompt) == prompt, f"Prompt mismatch: {key}")
            require(isinstance(r["answer"], str) and r["answer"].strip(), f"Empty answer: {key}")
            if not review and (archived or "items" in r):
                require("agent_message" in r["items"] and set(r["items"]) <= ALLOWED, f"Tool audit: {key}")
            reported = reported_minutes(r["answer"])
            if archived and not review:
                require(reported == r["reported"], f"Grade changed: {key}")
            r.update(expected=expected, reported=reported, correct=reported == expected)
            (reviews if review else rows).append(r)

    settings = SETTINGS if archived else sorted({(r["model"], r["effort"]) for r in rows})
    require(settings, "No answers")
    for review, groups in [(False, settings), (True, OCTOBER if archived else [])]:
        diff = schedule(groups, questions) ^ {k for flag, k in seen if flag == review}
        require(not diff, f"{len(diff)} missing or unexpected trials, e.g. {next(iter(diff), '')}")
    return rows, reviews


def summary(rows):
    groups = defaultdict(Counter)
    for r in rows:
        regime, city, _, spelling = r["case"].split("-")
        groups[r["model"], r["effort"]].update(["total", regime, city, spelling] if r["correct"] else [])
    columns = ["total", "ordinary", "spring", "autumn", "edinburgh", "helsinki", "clean", "typos"]
    print(f"{'Correct answers':24}", *(f"{c:>9}" for c in columns))
    print(f"{'Out of':24}", *(f"{n:9}" for n in [72, 24, 24, 24, 36, 36, 36, 36]))
    for (m, e), count in sorted(groups.items()):
        print(f"{m:16} {e:7}", *(f"{count[c]:9}" for c in columns))


def verify(rows, reviews, write):
    from charts import render

    example = next(f for f in flights() if f.name == "spring-edinburgh-3")
    directory = ROOT / "charts"
    if write:
        directory.mkdir(exist_ok=True)
    for name, svg in render(rows, reviews, MODELS, EFFORTS, example).items():
        figure = directory / name
        data = svg.encode()
        if write:
            figure.write_bytes(data)
        require(figure.is_file() and figure.read_bytes() == data,
                f"Missing or stale charts/{name}. Run python3 bench.py --write")
    misses = [r for r in rows if not r["correct"]]
    print(f"\nDecember: {len(rows):,} tool audits passed. {len(misses)} misses, "
          f"{sum(abs(r['expected'] - r['reported']) == 60 for r in misses)} off by one hour.")
    luna = [r for r in rows if r["model"] == "gpt-6-luna"]
    for normal in (True, False):
        subset = [r for r in luna if r["case"].startswith("ordinary") == normal]
        hits = sum(r["correct"] for r in subset)
        print(f"GPT-6 Luna {'ordinary' if normal else 'change'}: {hits}/{len(subset)} ({hits/len(subset):.0%})")
    disagreements = [r["review_id"] for r in reviews if r["review_correct"] != r["correct"]]
    print(f"October: {sum(r['searches'] > 0 for r in reviews)} used search. "
          f"Grader agrees on {len(reviews)-len(disagreements)}/{len(reviews)}. Exceptions: {', '.join(disagreements)}")
    for m, _ in OCTOBER:
        group = [r for r in reviews if r["model"] == m]
        print(f"{m:16} {sum(r['review_correct'] for r in group)}/{len(group)} reviewed correct")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", type=Path, help="score new JSONL instead of the archive")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help="regenerate the README charts")
    mode.add_argument("--prompts", action="store_true", help="emit prompt-only JSONL")
    mode.add_argument("--csv", action="store_true", help="export per-answer grades including October reviews")
    args = parser.parse_args()
    questions = cases()
    if args.prompts:
        for case, (prompt, _) in questions.items():
            print(json.dumps(dict(case=case, prompt=prompt)))
        return
    if args.file and args.file.resolve() == ARCHIVE:
        args.file = None
    if args.file and args.write:
        parser.error("Only the published results can update the charts")
    if not args.file:
        data = ARCHIVE.read_bytes().replace(b"\r\n", b"\n")
        require(hashlib.sha256(data).hexdigest() ==
                "74449f1275c17bf282b5a200d7f6722dde88e8e9842692cc7245dd20c0fb0a59", "Archive changed")
    rows, reviews = grade(args.file or ARCHIVE, questions, archived=not args.file)
    if args.csv:
        fields = "model effort case repeat expected reported correct seconds attempt items review_id review_correct searches prompt answer"
        writer = csv.DictWriter(sys.stdout, fields.split(), extrasaction="ignore")
        writer.writeheader()
        for r in rows + reviews:
            writer.writerow(dict(r, prompt=questions[r["case"]][0].rstrip()))
        return
    summary(rows)
    if args.file and any("items" not in r for r in rows):
        print("External answers without CLI item records. Tool use unverified.")
    if not args.file:
        verify(rows, reviews, args.write)


if __name__ == "__main__":
    main()
