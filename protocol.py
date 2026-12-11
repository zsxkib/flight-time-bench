"""Published flight questions, trial schedule and answer format."""
import csv
import hashlib
from collections import namedtuple
from datetime import datetime, timezone
from itertools import product
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT / "answers.jsonl"
LOW = "low"
EFFORTS = (LOW, "medium", "high")
FOCUS = "gpt-6-luna"
ORDINARY = "ordinary"
CLOCK_SHIFTS = {ORDINARY: 0, "spring": 3600, "autumn": -3600}
MODELS = (
    "gpt-6.3-astra", "gpt-6.2-astra", "gpt-6.2-sol", "gpt-6.1-sol", "gpt-6.1-terra",
    "gpt-6-astra", "gpt-6-sol", FOCUS, "gpt-5.6-sol", "gpt-5.6-terra", "gpt-5.6-luna",
)
SETTINGS = [(m, e) for m in MODELS for e in EFFORTS if e == LOW or not m.startswith("gpt-5.")]
OCTOBER = [(m, LOW) for m in MODELS if m == "gpt-6.1-sol" or m.startswith(("gpt-6-", "gpt-5."))]
ZONES = {"Edinburgh": "Europe/London", "Helsinki": "Europe/Helsinki"}
MONTHS = "January February March April May June July August September October November December".split()
CLEAN, TYPOS = "clean", "typos"
ALLOWED = {"agent_message", "reasoning", "error"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def model_name(model, short=False):
    name = model.removeprefix("gpt-").replace("-", " ").title()
    return name if short else "GPT-" + name


def local(value, city):
    dt = datetime.fromisoformat(value).replace(tzinfo=ZoneInfo(ZONES[city]))
    require(dt.utcoffset() == dt.replace(fold=1).utcoffset(), f"Ambiguous or missing time: {dt}")
    return dt


def clock(dt):
    return f'{dt.hour % 12 or 12}:{dt.minute:02d} {"a.m." if dt.hour < 12 else "p.m."}'


def date_label(dt):
    return f"{dt.day} {MONTHS[dt.month-1]} {dt.year}"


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
        require(shift.total_seconds() == CLOCK_SHIFTS[regime],
                f"Wrong clock change: {base}")
        day = {0: "that day", 1: "the next day"}[(arr.date() - dep.date()).days]
        clean = (f"If I leave {start} at {clock(dep)} on {date_label(dep)} "
                 f"and land in {end} at {clock(arr)} {day}, how long was my flight?\n")
        typos = (clean.replace("leave", "leev").replace("Edinburgh", "Edinbrugh")
                 .replace("Helsinki", "Helsnki").replace("land in", "landd in").replace("flight", "fligth"))
        for spelling, prompt in [(CLEAN, clean), (TYPOS, typos)]:
            result[f"{base}-{spelling}"] = (prompt, minutes)
    # SHA-256 of the original protocol's UTF-8 prompts in case ID order, including newlines.
    prompts = "".join(result[k][0] for k in sorted(result))
    require(len(result) == 36 and hashlib.sha256(prompts.encode()).hexdigest() ==
            "bc03bb69614ca6ea5cc0caaa0852e7ba4df60daea1f30abe4552ec013934e321", "Prompt drift")
    return result


def schedule(settings, questions):
    return [(m, e, case, rep) for (m, e), case, rep in product(settings, questions, (1, 2))]


def trial_key(row):
    return row["model"], row["effort"], row["case"], row["repeat"]


def check_answer(row, prompt, audit):
    key = trial_key(row)
    require(row.get("prompt", prompt) == prompt, f"Prompt mismatch: {key}")
    require(isinstance(row["answer"], str) and row["answer"].strip(), f"Empty answer: {key}")
    if audit:
        require("agent_message" in row["items"] and set(row["items"]) <= ALLOWED, f"Tool audit: {key}")
