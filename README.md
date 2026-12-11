# Flight time bench

> If I leave Edinburgh at 10:52 p.m. on 28 March 2026 and land in Helsinki at 4:53 a.m. the next day, how long was my flight?

![The Edinburgh to Helsinki flight looks like 4h 01m after subtracting two hours. It takes 3h 01m because the clocks spring forward mid-flight.](charts/flight.svg)

Helsinki is two hours ahead, so the quick answer is **4h 01m**. But at 01:00 UTC both cities skip an hour. In UTC, the plane leaves at 22:52 and lands at 01:53 the next day. That's **3h 01m**.

## How far off were the answers?

I asked 11 models about [18 flights](flights.csv) between Edinburgh and Helsinki. Across 1,944 answers without tools, **114 of the 160 mistakes were off by exactly one hour.**

![9 answers were two hours short, 40 one hour short, 74 one hour long and 29 two hours long. The other 8 missed by different amounts.](charts/errors.svg)

## GPT-6 Luna went from 18/72 to 72/72

On low effort, Luna got just 2 of 24 autumn answers right. On high, it got every answer right, including all the spring and autumn clock changes.

![GPT-6 Luna scored 18/72 on low effort, 26/72 on medium and 72/72 on high. Green squares show correct answers.](charts/luna.svg)

## All 11 models

GPT-6.2 Sol and Astra each scored **216/216**. I tested the GPT-5.6 models on low effort only.

![Correct answers out of 72 by model and effort. GPT-6.3 Astra scored 71, 72 and 72. Dashes mark untested settings.](charts/scores.svg)

[GPT-6.3 Astra's only miss](answers.jsonl#L1789) starts with 5h 04m and ends with the correct 3h 04m. [The grader](bench.py) takes the first bold duration, or the first duration anywhere if none is bold.

## Spring or autumn?

GPT-5.6 Luna got 23 of 24 right on ordinary days. When the clocks went back it got 17 right. When they went forward it got 10.

![Accuracy by clock change across tested efforts. GPT-5.6 Luna scored 96% on ordinary days, 42% in spring and 71% in autumn. GPT-6 Luna scored 74%, 44% and 43%.](charts/clocks.svg)

## What if I write “fligth” instead of “flight”?

I paired each clean prompt with a version containing the same five typos, matching the model, effort, flight and repeat. In 43 pairs only the clean version got a correct answer. In 23 it went the other way.

![Of 972 pairs, 859 were both right, 43 right only with clean spelling, 23 right only with typos and 47 both wrong.](charts/typos.svg)

## Web search vs. no tools

On 7 October 2026, seven models ran at low effort with search available. They used it on 229 of 504 answers. GPT-6 Luna scored **31/72** under blinded human review that day and **18/72** without tools in December. The dates and grading differ, so we can't isolate the effect of search.

![October and December scores out of 72 at low effort. Four models scored higher in October, two tied and GPT-5.6 Terra scored higher in December.](charts/search.svg)

The grader agrees with 502/504 October labels. Compare `correct` and `review_correct` for `C165` and `C237` in the CSV.

## Scoring

The 18 flights split evenly between directions and across ordinary days, spring changes and autumn changes. On 11 December 2026, I asked each question twice as written and twice with fixed typos. That's 72 answers per model and effort setting. The grader checks each duration against the exact elapsed minutes.

## Verify offline

Python 3.9+ with IANA time zones (install `tzdata` if needed).

```sh
python3 bench.py                     # verify the archive, prompts, grades and charts
python3 bench.py --csv > grades.csv  # include October reviews
python3 bench.py --prompts           # 36 prompts as JSONL, without answers
python3 bench.py --write             # rebuild all seven charts
```

The script converts local times to UTC, regrades [every answer](answers.jsonl) and checks hashes, trial coverage and tool use.

<details>
<summary>Test another model</summary>

[run.py](run.py) makes up to 72 calls per setting and may incur charges. It resumes from `runs/`. Move the saved file or change the model label for a fresh sample.

```sh
python3 run.py my-model low --adapter ./ask
python3 bench.py runs/my-model-low-external.jsonl
```

Your executable receives `MODEL EFFORT`, reads one prompt from stdin and writes plain text to stdout. External adapters run unsandboxed without a tool audit.

For your own JSONL, include `model`, `effort`, `case`, `repeat` (1 or 2) and `answer` for every prompt and repeat.

</details>

<details>
<summary>Repeat the December run</summary>

Requires [macOS Seatbelt](run.py#L21), a signed-in native Codex binary and model access.

```sh
python3 run.py gpt-6-luna low
python3 bench.py runs/gpt-6-luna-low.jsonl
```

For all 1,944 calls, use `python3 run.py all --cli /path/to/old --cli63 /path/to/new --jobs 32`.

I used Codex 0.176.0-alpha.10 except for GPT-6.3 Astra, which used 0.177.1. Names are requested model IDs. Access, behaviour and CLI flags can change.

Each call gets a fresh home, an empty workspace and [one instruction](run.py#L32). Only the login and model catalogue carry over. Tools and search are disabled. The archive keeps final answers and ordered item types, omitting private paths and session IDs. The audit permits only agent messages, reasoning and errors, including CLI warnings. One call timed out and succeeded on retry.

</details>

[MIT licence](LICENSE)
