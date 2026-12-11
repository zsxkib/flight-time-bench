# Flight time bench

How long was the flight if the clocks changed mid-air?

I tested 11 models on 18 flights between Edinburgh and Helsinki. Across 1,944 answers without tools, **114 of the 160 mistakes were off by exactly one hour.**

![Scores by reasoning effort and clock change for 11 GPT models, with a breakdown for GPT-6 Luna, error sizes and paired results with typos](results.svg)

GPT-6.2 Sol and Astra each scored 216/216. GPT-6 Luna scored 18/72 on low effort, 26/72 on medium and 72/72 on high. Dashes mark untested settings.

## Where the hour goes

> If I leave Edinburgh at 10:52 p.m. on 28 March 2026 and land in Helsinki at 4:53 a.m. the next day, how long was my flight?

**3h 01m.** Subtracting Helsinki's two-hour lead gives 4h 01m, but the clocks spring forward during the flight. In UTC, the plane leaves at 22:52 and lands at 01:53 the next day.

## Scoring

The [18 flights](flights.csv) split evenly between directions and across ordinary days, spring changes and autumn changes. On 11 December 2026, I asked each question twice as written and twice with fixed typos, all on one route.

[The grader](bench.py) checks the first bold duration against the exact elapsed minutes. If none is bold, it uses the first duration anywhere. [GPT-6.3 Astra's only miss](answers.jsonl#L1789) starts with 5h 04m and ends with the correct 3h 04m in the same response.

## Verify offline

Python 3.9+ with IANA time zones (install `tzdata` if needed).

```sh
python3 bench.py                     # verify the archive, prompts, grades and charts
python3 bench.py --csv > grades.csv  # include October reviews
python3 bench.py --prompts           # 36 prompts as JSONL, without answers
python3 bench.py --write             # rebuild all five charts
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

<details>
<summary>Compare the grader with human review</summary>

On 7 October 2026, seven models ran at low effort with search available. 229 of 504 answers used it. GPT-6 Luna scored 31/72 under blinded review versus 18/72 in December. The dates and grading differ, so we can't isolate the effect of search.

The grader agrees with 502/504 October labels. Compare `correct` and `review_correct` for `C165` and `C237` in the CSV.

</details>

[MIT licence](LICENSE)
