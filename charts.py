"""Standalone SVG figures for the verified flight results."""
from collections import Counter, defaultdict
from datetime import timezone
from html import escape

from protocol import CLEAN, CLOCK_SHIFTS, EFFORTS, FOCUS, LOW, ORDINARY, TYPOS, date_label, model_name

PAPER, INK, GREEN = "#faf7ee", "#14293e", "#16543f"
MUTED, RULE, TRACK = "#46565e", "#a4ada5", "#d7dbd3"
SERIF = "Baskerville, Georgia, Times New Roman, serif"
TITLE, DISPLAY, NUMBER, LABEL, SMALL = 42, 46, 32, 25, 21
WIDTH, LEFT, OUTPUT_WIDTH = 800, 36, 1280
RIGHT = WIDTH - LEFT
SPAN = RIGHT - LEFT
ROW, BAR, VALUE_SPACE = 55, 16, 72
DAYS = ["No change" if day == ORDINARY else day.title() for day in CLOCK_SHIFTS]


class Chart:
    def __init__(self, title, subtitle, height):
        self.parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{OUTPUT_WIDTH}" height="{height * OUTPUT_WIDTH // WIDTH}" '
            f'viewBox="0 0 {WIDTH} {height}">',
            f'<title>{escape(title)} · {escape(subtitle)}</title>',
            f'<rect width="{WIDTH}" height="{height}" fill="{PAPER}"/>',
            f'<g font-family="{SERIF}" style="font-variant-numeric:tabular-nums">',
        ]
        self.text(LEFT, 64, title, TITLE)
        self.text(LEFT, 102, subtitle, LABEL, GREEN, italic=True)
        self.rule(124, INK)

    def text(self, x, y, value, size=NUMBER, color=INK, anchor="start", italic=False):
        style = ' font-style="italic"' if italic else ""
        self.parts.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
                          f'text-anchor="{anchor}"{style}>{escape(str(value))}</text>')

    def rect(self, x, y, width, height, fill):
        self.parts.append(f'<rect x="{x:g}" y="{y:g}" width="{width:g}" height="{height:g}" fill="{fill}"/>')

    def rule(self, y, color=RULE):
        self.rect(LEFT, y, SPAN, 1, color)

    def bar(self, x, y, right, count, total, color):
        width = right - x - VALUE_SPACE
        self.rect(x, y - BAR, width, BAR, TRACK)
        self.rect(x, y - BAR, width * count / total, BAR, color)
        self.text(right, y + 2, count, NUMBER, color, "end")

    def grid(self, x, y, rows, columns, pitch):
        count = hits(rows)
        for k in range(len(rows)):
            self.rect(x + k % columns * pitch, y + k // columns * pitch,
                      pitch - 2, pitch - 2, GREEN if k < count else TRACK)

    def svg(self):
        return "\n".join(self.parts + ["</g>", "</svg>", ""])


def hits(rows):
    return sum(r["correct"] for r in rows)


def card(groups, scores, example):
    dep, arr = example.departure, example.arrival
    minutes = (dep.hour - arr.hour) * 60 + dep.minute - arr.minute
    c = Chart(f"I land {minutes} minutes before I take off",
              f"{example.origin} {dep:%H:%M} to {example.destination} {arr:%H:%M} · {date_label(dep)}", WIDTH // 2)
    c.text(LEFT, 170, model_name(FOCUS))
    c.text(RIGHT, 169, "Correct answers by reasoning effort", LABEL, MUTED, "end")
    for i, (effort, subset) in enumerate(scores.items()):
        x = LEFT + i * (SPAN + 28) // len(scores)
        c.grid(x, 202, subset, 9, 11)
        c.text(x + 112, 224, effort.title(), LABEL)
        c.text(x + 112, 277, f"{hits(subset)}/{len(subset)}", DISPLAY, GREEN)
    c.rule(325)
    total = sum(map(len, groups.values()))
    c.text(LEFT, 367, f"{len(groups)} GPT models, {total:,} answers, no tools", SMALL, MUTED)
    c.text(RIGHT, 367, "github.com/zsxkib/flight-time-bench", SMALL, GREEN, "end")
    return c.svg()


def flight(example):
    def duration(minutes):
        return f"{minutes // 60}h {minutes % 60:02d}m"

    dep, arr = example.departure, example.arrival
    # Same-zone subtraction compares wall times, so the skipped hour still counts.
    apparent = int((arr.astimezone(dep.tzinfo) - dep).total_seconds() / 60)
    elapsed = example.minutes
    c = Chart(f"{example.origin} to {example.destination}", "The clocks go forward at 01:00 UTC", 455)
    for x, city, dt, side in [(LEFT, example.origin, dep, "start"), (RIGHT, example.destination, arr, "end")]:
        c.text(x, 166, city, NUMBER, INK, side)
        c.text(x, 201, date_label(dt), LABEL, MUTED, side)
        c.text(x, 252, dt.strftime("%H:%M"), DISPLAY, INK, side)
        c.text(x, 303, dt.astimezone(timezone.utc).strftime("%H:%M"), DISPLAY, GREEN, side)
    c.text(WIDTH // 2, 247, "Local time", LABEL, MUTED, "middle")
    c.text(WIDTH // 2, 298, "UTC", LABEL, GREEN, "middle")
    c.rule(326)
    x, length = 220, 380
    width = length * elapsed / apparent
    c.text(LEFT, 373, "Subtract 2h", LABEL)
    c.rect(x, 351, length, 26, TRACK)
    c.rect(x, 351, width, 26, INK)
    c.text(x + (length + width) / 2, 372, "+1h", SMALL, INK, "middle")
    c.text(RIGHT, 374, duration(apparent), NUMBER, INK, "end")
    c.text(LEFT, 425, "Elapsed time", LABEL)
    c.rect(x, 403, width, 26, GREEN)
    c.text(RIGHT, 426, duration(elapsed), NUMBER, GREEN, "end")
    return c.svg()


def by_day(rows):
    for day in CLOCK_SHIFTS:
        yield [r for r in rows if r["case"].startswith(day)]


def headings(c, label, centres):
    c.text(LEFT, 166, label, LABEL, MUTED)
    for day, x in zip(DAYS, centres):
        c.text(x, 166, day, LABEL, MUTED, "middle")


def luna(scores):
    total = len(scores[LOW]) // len(DAYS)
    c = Chart(model_name(FOCUS), f"Correct answers by effort · {total} answers per group", 440)
    centres = [225, 395, 565]
    headings(c, "Effort", centres)
    c.text(RIGHT, 166, "Total", LABEL, MUTED, "end")
    for i, (effort, subset) in enumerate(scores.items()):
        y = 230 + 80 * i
        c.rule(y - 47)
        c.text(LEFT, y, effort.title(), LABEL)
        c.text(RIGHT, y, f"{hits(subset)}/{len(subset)}", NUMBER, GREEN, "end")
        for x, group in zip(centres, by_day(subset)):
            c.grid(x - 72, y - 28, group, 8, 13)
            c.text(x + 72, y, hits(group), NUMBER, INK, "end")
    return c.svg()


def breakdown(title, subtitle, categories):
    total = sum(count for _, count, _ in categories)
    c = Chart(title, f"{total} {subtitle}", 150 + ROW * len(categories))
    for i, (label, count, color) in enumerate(categories):
        y = 174 + ROW * i
        c.text(LEFT, y, label, LABEL)
        c.bar(213, y, RIGHT, count, total, color)
    return c.svg()


def errors(rows):
    counts = Counter(r["reported"] - r["expected"] for r in rows if not r["correct"])
    categories = []
    for hours in (-2, -1, 1, 2):
        label = f"{abs(hours)}h too " + ("short" if hours < 0 else "long")
        categories.append((label, counts.pop(hours * 60, 0), GREEN if abs(hours) == 1 else INK))
    categories.append(("Other", sum(counts.values()), INK))
    return breakdown("How far out were they?", "wrong answers", categories)


def clock_changes(groups):
    c = Chart("Accuracy by clock change", "All tested effort levels combined", 210 + ROW * len(groups))
    centres = [300, 485, 670]
    headings(c, "GPT model", centres)
    for i, (model, group) in enumerate(groups.items()):
        y = 224 + ROW * i
        c.rule(y - 41)
        c.text(LEFT, y, model_name(model, short=True), LABEL)
        for x, subset in zip(centres, by_day(group)):
            score = hits(subset) / len(subset)
            c.rect(x - 73, y - BAR, 70, BAR, TRACK)
            c.rect(x - 73, y - BAR, 70 * score, BAR, GREEN)
            c.text(x + 74, y, f"{score:.0%}", LABEL, INK, "end")
    return c.svg()


def spellings(rows):
    pairs = defaultdict(dict)
    for r in rows:
        base, spelling = r["case"].rsplit("-", 1)
        pairs[r["model"], r["effort"], base, r["repeat"]][spelling] = r["correct"]
    paired = Counter((v[CLEAN], v[TYPOS]) for v in pairs.values())
    return breakdown("Did the typos matter?", "pairs of answers", [
        ("Both right", paired[True, True], INK),
        ("Clean only", paired[True, False], GREEN),
        ("Typos only", paired[False, True], GREEN),
        ("Both wrong", paired[False, False], INK),
    ])


def search(groups, reviewed):
    total = len(next(iter(reviewed.values())))
    c = Chart("With and without web search", f"{LOW.title()} effort · correct out of {total}", 245 + ROW * len(reviewed))
    c.text(LEFT, 198, "GPT model", LABEL, MUTED)
    left, right = 208, 507
    column_width = RIGHT - right
    for x, title, detail, color in [(left, "Search available", "October · human review", INK),
                                    (right, "No tools", "December · script", GREEN)]:
        c.text(x, 165, title, LABEL, color)
        c.text(x, 198, detail, SMALL, MUTED)
    for i, (model, october) in enumerate(reviewed.items()):
        y = 260 + ROW * i
        december = [r for r in groups[model] if r["effort"] == LOW]
        c.rule(y - 41)
        c.text(LEFT, y, model_name(model, short=True), LABEL)
        c.bar(left, y, left + column_width, sum(r["review_correct"] for r in october), total, INK)
        c.bar(right, y, RIGHT, hits(december), total, GREEN)
    return c.svg()


def render(groups, october, flights):
    rows = [r for group in groups.values() for r in group]
    scores = {e: [r for r in groups[FOCUS] if r["effort"] == e] for e in EFFORTS}
    return {
        "card.svg": card(groups, scores, flights["autumn-helsinki-2"]),
        "flight.svg": flight(flights["spring-edinburgh-3"]),
        "errors.svg": errors(rows),
        "luna.svg": luna(scores),
        "clocks.svg": clock_changes(groups),
        "typos.svg": spellings(rows),
        "search.svg": search(groups, october),
    }
