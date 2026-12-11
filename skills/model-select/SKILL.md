---
name: model-select
description: Decides which model does each piece of work, on objective tests: plain code, an optional local model (zero Claude tokens), or a Claude tier (Haiku scout, Sonnet builder, Opus, Fable architect). Load it at the start of any task that will take more than a few steps, and always before delegating to an agent, starting a builder, or processing 30 or more similar items (classify, extract, translate, tag, summarise, draft). Also when the person types /model-select, asks which model to use, or asks about token use or the local model.
---

# Model-Select: which model does what

Every piece of work goes to the cheapest rung that passes its acceptance check. The main session (usually Opus)
plans, briefs, checks and writes what outside readers will read; it hands everything else down. Routing is decided
by the tests below, not by feel, and the person is not asked which model to use.

Why this exists: an agent started with no model named runs on the session's model. In the measurement this skill
was built from, that put 86.7 % of all tokens on Opus and 0.2 % on Sonnet, Haiku and others together (details in `evidence.md`).

Installed paths (set by the installer): scripts in `__MS_HOME__/bin/`, logs in `__MS_HOME__/logs/`, agents in
`__CLAUDE_DIR__/agents/`.

## The ladder

| Rung | Who | List price, Haiku = 1 | Starts it |
|---|---|---:|---|
| 0 | Plain code: rule, regex, SQL, lookup table | 0 | a script |
| 1 | Local model (optional, see below) | 0 | `__MS_HOME__/bin/local-batch`, or agent `batch-runner` |
| 2 | Haiku | 1 | agent `scout` |
| 3 | Sonnet | 20 | agent `builder` (or `builder-browser`) |
| 4 | Opus | 40 | the main session; agent `reviewer` |
| 5 | Fable | 80 | agent `architect` |

Price is the API list price per token as recorded on 3 Nov 2026 (Haiku 0.10 / 0.50, Sonnet 2 / 10, Opus 4 / 20,
Fable 8 / 40 USD per million input / output tokens). On a subscription, read it as the ratio in which the tiers use
up the limit, not as money. Check current prices before relying on the ratio. The Haiku price recorded then holds for prompts up to 100K
tokens; beyond that it is higher (0.50 / 2.50), so the ratio overstates the gap for long prompts.

**Without a local model** (no OpenAI-compatible server on this machine, or `local-batch status` says it is not
reachable), rung 1 does not exist: bulk work that would have gone there goes to `scout` for closed lists and
extraction, and to `builder` for translation and summaries. Every other rung works the same.

## The five questions, in order

Take each piece of work (not the whole task) through these. Stop at the first yes.

1. **Can plain code do it exactly?** A rule, a regex, a join, a lookup table. Then write the code. A model is
   never used where a rule is exact (measured: a text-after-postal-code rule read 70 of 70 addresses; the local
   models read 73 % and 79 %).
2. **Is it bulk and checkable?** All four must hold:
   - 30 or more similar items, or the same question asked of many texts;
   - each item fits the model's context (see "Which local model");
   - no tools and no steps: one text in, one structured answer out;
   - the answer can be checked by code (closed list, schema, verbatim quote, digits preserved, recomputed
     figure), or a wrong answer is cheap and a sample check is enough.
   Then it goes to the **local model**, through the procedure below, if one is configured. This also holds inside
   a builder's task: the builder builds, the local model reads.
3. **Is it a lookup or a mechanical step with no judgement call?** Find a file or record, read a page or a log
   and report, run an existing script, convert a format, count. Then **scout** (Haiku).
4. **Is it building to a brief whose result can be checked?** Code to a spec, a pipeline, tests and fixes,
   research with sources, a document assembled from given facts. Then **builder** (Sonnet). If you cannot write
   the acceptance check into the brief, the piece is not ready to hand down: it is question 5.
5. **Otherwise it stays on the main session** (Opus): deciding what to do, vague or conflicting goals, anything an
   outside reader will read, writes to live production data, the review of everything handed down, and talking to
   the person.

**Fable is an escalation, not a rung to route to.** Call `architect` when one of these is true, and only for the
thinking, never for the building:
- a design or plan that is expensive to undo: a new system, a data model, the split of a job that will run more
  than about 3 builders;
- a bug or a result that two attempts on Opus did not solve;
- the last check of a deliverable where an error costs real money or a contract, after the reviewer has passed it.

## Hard limits (measured, do not re-try without a new test)

| Work | Rule | Evidence |
|---|---|---|
| Sorting mail (machine or person, relevant or not) | Never local | 10 of 121 real person-written mails marked as machine |
| Screenshots, layout and design checks | Never local; Opus or Sonnet check agent in a fresh context | 0 of 6 grave defects found on real screens |
| Facts from world knowledge (region of a town, who owns what) | Never local; use a table or a source | 14 % wrong regions, far-off guesses |
| Inferring a property the text does not state (material, use, owner) | Not local, even as a closed list; Haiku or higher, with "cannot tell" allowed | both local models failed the 30-item gate by guessing |
| Anything where one missed item is a failure | Not local, not Haiku | a sample check cannot prove zero misses |
| Text an outside reader will read | Sonnet may draft from fixed sources; Opus reads every sentence before it goes anywhere; never a local draft | local drafts invented claims in 26 of 32 |
| Text for a reader in a language the local model writes poorly (measured: Czech) | Never local | language score 0.7 to 0.9 of 2 |
| Sending, publishing, deleting | No tier decides this; the person confirms | |

## Which local model (optional)

The local tier needs an OpenAI-compatible server on this machine (LM Studio was used for every measurement here;
others may work but were not tested). Models and the server address are set in `__MS_HOME__/local-models.json`.
The measurements used two models, Gemma (`gemma-4-26b-a4b-it-mlx`) and Qwen (`qwen3.6-35b-a3b-mlx`), on a
64 GB machine where only one fitted in memory at a time. With the LM Studio command line (`lms`) present,
`local-batch` swaps models, holds a lock and puts the default model back afterwards; without it, `local-batch`
uses whatever model the server has loaded and swaps nothing.

| Work | Model | Evidence |
|---|---|---|
| Closed-list classification by written rules | Gemma (about 180 items a minute) | 16 of 16 right, same as Haiku and Sonnet |
| Splitting names, legal form (5 classes), other short field work | Gemma | 70 of 70 and 60 of 60 |
| Translation into English for internal use (reading, triage, working files) | Gemma or Qwen | correct 1.6 to 1.7 of 2 against Sonnet 1.9; nothing invented; all digits kept |
| Summary or extraction from a long page, with verbatim quotes | Gemma first; Qwen if the pilot fails; always `--verbatim` | quotes verbatim 42 and 37 of 48 (Haiku and Sonnet 48 of 48); correct 1.3 of 2 against Sonnet 1.9 |
| The same, when every quote must be right and time does not matter | Qwen with `--think`, parallel 2 | 48 of 48 quotes, but 128 s an item against 12 s |
| Text over about 20,000 characters per item | Gemma with `--context 16384`; Qwen as second try | 16 long pages, same result as at 8192 |
| **Text a person will read, in a language the model writes poorly** | **Not local.** Sonnet drafts, Opus finishes | into Czech: language 0.7 and 0.9 of 2 (Sonnet 1.8, Haiku 1.5) |
| **Free drafting of copy from facts** | **Not local.** | invented claims in 14 and 12 of 16 drafts (Haiku 1, Sonnet 2) |

Start every pilot on the resident default model: it needs no swap. The two models were level on every task
measured, so the second model is the second try, not the default. Qwen under a schema does not think; `--think`
turns thinking on and costs about 11 times the time (128 s an item against 12 s, `evidence.md` section 2).

Anything not in the table is untested on your models: run the pilot gate and pick by the result, then add the row
to `evidence.md` in this folder.

## Local batch procedure

1. **Items file.** JSONL, one item per line: `{"id": "...", "text": "..."}`. Data stays on this machine; the
   only network call is to the local server.
2. **Task and schema.** `task.txt`: one narrow instruction, with the rules written out and "answer unsure if you
   cannot tell" where the schema allows it. `schema.json`: a strict JSON schema; closed lists as `enum`;
   every extracted fact with a `quote` field when it must be traceable.
3. **Pilot, 30 items:**
   `__MS_HOME__/bin/local-batch run --model <name> --task task.txt --schema schema.json --in pilot.jsonl --out pilot_out.jsonl [--verbatim quote] --sample 30`
4. **Pilot gate.** A Claude tier reads the 30 answers against their inputs (scout for closed-list answers,
   the main session for anything written). Pass: no invented value, at most 1 wrong in 30, and at most 10 %
   `unsure`. Fail: fix the task wording once and re-pilot; if it fails again, try the other local model; if that
   fails, the work moves up one rung (scout for closed lists and extraction, builder for translation and
   summaries) and the failure is logged.
5. **Full run** with the same command on the full file. It is resumable; run it in tmux or similar if it will
   take more than 10 minutes. `local-batch status` shows what is loaded.
6. **Acceptance.** `unsure` and `error` items go up one rung or to the person, never guessed. Then by destination:
   - internal working data: a random sample of 20, or 5 % up to 50; accept at 1 wrong or fewer per 20;
   - a field an outside reader can see, or a write to a production system: every fact checked by code against its
     source (verbatim quote, article number, digits), plus the sample; anything code cannot check is read by Opus;
   - a code check that only tests figures and names does not check prose. Text is verified only when every
     sentence is tied to one specific source passage on the same subject; a sentence with no figure is still a
     claim (measured: a pipeline reported 0 unsupported sentences where a reviewer found 29);
   - zero wrong in 30 still allows a true error rate of about 10 %, and zero in 130 about 2.3 %: size the sample
     to what an error costs.
7. **Log it:** `__MS_HOME__/bin/route-log add --task <kind> --model <name> --items N --outcome accepted|escalated|failed --note "sample 20, 0 wrong"`.

For one or two items, do not start a batch: answer them on the tier you are on. For a single short closed-list
question inside a script, `__MS_HOME__/bin/local-model classify` (one item at a time) exists.

## Handing work to a Claude tier

Use the Agent tool with `subagent_type` `scout`, `builder`, `builder-browser`, `batch-runner`, `reviewer` or
`architect`. Their model is fixed in `__CLAUDE_DIR__/agents/`, and their tool list is short, so they start with a
small context. When a task needs a connector (an MCP server) inside the agent that no lean agent carries, use
`general-purpose` and pass `model: "sonnet"` (or `"haiku"`) explicitly: an agent with no model named inherits the
session's model, which is how 44.5 % of all tokens in the baseline went to Opus agents.

**Browser work and connectors.** When the agent needs a browser (open a page, click, screenshot, console), use
`builder-browser`: builder plus the Playwright MCP tools, about 21k of context at the start in the measurement. A
task that needs no connector is a `builder`'s. `general-purpose` is the last resort, only when the agent needs a
connector no lean agent carries, and always with `model` named: it inherits the session's whole connector list and
carried 62k to 93k of context on every step in the measurement.

A brief has five parts, and is short because the agent reads files itself: the goal and what done looks like;
the files and sources to read; what is already ruled out; the acceptance check the agent must run; the form of
the report. One task per agent. For a bug, add: find the cause, not a workaround.

**Moving up and down.**
- An agent that reports "needs a higher tier", or whose result fails its acceptance check, is not re-run on the
  same tier with the same brief. Go up one rung and give the new agent the failure as evidence.
- Two failures on Opus: `architect` for the diagnosis, then back down to a builder for the fix.
- A rung that passed the same kind of work three times in `route-log report` keeps it. A kind of work that
  failed twice on a rung is moved up in `evidence.md`, so the next session does not try again.

## Who checks whom

| Work done by | Checked by | How |
|---|---|---|
| Plain code | the tier that wrote it | run on real data, count rows in and out |
| Local model | code first, then a sample by scout or the main session | the acceptance step above |
| scout | the main session | read the report against its cited source; no separate agent |
| builder | the main session; `reviewer` when the result is seen by outside readers, writes to live data, or touches money or law | the brief's acceptance check, run again |
| the main session (Opus) | `reviewer` in a fresh context for anything outward-facing; the person for sends | never self-review as the last check |
| architect | the main session | the plan is a proposal; the main session decides, and the person decides what is theirs |

Screen and design checks run in a short-lived agent, because screenshots bloat a context.

## Keeping the main session cheap

Routing down is half of it. The other half is the main session's own context, since every step rereads all of it.
- More than about 10 tool calls of reading or searching for one answer: send a scout, keep the answer.
- More than about 10 tool calls of editing and running: send a builder.
- Never read a large file, a transcript, or a batch output into the main session; ask for counts and a sample.
- Hand over to a fresh session at about 300k tokens of context. The agents here carry `autoCompactWindow: 230000`
  so they compact near 200k; that limits the cost, it does not write a handover note.

## Review on evidence

- `__MS_HOME__/bin/route-log report` shows, per kind of work and model, how often the result was accepted or had
  to go up a rung.
- `__MS_HOME__/bin/model-select-weekly` (run it weekly, for example from cron) writes a one-line token share that
  the SessionStart hook shows to every new session; the full reports go to `__MS_HOME__/logs/model-select-weekly.log`.
- `__MS_HOME__/bin/token-report --days 7` shows the share of tokens per model. A reasonable target after two weeks
  of routing: Opus below 50 % of tokens, with the difference on Sonnet, Haiku and the local model. If Opus stays
  above that, look at which agents ran without a named model.
- When either report shows a rule here is wrong, change this file and `evidence.md`.

Sources for every number here: `evidence.md` in this folder.
