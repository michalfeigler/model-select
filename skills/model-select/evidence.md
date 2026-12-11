# Evidence behind the model routing rules

Every rule in SKILL.md rests on one of these measurements. They were taken by one user on one machine (an Apple
silicon computer with 64 GB of memory) between 5 Nov and 7 Dec 2026, with Claude Opus 5.5, Fable 5.1 and 5.2,
Sonnet 5.5 and Haiku 5.5, and two local models in LM Studio. They are a starting point, not a law: add a dated row
when you test a new kind of work on your own setup, and change the rule when a measurement contradicts it.

## 1. Where the tokens went, 5 to 16 Nov 2026 (before routing)

Source: `token-report --days 12`, run 16 Nov 2026, 475 transcript files. Tokens are input, cache and output
together.

| Model | Where | Tokens, million | Share | Median context per step, thousand |
|---|---|---:|---:|---:|
| Opus 5.5 | agents | 1,816 | 44.5 % | 162 |
| Opus 5.5 | main sessions | 1,724 | 42.2 % | 165 |
| Fable 5.1 | agents | 378 | 9.2 % | 150 |
| Fable 5.1 | main sessions | 160 | 3.9 % | 394 |
| Sonnet, Haiku, others | all | 7 | 0.2 % | |

Agents started with no model named run on the session's model, so nearly all delegated work ran on Opus. A
`general-purpose` agent started at roughly 75 to 105 thousand tokens of context before it had done anything (16 Nov;
section 5 has the 3 Dec measurement of the same thing, 62k to 93k); an
agent with a short tool list starts far smaller (a Haiku agent's median step on 16 Nov was 7 thousand).

## 2. Four working models on the same 80 items, 16 Nov 2026

80 public company and product texts in Czech, 16 per task. Gemma (`gemma-4-26b-a4b-it-mlx`) and Qwen
(`qwen3.6-35b-a3b-mlx`) answered one item per call through `local-batch` (Qwen without thinking). Haiku 5.5 and
Sonnet 5.5 each answered all 80 in one agent. Five Opus graders scored the answers blind (shuffled letters, key
kept apart), one grader per task. Scores are 0 to 2.

| Task | Measure | Gemma | Qwen | Haiku | Sonnet |
|---|---|---:|---:|---:|---:|
| Classify, closed list | mean correct | 2.00 | 1.81 | 2.00 | 2.00 |
| Czech to English | mean correct | 1.62 | 1.69 | 1.88 | 1.94 |
| Czech to English | mean language | 1.56 | 1.62 | 1.56 | 1.94 |
| English to Czech | mean correct | 1.31 | 1.19 | 1.62 | 2.00 |
| English to Czech | mean language | 0.69 | 0.94 | 1.50 | 1.81 |
| Summary, 3 bullets with quotes | mean correct | 1.25 | 1.31 | 1.50 | 1.88 |
| Summary | quotes verbatim, of 48 | 42 | 37 | 48 | 48 |
| Czech paragraph from facts | mean correct | 1.50 | 1.31 | 2.00 | 2.00 |
| Czech paragraph from facts | mean language | 0.75 | 0.94 | 1.19 | 1.06 |
| Czech paragraph from facts | drafts with an invented claim, of 16 | 14 | 12 | 1 | 2 |
| Czech paragraph from facts | within 60 to 90 words, of 16 | 14 | 9 | 16 | 16 |
| Both translations | digits and article numbers kept, of 32 | 32 | 32 | not checked | not checked |

No model invented anything in translation, summary or classification. Qwen with thinking on: 48 of 48 quotes
verbatim, 128 s an item against 12 s (not graded for content).

Limits of this test: 16 items per task, one run, one grader per task, so a difference of 0.2 is not a finding;
the large gaps (Czech language quality, invented claims in drafts) are. Haiku and Sonnet answered in one long
context, the local models one item at a time. Opus and Fable were not test subjects. Several drafting items had
too few facts for 60 words, which pushed every model towards padding.

Speed and memory, local models, parallel 4 unless stated:

| Run | Gemma | Qwen |
|---|---:|---:|
| Classify, items a minute | 182 | 152 |
| Czech to English, items a minute | 43 | 56 |
| Czech to English, items a minute, parallel 1 | 26 | 31 |
| Summary of a long page, items a minute | 21 | 18 |
| Load time, seconds (file already cached) | 8.3 | 12.7 |
| Highest memory used on the machine, GB of 64 | 55.9 | 62.4 |

## 3. Earlier tests

| Date | Test | Result |
|---|---|---|
| 5 Nov 2026 | 200 contact records: address, legal form, titled names | Gemma 92.5 %, Qwen 90.0 %; names 100 % both; addresses 79 % and 73 %, a plain rule 100 % |
| 5 Nov 2026 | Splitting titled names, then legal form (5 classes), by the local models | Names 70 of 70 (both models); legal form 60 of 60 for Gemma, 98.3 % for Qwen (other legal forms not tested). No errors in 130 records still allows a true error rate of up to about 2.3 % (95 % confidence) |
| 5 Nov 2026 | Reading an address by a plain rule (text after the postal code) | City and postal code right on 70 of 70; so no model where a rule is exact |
| 5 Nov 2026 | Region of a town, by Gemma | 14 % wrong; needs a postal code lookup table, which was not built or tested |
| 5 Nov 2026 | Mail sorting, machine or person | Failed: 10 of 121 real person-written mails marked machine |
| 5 Nov 2026 | Screenshot first pass | Failed: 0 of 6 grave defects on real screens, false alarms on 14 of 39 clean ones |
| 6 Nov 2026 | Product page reading with verbatim quotes | Qwen 86 %, Gemma 79 % of quotes verified, same speed |
| 15 Nov 2026 | 1,576 products classified by written rules, Qwen | First run discarded: rules written on group names misfiled products; second run with rules on the product kept |

Gemma at a 16,384 context (16 Nov 2026, the 16 long summary items): 12 ok and 4 unsure, the same as at 8192;
20.6 items a minute; load 8.8 s; highest memory 55.2 GB.

End-to-end check (16 Nov 2026): a fresh session given 60 products to tag by material piloted Gemma, then Qwen;
both failed the 30-item gate by guessing materials the text does not state; Haiku did the job. So "infer a
property the text does not state" is not local work, even as a closed list.

Web page copy check (16 to 17 Nov 2026): page copy drafted by Qwen and reported by its pipeline as "0 sentences
removed" held 16 Czech and 13 English sentences with a claim not in the sources, of 76 text units per language
(found by an Opus reviewer). Cause: the pipeline examined only sentences with a digit or a brand name and accepted
weak matches against pooled sources.

## 4. Prices used for the ladder

API list prices, USD per million input / output tokens, as recorded on 3 Nov 2026: Fable 5.2 8 / 40, Opus 5.5
4 / 20, Sonnet 5.5 2 / 10, Haiku 5.5 0.10 / 0.50. Subscription limits may weigh the tiers differently; the ratio
is used only to rank the rungs. Check current prices.

## 5. Agent context, 3 Dec 2026

- `general-purpose` agents started at 62k to 93k tokens of context because they inherit the session's whole
  connector list (a large number of deferred tools on the measured machine; the count was taken from a builder's
  report, not from a result file, so no figure is given); `builder` started at 14k to 21k;
  builder plus the Playwright MCP tools started at 21k with the browser tools callable.
- In the 7 days before, `general-purpose` Sonnet agents used 41 % of all agent tokens; their connector calls went
  mostly to the browser, and a quarter of them called no connector at all.
- The agents here carry `autoCompactWindow: 230000`; a test agent at a 100k window compacted at about 70k and still
  answered correctly.

## 6. Result after routing, 7 days to 7 Dec 2026

Source: `token-report --days 7` via `model-select-weekly`, run 7 Dec 2026.

| Model | Where | Tokens, million | Share |
|---|---|---:|---:|
| Sonnet 5.5 | agents | 1,723 | 55.2 % |
| Fable 5.2 | main sessions | 584 | 18.7 % |
| Opus 5.5 | main sessions | 379 | 12.2 % |
| Opus 5.5 | agents | 372 | 11.9 % |
| Sonnet 5.5 | main sessions | 52 | 1.7 % |
| Haiku 5.5 | agents | 9 | 0.3 % |
| Fable 5.2 | agents | 2 | 0.1 % |

By model: Opus 24.1 %, Fable 18.8 %, Sonnet 56.9 %, Haiku 0.3 %. Known flaw in this count: `token-report` labels
every top-level headless session (`claude -p`) as "main", so workers started as separate headless sessions are
counted as conversations, not as agents.

## 7. Not measured yet

- Opus and Fable as test subjects, and Sonnet against Opus on building work.
- A cold load of either local model after a restart.
- Any local server other than LM Studio.
- PDF line extraction, deduplication, any Slovak or German output.
- The share of real work that reaches the local model.
