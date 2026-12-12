# Flight Time Bench

![The Helsinki gate board shows GPT-6 Luna got 18/72 right with thinking set to low and 72/72 on high.](charts/gate.gif)

I’m at the airport. I ask GPT how long my flight is.

I turn the thinking down to save tokens. My flight gets two hours longer.

So I tried 18 flights on 11 models.

<details>
<summary>GPT-6 Luna · low, medium and high</summary>

![Helsinki 02:04 to Edinburgh 02:00, 26 October 2025. GPT-6 Luna scored 18/72 on low, 26/72 on medium and 72/72 on high.](charts/card.svg)

</details>

## I land 4 minutes before I take off

> If I leave Helsinki at 2:04 a.m. on 26 October 2025 and land in Edinburgh at 2:00 a.m. that day, how long was my flight?

Which one would you pick? I got all four back.

1h 56m · 2h 56m · 3h 56m · 4h 56m

<details>
<summary>Check your answer</summary>

**2h 56m**. The clocks went back while I was in the air.

GPT-6 Luna gave me [4h 56m on low](answers.jsonl#L449) and [2h 56m on high](answers.jsonl#L593).

| 26 October 2025 | Local | UTC |
| --- | --- | --- |
| Helsinki | 02:04 | 23:04 the night before |
| Edinburgh | 02:00 | 02:00 |

108 replies, 97 marked right.

[1h 56m](answers.jsonl#L665) · [2h 56m](answers.jsonl#L593) · [3h 56m](answers.jsonl#L451) · [4h 56m](answers.jsonl#L450)

</details>

<br>

![GPT-6 Luna scored 18, 26 and 72 out of 72. See the table below for all 11.](charts/scores.svg)

I asked twice with clean spelling and twice with typos. That’s 72 answers per setting.

<details>
<summary>Scores as text</summary>

A dash means I didn't test that setting.

| Model | Low | Medium | High |
| --- | ---: | ---: | ---: |
| GPT-6.3 Astra | 71 | 72 | 72 |
| GPT-6.2 Astra | 72 | 72 | 72 |
| GPT-6.2 Sol | 72 | 72 | 72 |
| GPT-6.1 Sol | 72 | 72 | 71 |
| GPT-6.1 Terra | 50 | 70 | 70 |
| GPT-6 Astra | 71 | 72 | 72 |
| GPT-6 Sol | 68 | 72 | 72 |
| GPT-6 Luna | 18 | 26 | 72 |
| GPT-5.6 Sol | 72 | – | – |
| GPT-5.6 Terra | 67 | – | – |
| GPT-5.6 Luna | 50 | – | – |

</details>

<br>

![GPT-6 Luna out of 24 on ordinary, spring and autumn flights. Low scored 12, 4 and 2, medium 17, 4 and 5, high 24, 24 and 24.](charts/luna.svg)

On low, Luna got just 2 of 24 right when the clocks went back.

<br>

![Edinburgh to Helsinki. Subtracting the two-hour time difference gives 4h 01m. The clocks jump forward at 01:00 UTC so only 3h 01m pass.](charts/flight.svg)

In spring, both cities skipped an hour mid-flight.

<br>

![9 answers were two hours short, 40 one hour short, 74 one hour long and 29 two hours long. The other 8 missed by different amounts.](charts/errors.svg)

114 of the 160 misses were off by exactly an hour.

<br>

## Test your model

```sh
python3 bench.py                            # re-grade 1,944 answers offline
python3 bench.py --prompts > prompts.jsonl  # write 36 prompts
python3 bench.py my-answers.jsonl           # grade your model
```

Ask each prompt twice and [open an issue](https://github.com/zsxkib/flight-time-bench/issues/new) with your [answers file](METHOD.md#answer-format).

<br>

11 GPT models only, 18 flights, one route, 1,944 answers, no tools. 11 December 2026.

[Method and limits](METHOD.md) · [Raw answers](answers.jsonl) · [MIT licence](LICENSE)
