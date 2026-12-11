# Flight time bench

> If I leave Edinburgh at 10:52 p.m. on 28 March 2026 and land in Helsinki at 4:53 a.m. the next day, how long was my flight?

**3h 01m.** Subtract the usual two-hour gap and you get 4h 01m. But the clocks jump forward mid-flight. In UTC, the plane takes off at 22:52 and lands at 01:53.

**114 of 160 misses were off by exactly one hour.** GPT-6 Luna went from 18/72 on low to 26/72 on medium and 72/72 on high. GPT-6.2 Sol and Astra each scored 216/216.

![Correct answers by reasoning effort, accuracy by clock change, GPT-6 Luna by day and effort, error sizes and paired typo outcomes](results.svg)

11 models · 1,944 answers · no tools · 11 December 2026. Dashes mean untested. The [18 flights](flights.csv) split evenly between directions and across ordinary days, spring changes and autumn changes. Each flight runs twice clean and twice with fixed typos. Treat these as repeated measurements on one route.

**What counts?** Exact minutes from the first bold duration, falling back to the first duration anywhere. Explanations get no grade. The rule can miss self-corrections. [GPT-6.3 Astra’s only miss](answers.jsonl#L1789) starts with 5h 04m and ends with the correct 3h 04m.

## Check every number

Python 3.9+ with IANA time zones (install `tzdata` if missing). No login or network needed.

```sh
python3 bench.py                 # verify the archive, answer key, grades and chart
python3 bench.py --csv > grades.csv
python3 bench.py --prompts       # 36 exact prompts as JSONL, without answers
python3 bench.py --write         # rebuild the five charts
```

[bench.py](bench.py) converts both local times to UTC, checks the original prompt hash and regrades [every answer](answers.jsonl). It rejects missing or duplicate trials and unexpected CLI item types.

<details>
<summary>Run fresh answers</summary>

Each single-setting collection makes up to 72 model calls and can incur charges. Interrupted runs resume from `runs/`. Use a new model label or move the saved file for a fresh sample.

```sh
# Any platform. Your executable receives MODEL EFFORT as arguments.
# It reads one prompt on stdin and writes one plain-text answer to stdout.
python3 run.py my-model low --adapter ./ask
python3 bench.py runs/my-model-low-external.jsonl

# macOS with sandbox-exec, a signed-in native Codex binary and access to the model
python3 run.py gpt-6-luna low
python3 bench.py runs/gpt-6-luna-low.jsonl
```

External adapters run unsandboxed and supply no tool audit. To score your own JSONL, include `model`, `effort`, `case`, `repeat` (1 or 2) and `answer` for every prompt and repeat.

For the full December matrix (1,944 calls), use `python3 run.py all --cli /path/to/old --cli63 /path/to/new --jobs 32`. The original used Codex 0.176.0-alpha.10, with 0.177.1 for GPT-6.3 Astra. Names are requested model IDs. Access, model behavior and CLI flags can change.

</details>

<details>
<summary>Isolation, retries and the October cross-check</summary>

[run.py](run.py) gives each Codex call a fresh home and empty workspace under macOS Seatbelt. It copies only file-based login and model catalog data, disables tools and search, and uses “Answer the user's question.” The archive keeps final answers and ordered item types, omitting private paths and session IDs. Only agent messages, reasoning and errors qualify. Errors include CLI warnings. One December trial timed out without an answer and succeeded on retry.

On 7 October 2026, seven models ran at low effort with search available. 229 of 504 answers used it. GPT-6 Luna scored 31/72 under blinded review versus 18/72 in December. Different dates and grading make this a descriptive comparison. The regex agrees with 502/504 October labels. Search for `C165` and `C237` in the CSV to inspect both disagreements. `correct` is the regex grade and `review_correct` is the October label.

</details>
