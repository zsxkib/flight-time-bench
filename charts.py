"""Standalone README figures drawn from the verified flight and graded answers."""
from collections import Counter, defaultdict
from datetime import timezone
from html import escape

INK, MUTED, PAPER, TRACK = "#112943", "#4c6176", "#f6f8fc", "#dee6f1"
BLUE, TEAL, RED = "#2859cc", "#007663", "#d62728"
MINT = "#63ebc3"
PLANE = (
    'd="M32 0 Q30 -6 20 -6 H8 L-8 -30 H-16 L-9 -6 L-23 -5 L-30 -14 H-36 L-32 0 '
    'L-36 14 H-30 L-23 5 L-9 6 L-16 30 H-8 L8 6 H20 Q30 6 32 0Z"'
)
DAYS = ("ordinary", "spring", "autumn")
HEADINGS = ("No change", "Spring", "Autumn")


class Chart:
    def __init__(self, title, height, background=PAPER):
        self.parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="880" height="{height}" viewBox="0 0 880 {height}">',
            f'<title>{escape(title)}</title>',
            f'<rect width="880" height="{height}" rx="16" fill="{background}"/>',
            '<g font-family="Arial, Helvetica, sans-serif" style="font-variant-numeric:tabular-nums">',
        ]

    def text(self, x, y, value, size=20, color=INK, weight=400, anchor="start", width=None):
        fit = f' textLength="{width}" lengthAdjust="spacingAndGlyphs"' if width else ""
        self.parts.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
                          f'font-weight="{weight}" text-anchor="{anchor}"{fit}>{escape(str(value))}</text>')

    def rect(self, x, y, width, height, fill=TRACK, radius=0):
        self.parts.append(f'<rect x="{x:.2f}" y="{y}" width="{width:.2f}" height="{height}" '
                          f'fill="{fill}" rx="{radius}"/>')

    def bar(self, x, y, width, hits, total, color=BLUE):
        self.rect(x, y, width, 16, TRACK, 3)
        self.rect(x, y, width * hits / total, 16, color, 3)
        self.text(x + width + 40, y + 15, hits, 21, INK, 700, "end")

    def svg(self):
        return "\n".join(self.parts + ["</g>", "</svg>", ""])


def flight(example):
    def duration(delta):
        hours, minutes = divmod(int(delta.total_seconds() / 60), 60)
        return f"{hours}h {minutes:02d}m"

    dep, arr = example.departure, example.arrival
    # Same-zone subtraction compares wall times, so the skipped hour still counts.
    apparent = arr.astimezone(dep.tzinfo) - dep
    elapsed = arr.astimezone(timezone.utc) - dep.astimezone(timezone.utc)
    c = Chart("Edinburgh to Helsinki on the night the clocks spring forward", 332, INK)
    for x, city, dt, side in [(36, example.origin, dep, "start"), (844, example.destination, arr, "end")]:
        c.text(x, 46, city, 24, "white", 700, side)
        c.text(x, 104, dt.strftime("%H:%M"), 54, "white", 700, side)
        c.text(x, 138, f"{dt.day} March {dt.year}", 20, "#c2d2e5", 400, side)
    c.parts.extend([
        '<path d="M214 97 Q440 -19 666 97" fill="none" stroke="#90b6d9" stroke-width="2" stroke-dasharray="6 6"/>',
        f'<circle cx="214" cy="97" r="6" fill="{MINT}"/><circle cx="666" cy="97" r="6" fill="{MINT}"/>',
        f'<path transform="translate(440 39)" fill="{MINT}" stroke="{INK}" stroke-width="3" '
        f'{PLANE}/>',
    ])
    c.text(440, 97, "Clocks jump forward", 21, RED, 700, "middle")
    c.text(440, 126, "at 01:00 UTC", 20, "#c2d2e5", 400, "middle")
    c.rect(36, 168, 808, 1, "#38506a")
    width = round(466 * elapsed / apparent)
    c.text(36, 228, "Subtract 2h", 22, "white")
    c.rect(210, 201, 466, 36, RED, 4)
    c.rect(210, 201, width, 36, "#637f9f", 4)
    c.text(210 + (466 + width) / 2, 226, "+1h", 21, INK, 700, "middle")
    c.text(844, 231, duration(apparent), 38, RED, 700, "end")
    c.text(36, 294, "Elapsed time", 22, "white")
    c.rect(210, 267, width, 36, MINT, 4)
    c.text(844, 297, duration(elapsed), 38, MINT, 700, "end")
    return c.svg()


def hits(group):
    return sum(r["correct"] for r in group)


def model_name(model):
    return model[4:].replace("-", " ").title()


def card(group, efforts):
    headline = "I land 4 minutes before I take off"
    c = Chart(headline, 440)
    c.text(36, 40, "flight-time-bench", 19, MUTED, 700)
    c.parts.extend([
        f'<path d="M663 39 Q750 14 837 39" fill="none" stroke="{BLUE}" stroke-width="2" stroke-dasharray="5 5"/>',
        f'<path transform="translate(750 26.5) scale(.53)" fill="{BLUE}" stroke="{PAPER}" stroke-width="4" {PLANE}/>',
        f'<circle cx="663" cy="39" r="4" fill="{BLUE}"/><circle cx="837" cy="39" r="4" fill="{BLUE}"/>',
    ])
    c.text(36, 104, headline, 52, INK, 700, width=800)
    question = "Leave Helsinki 2:04 a.m., land Edinburgh 2:00 a.m., 26 October 2025, how long was my flight?"
    c.text(36, 145, question, 19, width=800)
    c.rect(36, 174, 808, 2)
    c.text(36, 216, "GPT-6 Luna by reasoning effort", 25, INK, 700)
    c.rect(632, 201, 15, 15, TEAL, 2)
    c.text(655, 215, "Correct", 18, MUTED)
    c.rect(764, 201, 15, 15, TRACK, 2)
    c.text(787, 215, "Wrong", 18, MUTED)
    for i, effort in enumerate(efforts):
        subset = [r for r in group if r["effort"] == effort]
        count = hits(subset)
        x = 36 + 282*i
        for k in range(len(subset)):
            c.rect(x + k % 9 * 14, 245 + k // 9 * 14, 11, 11, TEAL if k < count else TRACK, 2)
        c.text(x + 143, 285, effort.title(), 22, MUTED, 700)
        c.text(x + 143, 329, f"{count}/{len(subset)}", 39, TEAL, 700)
    c.rect(36, 380, 808, 2)
    c.text(36, 417, "11 GPT models, 1,944 answers, no tools", 19, MUTED)
    c.text(844, 417, "github.com/zsxkib/flight-time-bench", 19, BLUE, 700, "end")
    return c.svg()


def luna(group, efforts):
    c = Chart("GPT-6 Luna · correct answers by effort and clock change", 348)
    c.text(32, 42, "GPT-6 Luna", 26, INK, 700)
    c.text(202, 41, "24 answers per group", 19, MUTED)
    c.rect(630, 26, 16, 16, TEAL, 2)
    c.text(655, 41, "Correct", 19, MUTED)
    c.rect(763, 26, 16, 16, TRACK, 2)
    c.text(788, 41, "Wrong", 19, MUTED)
    c.text(32, 91, "Effort", 19, MUTED, 700)
    c.text(848, 91, "Correct", 19, MUTED, 700, "end")
    for j, heading in enumerate(HEADINGS):
        c.text(224 + 198*j, 91, heading, 19, MUTED, 700, "middle")
    for i, effort in enumerate(efforts):
        subset = [r for r in group if r["effort"] == effort]
        y = 112 + 76*i
        c.text(32, y + 32, effort.title(), 21, INK, 700)
        c.text(848, y + 34, f"{hits(subset)}/{len(subset)}", 30, TEAL, 700, "end")
        for j, day in enumerate(DAYS):
            count = hits([r for r in subset if r["case"].startswith(day)])
            x = 151 + 198*j
            for k in range(24):
                c.rect(x + k % 8 * 16, y + k // 8 * 16, 13, 13, TEAL if k < count else TRACK, 2)
            c.text(x + 161, y + 30, count, 20, INK, 700, "end")
    return c.svg()


def errors(rows):
    counts = Counter(r["reported"] - r["expected"] for r in rows if not r["correct"])
    deltas = [-120, -60, 60, 120]
    values = [counts[d] for d in deltas] + [sum(n for d, n in counts.items() if d not in deltas)]
    c = Chart("Reported duration minus actual duration, in hours", 302)
    c.text(32, 44, "Reported time − actual time", 25, INK, 700)
    c.text(848, 43, f"{sum(values)} wrong answers", 20, MUTED, 400, "end")
    for i, (name, count) in enumerate(zip(["2h too short", "1h too short", "1h too long", "2h too long", "Other"], values)):
        y = 76 + 45*i
        color = RED if i in (1, 2) else "#7489a3"
        c.text(32, y + 20, name, 21, INK, 700)
        width = 602 * count / max(values)
        c.rect(187, y, width, 25, color, 4)
        c.text(200 + width, y + 21, count, 24, color if color == RED else INK, 700)
    return c.svg()


def clock_changes(groups):
    c = Chart("Accuracy by clock change across all tested efforts", 105 + 42*len(groups))
    c.text(32, 41, "Accuracy by clock change", 25, INK, 700)
    c.text(848, 40, "All tested efforts combined", 19, MUTED, 400, "end")
    c.text(32, 86, "GPT model", 19, MUTED, 700)
    for j, heading in enumerate(HEADINGS):
        c.text(303 + 220*j, 86, heading, 19, MUTED, 700, "middle")
    for i, (model, group) in enumerate(groups.items()):
        y = 101 + 42*i
        c.text(32, y + 25, model_name(model), 20, INK, 700)
        for j, day in enumerate(DAYS):
            subset = [r for r in group if r["case"].startswith(day)]
            score = hits(subset) / len(subset)
            shade = ("#00564e" if score == 1 else TEAL if score >= .9 else
                     "#a8e1d0" if score >= .75 else "#d9eee7" if score >= .5 else "#fee0cb")
            x = 198 + 220*j
            c.rect(x, y, 210, 36, shade, 5)
            c.text(x + 105, y + 25, f"{score:.0%}", 20, "white" if score >= .9 else INK, 700, "middle")
    return c.svg()


def spellings(rows):
    pairs = defaultdict(dict)
    for r in rows:
        base, spelling = r["case"].rsplit("-", 1)
        pairs[r["model"], r["effort"], base, r["repeat"]][spelling] = r["correct"]
    paired = Counter((v["clean"], v["typos"]) for v in pairs.values())
    c = Chart("Clean prompts versus typos · paired outcomes", 202)
    c.text(32, 42, f"{len(pairs)} pairs of answers", 25, INK, 700)
    outcomes = [("Both right", (1, 1), TEAL), ("Clean only", (1, 0), BLUE),
                ("Typos only", (0, 1), "#7844ac"), ("Both wrong", (0, 0), RED)]
    left = 32
    for i, (label, key, color) in enumerate(outcomes):
        count = paired[key]
        width = 816 * count / len(pairs)
        c.rect(left, 65, width, 35, color)
        left += width
        x = 32 + 210*i
        c.text(x, 145, count, 32, color, 700)
        c.text(x, 176, label, 20, INK)
    return c.svg()


def search(groups, reviews):
    c = Chart("Low effort · web search available in October versus no tools in December", 453)
    c.text(32, 42, "Low effort · correct out of 72", 25, INK, 700)
    c.text(32, 103, "GPT model", 19, MUTED, 700)
    c.text(205, 80, "Search available", 20, BLUE, 700)
    c.text(205, 105, "October · human review", 17, MUTED)
    c.text(536, 80, "No tools", 20, TEAL, 700)
    c.text(536, 105, "December · automatic grading", 17, MUTED)
    reviewed = defaultdict(list)
    for r in reviews:
        reviewed[r["model"]].append(r)
    shared = [m for m in groups if m in reviewed]
    for i, model in enumerate(shared):
        y = 135 + 45*i
        october = reviewed[model]
        december = [r for r in groups[model] if r["effort"] == "low"]
        c.text(32, y + 15, model_name(model), 20, INK, 700)
        c.bar(205, y, 260, sum(r["review_correct"] for r in october), len(october))
        c.bar(536, y, 260, hits(december), len(december), TEAL)
    return c.svg()


def render(rows, reviews, models, efforts, example):
    groups = {m: [r for r in rows if r["model"] == m] for m in models}
    return {
        "card.svg": card(groups["gpt-6-luna"], efforts),
        "flight.svg": flight(example),
        "errors.svg": errors(rows),
        "luna.svg": luna(groups["gpt-6-luna"], efforts),
        "clocks.svg": clock_changes(groups),
        "typos.svg": spellings(rows),
        "search.svg": search(groups, reviews),
    }
