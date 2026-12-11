"""Reconstruct the prompts, grade answers, and verify the published results offline."""
import argparse
import csv
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from protocol import (ARCHIVE, CLEAN, CLOCK_SHIFTS, FOCUS, MODELS, OCTOBER, ORDINARY, ROOT,
                      SETTINGS, TYPOS, ZONES, cases, check_answer, flights, model_name,
                      require, schedule, trial_key)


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
            return min(hits)[2]
    return None


def grade(path, questions, archived=False):
    seen = set()
    rows, reviews = [], []
    with path.open(encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            r = json.loads(line)
            key = trial_key(r)
            review = archived and "review_id" in r
            require((review, key) not in seen, f"Duplicate on line {n}: {key}")
            seen.add((review, key))
            prompt, expected = questions[r["case"]]
            check_answer(r, prompt, audit=not review and (archived or "items" in r))
            reported = reported_minutes(r["answer"])
            if archived and not review:
                require(reported == r["reported"], f"Grade changed: {key}")
            r.update(expected=expected, reported=reported, correct=reported == expected)
            (reviews if review else rows).append(r)

    settings = SETTINGS if archived else sorted({(r["model"], r["effort"]) for r in rows})
    require(settings, "No answers")
    for review, groups in [(False, settings), (True, OCTOBER if archived else [])]:
        diff = set(schedule(groups, questions)) ^ {k for flag, k in seen if flag == review}
        require(not diff, f"{len(diff)} missing or unexpected trials, e.g. {next(iter(diff), '')}")
    return rows, reviews


def summary(rows):
    groups = defaultdict(Counter)
    totals = Counter()
    for r in rows:
        setting = r["model"], r["effort"]
        regime, city, _, spelling = r["case"].split("-")
        labels = ("total", regime, city, spelling)
        totals.update(labels)
        groups[setting].update(labels if r["correct"] else [])
    columns = ["total", *CLOCK_SHIFTS, *map(str.lower, ZONES), CLEAN, TYPOS]
    print(f"{'Correct answers':24}", *(f"{c:>9}" for c in columns))
    print(f"{'Out of':24}", *(f"{totals[c] // len(groups):9}" for c in columns))
    for (m, e), count in sorted(groups.items()):
        print(f"{m:16} {e:7}", *(f"{count[c]:9}" for c in columns))


def verify(rows, reviews, write):
    from charts import render

    groups = {m: [r for r in rows if r["model"] == m] for m in MODELS}
    october = {m: [r for r in reviews if r["model"] == m] for m, _ in OCTOBER}
    figures = render(groups, october, {f.name: f for f in flights()})
    directory = ROOT / "charts"
    if write:
        directory.mkdir(exist_ok=True)
    for name, svg in figures.items():
        figure = directory / name
        data = svg.encode()
        if write:
            figure.write_bytes(data)
        require(figure.is_file() and figure.read_bytes() == data,
                f"Missing or stale charts/{name}. Run python3 bench.py --write")
    misses = [r for r in rows if not r["correct"]]
    print(f"\nDecember: {len(rows):,} tool audits passed. {len(misses)} misses, "
          f"{sum(abs(r['expected'] - r['reported']) == 60 for r in misses)} off by one hour.")
    for normal in (True, False):
        subset = [r for r in groups[FOCUS] if r["case"].startswith(ORDINARY) == normal]
        hits = sum(r["correct"] for r in subset)
        label = ORDINARY if normal else "change"
        print(f"{model_name(FOCUS)} {label}: {hits}/{len(subset)} ({hits/len(subset):.0%})")
    disagreements = [r["review_id"] for r in reviews if r["review_correct"] != r["correct"]]
    print(f"October: {sum(r['searches'] > 0 for r in reviews)} used search. "
          f"Grader agrees on {len(reviews)-len(disagreements)}/{len(reviews)}. Exceptions: {', '.join(disagreements)}")
    for m, group in october.items():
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
