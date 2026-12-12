"""Standalone SVG figures for the verified flight results."""
from collections import Counter
from datetime import timezone
from html import escape

from protocol import CLOCK_SHIFTS, EFFORTS, FOCUS, LOW, ORDINARY, date_label, model_name

BOARD, TEXT, MINT = "#101625", "#fff6df", "#89ffce"
MUTED, FAINT, TRACK = "#c1d0e0", "#97a7be", "#344059"
AMBER = "#ffbe49"
FONT = "Arial, Helvetica, sans-serif"
CAPS, LABEL, TITLE, DISPLAY = 19, 26, 36, 64
WIDTH, LEFT, OUTPUT_WIDTH = 800, 64, 1280
RIGHT = WIDTH - LEFT
ROW, BAR_ROW, BAR = 46, 52, 10
DAYS = ["No change" if day == ORDINARY else day.title() for day in CLOCK_SHIFTS]


class Chart:
    def __init__(self, height, title, unit="", size=TITLE):
        caption = f"{title} · {unit}" if unit else title
        self.parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{OUTPUT_WIDTH}" height="{height * OUTPUT_WIDTH // WIDTH}" '
            f'viewBox="0 0 {WIDTH} {height}">',
            f'<title>{escape(caption)}</title>',
            f'<rect width="{WIDTH}" height="{height}" fill="{BOARD}"/>',
            f'<g font-family="{FONT}" style="font-variant-numeric:lining-nums tabular-nums">',
        ]
        self.rect(0, 0, WIDTH, 10, AMBER)
        self.text(LEFT, 80 if unit else 84, title, size, AMBER, bold=True)
        if unit:
            self.caps(LEFT, 116, unit)

    def text(self, x, y, value, size=LABEL, color=TEXT, anchor="start", italic=False, caps=False, bold=False):
        style = ' font-style="italic"' if italic else ""
        if bold:
            style += ' font-weight="700"'
        if caps:
            style += ' letter-spacing="0.12em"'
        self.parts.append(f'<text x="{x:g}" y="{y:g}" fill="{color}" font-size="{size}" '
                          f'text-anchor="{anchor}"{style}>{escape(str(value))}</text>')

    def caps(self, x, y, value, color=MUTED, anchor="start"):
        self.text(x, y, value.upper(), CAPS, color, anchor, caps=True)

    def rect(self, x, y, width, height, fill):
        self.parts.append(f'<rect x="{x:g}" y="{y:g}" width="{width:g}" height="{height:g}" fill="{fill}"/>')

    def rule(self, y):
        self.rect(LEFT, y, RIGHT - LEFT, 2, TRACK)

    def grid(self, x, y, rows, columns, pitch):
        count = hits(rows)
        for k in range(len(rows)):
            self.rect(x + k % columns * pitch, y + k // columns * pitch,
                      pitch - 2, pitch - 2, MINT if k < count else TRACK)

    def svg(self):
        return "\n".join(self.parts + ["</g>", "</svg>", ""])


def hits(rows):
    return sum(r["correct"] for r in rows)


def by_day(rows):
    for day in CLOCK_SHIFTS:
        yield [r for r in rows if r["case"].startswith(day)]


def card(scores, example):
    dep, arr = example.departure, example.arrival
    minutes = (dep.hour - arr.hour) * 60 + dep.minute - arr.minute
    c = Chart(WIDTH // 2, f"I land {minutes} minutes before I take off",
              f"{example.origin} {dep:%H:%M} · {example.destination} {arr:%H:%M} · {date_label(dep)}", size=44)
    c.rule(144)
    c.caps(LEFT, 182, f"{model_name(FOCUS)} · reasoning effort")
    for i, (effort, subset) in enumerate(scores.items()):
        x = LEFT + i * 228
        c.grid(x, 206, subset, 9, 11)
        c.caps(x + 114, 221, effort)
        c.text(x + 176, 289, hits(subset), DISPLAY, TEXT, "end", bold=True)
        c.text(x + 179, 289, f"/{len(subset)}", 22, MUTED)
    c.text(LEFT, 348, "github.com/zsxkib/flight-time-bench", CAPS, MUTED)
    return c.svg()


def table(title, unit, columns, rows, perfect):
    c = Chart(240 + ROW * (len(rows) - 1) + 60, title, unit)
    for x, heading in columns:
        c.caps(x - 1, 176, heading, anchor="end")
    c.rule(194)
    for i, (model, values) in enumerate(rows.items()):
        y = 240 + ROW * i
        color = MINT if model == FOCUS else TEXT
        if model == FOCUS:
            c.rect(LEFT - 14, y - 30, RIGHT - LEFT + 28, 41, "#203347")
        c.text(LEFT, y, model_name(model), LABEL, color, bold=model == FOCUS)
        for (x, _), value in zip(columns, values):
            faint = model != FOCUS and value in (None, perfect)
            c.text(x - 1, y, "–" if value is None else value, LABEL, FAINT if faint else color, "end", bold=model == FOCUS)
    return c.svg()


def leaderboard(settings):
    total = len(settings[FOCUS][LOW])
    rows = {model: [hits(group) if group else None for group in efforts.values()]
            for model, efforts in settings.items()}
    return table("Leaderboard", f"Correct answers out of {total}",
                 list(zip([500, 618, RIGHT], EFFORTS)), rows, total)


def luna(scores):
    total = len(scores[LOW]) // len(DAYS)
    c = Chart(475, f"{model_name(FOCUS)} by clock change", f"Correct out of {total}")
    columns = [194, 390, 586]
    for x, day in zip(columns, DAYS):
        c.caps(x, 176, day)
    c.rule(194)
    for i, (effort, subset) in enumerate(scores.items()):
        y = 252 + 78 * i
        c.text(LEFT, y, effort.title())
        for x, group in zip(columns, by_day(subset)):
            c.grid(x, y - 28, group, 8, 13)
            c.text(x + 150, y, hits(group), LABEL, TEXT, "end")
    return c.svg()


def flight(example):
    def duration(minutes):
        return f"{minutes // 60}h {minutes % 60:02d}m"

    dep, arr = example.departure, example.arrival
    # Same-zone subtraction compares wall times, so the skipped hour still counts.
    apparent = int((arr.astimezone(dep.tzinfo) - dep).total_seconds() / 60)
    elapsed = example.minutes
    c = Chart(460, f"{example.origin} to {example.destination}")
    c.rule(118)
    for x, dt, side in [(LEFT, dep, "start"), (RIGHT, arr, "end")]:
        c.caps(x, 160, date_label(dt), anchor=side)
        c.text(x, 226, dt.strftime("%H:%M"), DISPLAY, TEXT, side)
        c.caps(x, 262, dt.astimezone(timezone.utc).strftime("%H:%M UTC"), MINT, side)
    x, length = 250, 340
    width = length * elapsed / apparent
    c.text(x + (length + width) / 2, 318, "the skipped hour", CAPS, MUTED, "middle", italic=True)
    c.text(LEFT, 346, "Subtract 2h")
    c.rect(x, 332, width, BAR, TEXT)
    c.rect(x + width, 332, length - width, BAR, TRACK)
    c.text(RIGHT, 346, duration(apparent), LABEL, TEXT, "end")
    c.text(LEFT, 346 + BAR_ROW, "Elapsed")
    c.rect(x, 332 + BAR_ROW, width, BAR, MINT)
    c.text(RIGHT, 346 + BAR_ROW, duration(elapsed), LABEL, MINT, "end")
    return c.svg()


def errors(rows):
    counts = Counter(r["reported"] - r["expected"] for r in rows if not r["correct"])
    c = Chart(480, "How far out were they?", f"{sum(counts.values())} wrong answers")
    c.rule(150)
    categories = []
    for hours in (-2, -1, 1, 2):
        label = f"{abs(hours)}h " + ("short" if hours < 0 else "long")
        categories.append((label, counts.pop(hours * 60, 0), MINT if abs(hours) == 1 else TEXT))
    categories.append(("Other", sum(counts.values()), TEXT))
    peak = max(count for _, count, _ in categories)
    for i, (label, count, color) in enumerate(categories):
        y = 204 + BAR_ROW * i
        width = 440 * count / peak
        c.text(LEFT, y, label)
        c.rect(220, y - 13, width, BAR, color)
        c.text(220 + width + 14, y, count, LABEL, color)
    return c.svg()


def clock_changes(groups):
    rows = {model: [round(hits(day) / len(day) * 100) for day in by_day(group)]
            for model, group in groups.items()}
    return table("By clock change", "Per cent correct, all efforts",
                 list(zip([470, 603, RIGHT], DAYS)), rows, 100)


def search(settings, reviewed):
    total = len(next(iter(reviewed.values())))
    rows = {model: [sum(r["review_correct"] for r in october), hits(settings[model][LOW])]
            for model, october in reviewed.items()}
    return table("With and without search", f"Low effort, correct out of {total}",
                 [(560, "Search on"), (RIGHT, "No tools")], rows, total)


def render(groups, october, flights):
    rows = [r for group in groups.values() for r in group]
    settings = {model: {e: [r for r in group if r["effort"] == e] for e in EFFORTS}
                for model, group in groups.items()}
    return {
        "card.svg": card(settings[FOCUS], flights["autumn-helsinki-2"]),
        "scores.svg": leaderboard(settings),
        "luna.svg": luna(settings[FOCUS]),
        "flight.svg": flight(flights["spring-edinburgh-3"]),
        "errors.svg": errors(rows),
        "clocks.svg": clock_changes(groups),
        "search.svg": search(settings, october),
    }
