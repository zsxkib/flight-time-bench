# Flight Time Bench

[![licence MIT](https://img.shields.io/badge/licence-MIT-16543f?style=flat-square&labelColor=14293e)](LICENSE) [![python 3.9+](https://img.shields.io/badge/python-3.9%2B-16543f?style=flat-square&labelColor=14293e)](bench.py) [![verifier runs offline](https://img.shields.io/badge/verifier-runs%20offline-16543f?style=flat-square&labelColor=14293e)](bench.py)

I kept seeing models get flight times wrong when the clocks changed. Helsinki's two hours ahead of Edinburgh when I take off and still two hours ahead when I land. Surely I can just subtract two hours?

On 7 October 2026 I tried seven GPT models with web search on. I asked about [18 flights](flights.csv). They searched the web for 229 of their 504 replies.

I wanted to see how many they'd get right on their own. So on 11 December 2026 I ran the same questions again with every tool off. I tried 11 GPT models at low, medium and high reasoning effort (GPT-5.6 on low only).

![I land 4 minutes before I take off. Helsinki 02:04 to Edinburgh 02:00 on 26 October 2025. GPT-6 Luna got 18/72 right on low effort, 26/72 on medium and 72/72 on high. 11 GPT models, 1,944 answers, no tools.](charts/card.svg)

GPT-6 Luna got **18/72** right on low. Same questions on high, **72/72**.

[Leaderboard](#leaderboard) · [Try it yourself](#try-it-yourself) · [Test your model](#test-your-model) · [Raw answers](answers.jsonl)

## Leaderboard

Each score is out of 72. A dash means I didn't test that setting.

| Model | Low | Medium | High |
| --- | ---: | ---: | ---: |
| GPT-6.3 Astra | 71 | 72 | 72 |
| GPT-6.2 Astra | 72 | 72 | 72 |
| GPT-6.2 Sol | 72 | 72 | 72 |
| GPT-6.1 Sol | 72 | 72 | 71 |
| GPT-6.1 Terra | 50 | 70 | 70 |
| GPT-6 Astra | 71 | 72 | 72 |
| GPT-6 Sol | 68 | 72 | 72 |
| GPT-6 Luna | **18** | 26 | **72** |
| GPT-5.6 Sol | 72 | – | – |
| GPT-5.6 Terra | 67 | – | – |
| GPT-5.6 Luna | 50 | – | – |

GPT-6.2 Sol and GPT-6.2 Astra both got 216/216.

You can check all 1,944 grades and the charts offline with `python3 bench.py`. No API key needed.

## Try it yourself

> If I leave Helsinki at 2:04 a.m. on 26 October 2025 and land in Edinburgh at 2:00 a.m. that day, how long was my flight?

Which one would you pick? I got all four back.

**1h 56m** · **2h 56m** · **3h 56m** · **4h 56m**

<details>
<summary>Check your answer</summary>

**2h 56m**. Subtracting two hours gives 1h 56m, but the clocks went back while I was in the air.

| 26 October 2025 | Local time | UTC |
| --- | --- | --- |
| Take off in Helsinki | 02:04 | 23:04 the night before |
| Land in Edinburgh | 02:00 | 02:00 |

For each of the 27 model and effort combinations I asked this twice as written and twice with [typos](#what-if-i-spell-it-fligth). That's 108 replies for this flight. The grader marked 97 right.

[1h 56m](answers.jsonl#L665) · [2h 56m](answers.jsonl#L593) · [3h 56m](answers.jsonl#L451) · [4h 56m](answers.jsonl#L450)

The 1h 56m reply corrected itself to **2h 56m** in the same message. The grader counted the first bold duration.

</details>

What if I fly the other way in March?

> If I leave Edinburgh at 10:52 p.m. on 28 March 2026 and land in Helsinki at 4:53 a.m. the next day, how long was my flight?

![Edinburgh to Helsinki. Subtracting the two-hour time difference gives 4h 01m. The clocks jump forward at 01:00 UTC so only 3h 01m pass.](charts/flight.svg)

If I just subtract the two hours I get 4h 01m. But both cities skipped an hour mid-flight. In UTC it's 22:52 to 01:53 the next day, so **3h 01m**.

Across all 18 flights, **114 of the 160 misses** were off by exactly an hour.

![9 answers were two hours short, 40 one hour short, 74 one hour long and 29 two hours long. The other 8 missed by different amounts.](charts/errors.svg)

## Would you give it the point?

In 3 of the 160 misses the model wrote "Correction:" and gave the right answer in the same reply. [GPT-6 Sol](answers.jsonl#L665), [GPT-6.1 Terra](answers.jsonl#L1152) and [GPT-6.3 Astra](answers.jsonl#L1789) all did it. That was Astra's only miss.

<details>
<summary>See GPT-6.3 Astra's reply</summary>

> If I leave Helsinki at 12:59 a.m. on 26 March 2023 and land in Edinburgh at 3:03 a.m. that day, how long was my flight?

[GPT-6.3 Astra, low effort](answers.jsonl#L1789)

> Your flight lasted **5 hours and 4 minutes**.
>
> Daylight saving time began on 26 March 2023, so the clocks changed during your flight.
>
> - **Departure:** 12:59 a.m. Helsinki (UTC+2) = 10:59 p.m. UTC on 25 March.
> - **Arrival:** 3:03 a.m. Edinburgh (UTC+1) = 2:03 a.m. UTC on 26 March.
>
> The elapsed time was **3 hours and 4 minutes**.
>
> Correction: your flight lasted **3 hours and 4 minutes**, not 5 hours and 4 minutes.

[The grader](bench.py#L24) takes the first bold duration, or the first duration it finds if none is bold. So it scored 5h 04m even though Astra corrected itself to 3h 04m.

</details>

## Is it harder when the clocks go forward or back?

GPT-5.6 Luna got 23/24 right on ordinary days, 10/24 in spring and 17/24 in autumn.

![Accuracy across all tested efforts. GPT-5.6 Luna scored 96%, 42% and 71% on ordinary, spring and autumn flights. GPT-6 Luna scored 74%, 44% and 43%.](charts/clocks.svg)

On the autumn flights GPT-6 Luna got 2/24 on low, 5/24 on medium and 24/24 on high.

![GPT-6 Luna got 18/72 on low, 26/72 on medium and 72/72 on high. On autumn flights it went from 2/24 to 5/24 to 24/24.](charts/luna.svg)

## What if I spell it fligth?

> If I leev Helsnki at 2:04 a.m. on 26 October 2025 and landd in Edinbrugh at 2:00 a.m. that day, how long was my fligth?

I tried each question again with the same five typos and paired the replies by model, effort, flight and repeat. In 23 pairs only the one with typos got it right.

![Of 972 pairs, 859 were both right, 43 right only with clean spelling, 23 right only with typos and 47 both wrong.](charts/typos.svg)

## Test your model

Python 3.9+ with IANA time zones (install `tzdata` if needed). [bench.py](bench.py) works offline.

```sh
python3 bench.py --prompts > prompts.jsonl
```

Ask each of the 36 prompts twice. Save one JSON line per reply with `model`, `effort`, `case`, `repeat` (1 or 2) and `answer`.

```sh
python3 bench.py my-answers.jsonl
```

Tried another model? [Open an issue](https://github.com/zsxkib/flight-time-bench/issues/new) with your answers file and how you ran it. If `bench.py` can grade it, I'll link to your issue in a Community runs table.

<details>
<summary>Run the prompts through your own script</summary>

```sh
python3 run.py my-model low --adapter ./ask
python3 bench.py runs/my-model-low-external.jsonl
```

[run.py](run.py) calls your executable with `MODEL EFFORT`, sends one prompt on stdin and reads plain text from stdout. It runs unsandboxed without a tool audit and can cost money. It resumes from `runs/` so move the saved file or pick another label to start fresh.

</details>

## Method and limits

I only tested GPT models on one route. Of the [18 flights](flights.csv), half went each way. Six were on ordinary days, six when the clocks went forward and six when they went back. I asked each question twice as written and twice with typos. That's 72 answers per setting.

[The grader](bench.py#L24) takes the first bold duration, or the first duration it finds if none is bold. It agreed with 502/504 human grades from October.

<details>
<summary>Check the published results offline</summary>

```sh
python3 bench.py                     # verify the archive, prompts, grades and charts
python3 bench.py --csv > grades.csv  # includes the October reviews
python3 bench.py --write             # regenerate all seven charts
```

The script checks the archive and prompt hashes, trial coverage and tool use. It converts both local times to UTC and checks each answer against the exact elapsed minutes. Compare `correct` and `review_correct` in the CSV for October.

</details>

<details>
<summary>Repeat the December run with Codex</summary>

You'll need [macOS Seatbelt](run.py#L24), a signed-in native Codex binary and access to the models. Live calls can cost money.

```sh
python3 run.py gpt-6-luna low
python3 bench.py runs/gpt-6-luna-low.jsonl
```

For all 1,944 calls use `python3 run.py all --cli /path/to/old --cli63 /path/to/new --jobs 32`. I used Codex 0.176.0-alpha.10 except for GPT-6.3 Astra, which used 0.177.1. The names are the model IDs I requested. Access, behaviour and CLI flags can change.

Each call gets a fresh home, an empty workspace and [one instruction](run.py#L35). Only the login and model catalogue carry over. Tools and search are disabled. The archive keeps final answers and ordered item types, omitting private paths and session IDs. The audit allows only agent messages, reasoning and errors (including CLI warnings). One call timed out and succeeded on retry.

</details>

<details>
<summary>What if they can search?</summary>

I only tried low effort in October. With search available GPT-6 Luna got 31/72. In December it got 18/72 on low.

![GPT-6 Luna got 31/72 in October with search available and 18/72 in December without tools. Four models scored higher in October, two tied and one scored higher in December.](charts/search.svg)

October had blinded human review. I used a script in December. The date and the grading both changed, so I can't say how much search helped.

The script marked both [C165](answers.jsonl#L2391) and [C237](answers.jsonl#L2406) right. The human review marked both wrong.

</details>

[MIT licence](LICENSE)
