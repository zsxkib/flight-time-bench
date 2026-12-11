# Method and limits

On 7 October 2026 I tried seven GPT models with web search on. They searched the web for 229 of their 504 replies.

On 11 December 2026 I tried 11 GPT models without tools at low, medium and high effort (GPT-5.6 on low only).

Half the [18 flights](flights.csv) went each way. Six were on ordinary days, six when the clocks went forward and six when they went back. I asked each question twice as written and twice with typos. That's 72 answers per setting.

GPT-6.2 Sol and GPT-6.2 Astra both got 216/216.

[The grader](bench.py#L24) takes the first bold duration or, failing that, the first duration. It agreed with 502/504 human grades from October.

<details>
<summary>Check the published results offline</summary>

Python 3.9+ with IANA time zones (install `tzdata` if needed).

```sh
python3 bench.py                     # verify the archive, prompts, grades and charts
python3 bench.py --csv > grades.csv  # includes the October reviews
python3 bench.py --write             # regenerate all seven charts
```

It checks hashes, trial coverage and tool use, converts local times to UTC and grades exact minutes. Compare `correct` and `review_correct` for October.

</details>

<details>
<summary>Repeat the December run with Codex</summary>

Requires [macOS Seatbelt](run.py#L24), native Codex login and model access. Calls can cost money.

```sh
python3 run.py gpt-6-luna low
python3 bench.py runs/gpt-6-luna-low.jsonl
```

For all 1,944 calls use `python3 run.py all --cli /path/to/old --cli63 /path/to/new --jobs 32`. I used Codex 0.176.0-alpha.10 except for GPT-6.3 Astra (0.177.1). Requested IDs, access and behaviour can change.

Each call gets a fresh home, empty workspace and [one instruction](run.py#L35). Only login and model catalogue carry over. The audit allows only agent messages, reasoning and errors. I saved answers and ordered item types. One call timed out and succeeded on retry.

</details>

<details>
<summary>What if they can search?</summary>

![GPT-6 Luna got 31/72 with search and 18/72 without tools.](charts/search.svg)

October had blinded human review. I used a script in December. Date and grading changed, so I can't say how much search helped.

The script marked [C165](answers.jsonl#L2391) and [C237](answers.jsonl#L2406) right. Human reviewers marked both wrong.

</details>

## Would you give it the point?

In 3 of the 160 misses the model corrected itself. [GPT-6 Sol](answers.jsonl#L665) changed 1h 56m to 2h 56m in the quiz. [GPT-6.1 Terra](answers.jsonl#L1152) and [GPT-6.3 Astra](answers.jsonl#L1789) also lost the point. That was Astra's only miss.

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

[The grader](bench.py#L24) counted 5h 04m. Astra corrected it to 3h 04m.

## Is it harder when the clocks go forward or back?

> If I leave Edinburgh at 10:52 p.m. on 28 March 2026 and land in Helsinki at 4:53 a.m. the next day, how long was my flight?

![On ordinary, spring and autumn flights GPT-5.6 Luna scored 96%, 42% and 71%. GPT-6 Luna scored 74%, 44% and 43%.](charts/clocks.svg)

## What if I spell it fligth?

> If I leev Helsnki at 2:04 a.m. on 26 October 2025 and landd in Edinbrugh at 2:00 a.m. that day, how long was my fligth?

I paired replies by model, effort, flight and repeat. Of 972 pairs, 859 were both right, 43 right only with clean spelling, 23 right only with typos and 47 both wrong.

## Answer format

Save one JSON line per reply with `model`, `effort`, `case`, `repeat` (1 or 2) and `answer`.

### Run the prompts through your own script

```sh
python3 run.py my-model low --adapter ./ask
python3 bench.py runs/my-model-low-external.jsonl
```

[run.py](run.py) passes `MODEL EFFORT` to your executable. One prompt on stdin, plain text on stdout. Unsandboxed, unaudited calls can cost money.

It resumes from `runs/`. Change labels to restart.
