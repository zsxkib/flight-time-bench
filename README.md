# Flight Time Bench

[![licence MIT](https://img.shields.io/badge/licence-MIT-blue)](LICENSE) [![python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)](bench.py) [![verifier runs offline](https://img.shields.io/badge/verifier-runs%20offline-brightgreen)](bench.py)

I land 4 minutes before I take off. A flight time benchmark for 11 GPT models, [18 flights](flights.csv) between Helsinki and Edinburgh, 1,944 replies, no tools.

![I land 4 minutes before I take off. Leave Helsinki 2:04 a.m., land Edinburgh 2:00 a.m., 26 October 2025, how long was my flight? GPT-6 Luna got 18/72 right on low reasoning effort, 26/72 on medium and 72/72 on high. 11 GPT models, 1,944 answers, no tools.](charts/card.svg)

GPT-6 Luna got **18/72** right on low reasoning effort. Same questions on high, **72/72**. I ran the benchmark on 11 December 2026.

[Leaderboard](#leaderboard) · [Try it yourself](#try-it-yourself) · [Test your model](#test-your-model) · [Raw answers](answers.jsonl)

## Leaderboard

Scores are correct answers out of 72. A dash means I didn't test that setting.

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

GPT-6.2 Sol and GPT-6.2 Astra both got 216/216. I only ran the GPT-5.6 models on low.

Run `python3 bench.py` to re-grade all 1,944 answers offline and check the charts. You don't need an API key.

## Try it yourself

> If I leave Helsinki at 2:04 a.m. on 26 October 2025 and land in Edinburgh at 2:00 a.m. that day, how long was my flight?

I got all four of these answers. Which would you pick?

**1h 56m** · **2h 56m** · **3h 56m** · **4h 56m**

<details>
<summary>Check your answer</summary>

**2h 56m**. The clocks went back while I was in the air.

| 26 October 2025 | Local time | UTC |
| --- | --- | --- |
| Take off in Helsinki | 02:04 | 23:04 the night before |
| Land in Edinburgh | 02:00 | 02:00 |

I asked each of 27 model and effort combinations twice as written and twice with [typos](#what-if-i-spell-it-fligth). That's 108 replies for this flight. The grader marked 97 right.

[1h 56m](answers.jsonl#L665) · [2h 56m](answers.jsonl#L593) · [3h 56m](answers.jsonl#L451) · [4h 56m](answers.jsonl#L450)

The 1h 56m reply corrected itself to **2h 56m** in the same message. The grader counted the first bold duration.

</details>

> If I leave Edinburgh at 10:52 p.m. on 28 March 2026 and land in Helsinki at 4:53 a.m. the next day, how long was my flight?

![Edinburgh to Helsinki. Subtracting the two-hour time difference gives 4h 01m. The clocks jump forward at 01:00 UTC so only 3h 01m pass.](charts/flight.svg)

Helsinki's two hours ahead of Edinburgh the whole way, but both cities skip an hour mid-flight. In UTC it's 22:52 to 01:53 the next day.

Across all 18 flights, **114 of the 160 misses** were off by exactly an hour.

![9 answers were two hours short, 40 one hour short, 74 one hour long and 29 two hours long. The other 8 missed by different amounts.](charts/errors.svg)

## Would you give it the point?

In **3 of the 160 misses**, the model explicitly wrote “Correction:” and gave the right answer in the same reply. [GPT-6 Sol](answers.jsonl#L665), [GPT-6.1 Terra](answers.jsonl#L1152) and [GPT-6.3 Astra](answers.jsonl#L1789) all did it. That was Astra's only miss.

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

[The grader](bench.py#L87) takes the first bold duration, or the first duration it finds if none is bold. So it scored 5h 04m even though Astra corrected itself to 3h 04m.

</details>

## Is it harder when the clocks go forward or back?

GPT-5.6 Luna got 23/24 right on ordinary days, 10/24 in spring and 17/24 in autumn.

![Accuracy across all tested efforts. GPT-5.6 Luna scored 96%, 42% and 71% on ordinary, spring and autumn flights. GPT-6 Luna scored 74%, 44% and 43%.](charts/clocks.svg)

![GPT-6 Luna got 18/72 on low, 26/72 on medium and 72/72 on high. On autumn flights it went from 2/24 to 5/24 to 24/24.](charts/luna.svg)

## What if I spell it fligth?

> If I leev Helsnki at 2:04 a.m. on 26 October 2025 and landd in Edinbrugh at 2:00 a.m. that day, how long was my fligth?

I paired each question with a version containing the same five typos. Same model, effort, flight and repeat. In 23 pairs only the one with typos got it right.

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

Only GPT models are here so far, so [open an issue](https://github.com/zsxkib/flight-time-bench/issues/new) with your answers file and how you ran it, and results that `bench.py` can grade will go in a Community runs table linking to your issue.

<details>
<summary>Run the prompts through your own script</summary>

```sh
python3 run.py my-model low --adapter ./ask
python3 bench.py runs/my-model-low-external.jsonl
```

[run.py](run.py) calls your executable with `MODEL EFFORT`, sends one prompt on stdin and reads plain text from stdout. It runs unsandboxed without a tool audit and can cost money. It resumes from `runs/` so move the saved file or pick another label to start fresh.

</details>

## Method and limits

On 11 December 2026 I tested 18 flights, half in each direction. Six on ordinary days, six when the clocks went forward and six when they went back. I asked each question twice as written and twice with typos. That's 72 answers per model and effort setting.

[The grader](bench.py#L87) takes the first bold duration, or the first duration it finds if none is bold. It agrees with 502/504 of the October human grades.

I tested GPT models on a single route and ran GPT-5.6 only on low. I asked each prompt just twice.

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

You'll need [macOS Seatbelt](run.py#L21), a signed-in native Codex binary and access to the models. Live calls can cost money.

```sh
python3 run.py gpt-6-luna low
python3 bench.py runs/gpt-6-luna-low.jsonl
```

For all 1,944 calls use `python3 run.py all --cli /path/to/old --cli63 /path/to/new --jobs 32`. I used Codex 0.176.0-alpha.10 except for GPT-6.3 Astra, which used 0.177.1. The names are the model IDs I requested. Access, behaviour and CLI flags can change.

Each call gets a fresh home, an empty workspace and [one instruction](run.py#L32). Only the login and model catalogue carry over. Tools and search are disabled. The archive keeps final answers and ordered item types, omitting private paths and session IDs. The audit allows only agent messages, reasoning and errors (including CLI warnings). One call timed out and succeeded on retry.

</details>

<details>
<summary>What if they can search?</summary>

On 7 October 2026 I tried seven models on low effort with web search available. They used it on 229 of 504 answers.

![GPT-6 Luna got 31/72 in October with search available and 18/72 in December without tools. Four models scored higher in October, two tied and one scored higher in December.](charts/search.svg)

October had blinded human review. December used a script. The dates and grading both changed so this can't tell us how much search helped.

The script agrees with 502/504 human grades. It marked both [C165](answers.jsonl#L2391) and [C237](answers.jsonl#L2406) right. The human review marked both wrong.

</details>

[MIT licence](LICENSE)
