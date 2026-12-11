"""Deterministic vector charts. All labels and marks come from the scored rows."""
from collections import Counter, defaultdict
from html import escape


def render(rows, models, efforts):
    ink, muted, line = "#142943", "#53657c", "#dce4ed"
    blue, teal, orange = "#2858bb", "#007565", "#c04b29"
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 830" width="1080" height="830">',
           '<title>Flight time bench · December 2026 · No tools</title>',
           '<rect width="1080" height="830" fill="#ffffff" rx="16"/>',
           '<g font-family="Arial, Helvetica, sans-serif" style="font-variant-numeric:tabular-nums">']

    def label(x, y, text, size=17, color=ink, weight=400, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
                   f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(text))}</text>')

    def box(x, y, w, h, color=line, radius=0):
        svg.append(f'<rect x="{x}" y="{y}" width="{w:.2f}" height="{h}" fill="{color}" rx="{radius}"/>')

    def cell(x, y, fraction, text, width=96):
        shade = "#00564e" if fraction == 1 else (
            teal if fraction >= .9 else "#a8e1d0" if fraction >= .75 else "#d9eee7" if fraction >= .5 else "#fee0cb")
        box(x, y, width, 33, shade, 4)
        label(x + width/2, y+23, text, 17, "white" if fraction >= .9 else ink, 600, "middle")

    by_model = defaultdict(list)
    pairs = defaultdict(dict)
    errors = Counter()
    for r in rows:
        by_model[r["model"]].append(r)
        base, spelling = r["case"].rsplit("-", 1)
        pairs[r["model"], r["effort"], base, r["repeat"]][spelling] = r["correct"]
        if not r["correct"]:
            errors[r["reported"] - r["expected"]] += 1

    label(30, 42, "Correct answers by reasoning effort", 24, weight=700)
    label(728, 42, "Accuracy by clock change", 24, weight=700)
    label(30, 68, "Out of 72 per bar (18 flights × 2 spellings × 2 repeats).", 16, muted)
    label(728, 68, "All tested efforts combined per model.", 16, muted)
    label(30, 109, "GPT model", 17, muted, 600)
    for j, effort in enumerate(efforts):
        label(186 + j*178, 109, effort.title(), 17, muted, 600)
    days = ("ordinary", "spring", "autumn")
    headings = ("No shift", "Spring", "Autumn")
    for j, heading in enumerate(headings):
        label(776 + j*108, 109, heading, 17, muted, 600, "middle")

    for i, model in enumerate(models):
        group = by_model[model]
        y = 120 + i*39
        label(30, y+23, model[4:].replace("-", " ").title(), 19, ink, 600)
        for j, effort in enumerate(efforts):
            x = 186 + j*178
            subset = [r for r in group if r["effort"] == effort]
            if not subset:
                label(x+76, y+23, "—", 18, muted, anchor="middle")
                continue
            hits = sum(r["correct"] for r in subset)
            box(x, y+10, 112, 14, "#e4eaf3", 3)
            box(x, y+10, 112*hits/len(subset), 14, blue, 3)
            label(x+146, y+23, hits, 18, ink, 600, "end")
        for j, day in enumerate(days):
            subset = [r for r in group if r["case"].startswith(day)]
            score = sum(r["correct"] for r in subset) / len(subset)
            cell(728+j*108, y, score, f"{score:.0%}")

    box(30, 562, 1020, 1)
    for x in [365, 715]:
        box(x, 590, 1, 210)
    label(30, 610, "GPT-6 Luna", 22, weight=700)
    label(30, 636, "Correct out of 24 per cell", 16, muted)
    for j, day in enumerate(days):
        label(148+j*76, 672, headings[j], 15, muted, 600, "middle")
        for i, effort in enumerate(efforts):
            y = 684 + i*39
            if j == 0:
                label(30, y+23, effort.title(), 17)
            subset = [r for r in by_model["gpt-6-luna"] if r["effort"] == effort and r["case"].startswith(day)]
            hits = sum(r["correct"] for r in subset)
            cell(114+j*76, y, hits/len(subset), hits, 68)

    label(395, 610, "Error in hours", 22, weight=700)
    label(395, 636, f"Reported − actual · {sum(errors.values())} misses", 16, muted)
    deltas = [-120, -60, 60, 120]
    counts = [errors[d] for d in deltas] + [sum(n for d, n in errors.items() if d not in deltas)]
    for i, (name, n) in enumerate(zip(["−2 h", "−1 h", "+1 h", "+2 h", "Other"], counts)):
        y = 658 + i*30
        label(395, y+14, name, 16)
        box(460, y+2, n/max(counts)*174, 13, orange, 3)
        label(678, y+14, n, 17, ink, 600, "end")

    label(745, 610, "Clean vs. typos", 22, weight=700)
    label(745, 636, f"{len(pairs)} pairs matched by model,", 16, muted)
    label(745, 657, "effort, flight and repeat", 16, muted)
    paired = Counter((v["clean"], v["typos"]) for v in pairs.values())
    outcomes = [("Both right", (1, 1)), ("Clean only", (1, 0)), ("Typos only", (0, 1)), ("Both wrong", (0, 0))]
    for i, (name, key) in enumerate(outcomes):
        y = 681 + i*32
        label(745, y+14, name, 16)
        box(847, y+2, 144, 13, "#e4eaf3", 3)
        box(847, y+2, 144*paired[key]/len(pairs), 13, blue, 2)
        label(1045, y+14, paired[key], 17, ink, 600, "end")

    return "\n".join(svg + ["</g>", "</svg>", ""])
