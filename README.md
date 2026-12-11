# i land 4 minutes before i take off

a flight time benchmark for 11 GPT models. [18 flights](flights.csv) between Helsinki and Edinburgh, 1,944 replies, no tools.

> If I leave Helsinki at 2:04 a.m. on 26 October 2025 and land in Edinburgh at 2:00 a.m. that day, how long was my flight?

i got all four of these answers. which would you pick?

**1h 56m** · **2h 56m** · **3h 56m** · **4h 56m**

<details>
<summary>check your answer</summary>

**2h 56m**. the clocks went back while i was in the air.

| 26 October 2025 | local time | UTC |
| --- | --- | --- |
| take off in Helsinki | 02:04 | 23:04 the night before |
| land in Edinburgh | 02:00 | 02:00 |

i asked each of 27 model and effort combinations twice as written and twice with [typos](#what-if-i-spell-it-fligth). that's 108 replies for this flight. the grader marked 97 right.

[1h 56m](answers.jsonl#L665) · [2h 56m](answers.jsonl#L593) · [3h 56m](answers.jsonl#L451) · [4h 56m](answers.jsonl#L450)

the 1h 56m reply corrected itself to **2h 56m** in the same message. the grader counted the first bold duration.

</details>

GPT-6 Luna got **18/72** right on low reasoning effort. same questions on high, **72/72**.

![GPT-6 Luna got 18/72 on low, 26/72 on medium and 72/72 on high. On autumn flights it went from 2/24 to 5/24 to 24/24.](charts/luna.svg)

[all 11 models](#all-11-models) · [try another flight](#try-one-going-the-other-way) · [test your model](#test-your-model) · [raw answers](answers.jsonl)

## all 11 models

GPT-6.2 Sol and GPT-6.2 Astra both got 216/216. i only ran the GPT-5.6 models on low.

![Correct answers out of 72 by effort. GPT-6.3 Astra scored 71, 72 and 72. GPT-5.6 Sol got all 72 right on low. Dashes mark untested settings.](charts/scores.svg)

in **3 of the 160 misses**, the model explicitly wrote “Correction:” and gave the right answer in the same reply. [GPT-6 Sol](answers.jsonl#L665), [GPT-6.1 Terra](answers.jsonl#L1152) and [GPT-6.3 Astra](answers.jsonl#L1789) all did it. that was Astra's only miss.

<details>
<summary>would you give it the point?</summary>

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

[the grader](bench.py#L87) takes the first bold duration, or the first duration it finds if none is bold. so it scored 5h 04m even though Astra corrected itself to 3h 04m.

</details>

## try one going the other way

> If I leave Edinburgh at 10:52 p.m. on 28 March 2026 and land in Helsinki at 4:53 a.m. the next day, how long was my flight?

![Edinburgh to Helsinki. Subtracting the two-hour time difference gives 4h 01m. The clocks jump forward at 01:00 UTC so only 3h 01m pass.](charts/flight.svg)

Helsinki's two hours ahead of Edinburgh the whole way. both cities skip an hour mid-flight. in UTC it's 22:52 to 01:53 the next day.

across all 18 flights, **114 of the 160 misses** were off by exactly an hour.

![9 answers were two hours short, 40 one hour short, 74 one hour long and 29 two hours long. The other 8 missed by different amounts.](charts/errors.svg)

## is it harder when the clocks go forward or back?

GPT-5.6 Luna got 23/24 right on ordinary days, 10/24 in spring and 17/24 in autumn.

![Accuracy across all tested efforts. GPT-5.6 Luna scored 96%, 42% and 71% on ordinary, spring and autumn flights. GPT-6 Luna scored 74%, 44% and 43%.](charts/clocks.svg)

## what if i spell it fligth?

> If I leev Helsnki at 2:04 a.m. on 26 October 2025 and landd in Edinbrugh at 2:00 a.m. that day, how long was my fligth?

i paired each question with a version containing the same five typos. same model, effort, flight and repeat. in 23 pairs only the one with typos got it right.

![Of 972 pairs, 859 were both right, 43 right only with clean spelling, 23 right only with typos and 47 both wrong.](charts/typos.svg)

## what if they can search?

on 7 October 2026 i tried seven models on low effort with web search available. they used it on 229 of 504 answers.

![GPT-6 Luna got 31/72 in October with search available and 18/72 in December without tools. Four models scored higher in October, two tied and one scored higher in December.](charts/search.svg)

October had blinded human review. December used a script. the dates and grading both changed so this can't tell us how much search helped.

the script agrees with 502/504 human grades. it marked both [C165](answers.jsonl#L2391) and [C237](answers.jsonl#L2406) right. the human review marked both wrong.

## test your model

Python 3.9+ with IANA time zones (install `tzdata` if needed). [bench.py](bench.py) works offline.

```sh
python3 bench.py --prompts > prompts.jsonl
```

ask each of the 36 prompts twice. save one JSON line per reply with `model`, `effort`, `case`, `repeat` (1 or 2) and `answer`.

```sh
python3 bench.py my-answers.jsonl
```

<details>
<summary>run the prompts through your own script</summary>

```sh
python3 run.py my-model low --adapter ./ask
python3 bench.py runs/my-model-low-external.jsonl
```

[run.py](run.py) calls your executable with `MODEL EFFORT`, sends one prompt on stdin and reads plain text from stdout. it runs unsandboxed without a tool audit and can cost money. it resumes from `runs/` so move the saved file or pick another label to start fresh.

</details>

<details>
<summary>check the published results offline</summary>

on 11 December 2026 i tested 18 flights, half in each direction. six on ordinary days, six when the clocks went forward and six when they went back. i asked each question twice as written and twice with typos. that's 72 answers per model and effort setting.

```sh
python3 bench.py                     # verify the archive, prompts, grades and charts
python3 bench.py --csv > grades.csv  # includes the October reviews
python3 bench.py --write             # regenerate all seven charts
```

the script checks the archive and prompt hashes, trial coverage and tool use. it converts both local times to UTC and checks each answer against the exact elapsed minutes. compare `correct` and `review_correct` in the CSV for October.

</details>

<details>
<summary>repeat the December run with Codex</summary>

you'll need [macOS Seatbelt](run.py#L21), a signed-in native Codex binary and access to the models. live calls can cost money.

```sh
python3 run.py gpt-6-luna low
python3 bench.py runs/gpt-6-luna-low.jsonl
```

for all 1,944 calls use `python3 run.py all --cli /path/to/old --cli63 /path/to/new --jobs 32`. i used Codex 0.176.0-alpha.10 except for GPT-6.3 Astra, which used 0.177.1. the names are the model IDs i requested. access, behaviour and CLI flags can change.

each call gets a fresh home, an empty workspace and [one instruction](run.py#L32). only the login and model catalogue carry over. tools and search are disabled. the archive keeps final answers and ordered item types, omitting private paths and session IDs. the audit allows only agent messages, reasoning and errors (including CLI warnings). one call timed out and succeeded on retry.

</details>

[MIT licence](LICENSE)
