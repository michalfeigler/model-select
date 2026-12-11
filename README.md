# model-select

Model routing for Claude Code: every piece of work goes to the cheapest model that passes a written test, instead
of every agent running on the most expensive one.

Author: Michal Feigler. Licence: MIT (see `LICENSE`).

## The problem it solves

In Claude Code, an agent started with the Agent tool and no model named runs on the session's model. If your main
session is Opus, every builder, searcher and checker it starts is Opus too, including the ones doing lookups a
Haiku could do. On the machine this was built on, 12 days of ordinary work before routing put 86.7 % of all
tokens on Opus, 13.1 % on Fable, and 0.2 % on Sonnet, Haiku and others together.

Model-Select fixes that with three things:

1. A **skill** (`model-select`) with five questions that decide, piece by piece, which rung of a ladder does the
   work, and the measurements behind each rule (`evidence.md`).
2. Six **agents** with their model fixed in their definition and a short tool list, so they start with a small
   context.
3. Two **hooks**: one reminds every new session to route; the other refuses a generic agent that names no model.

Plus small scripts to measure the result (`token-report`, `route-log`, `model-select-weekly`) and an optional
local-model tier (`local-batch`, `local-model`) for bulk work at zero Claude tokens.

## The tiers and the tests that decide them

| Rung | Who | Agent | List price, Haiku = 1 |
|---|---|---|---:|
| 0 | Plain code (rule, regex, SQL, lookup table) | none, a script | 0 |
| 1 | Local model (optional) | `batch-runner` | 0 |
| 2 | Haiku | `scout` | 1 |
| 3 | Sonnet | `builder`, `builder-browser` | 20 |
| 4 | Opus | the main session, `reviewer` | 40 |
| 5 | Fable | `architect` (escalation only) | 80 |

Prices are API list prices recorded on 3 Nov 2026; check current ones. The Haiku price recorded then holds for
prompts up to 100K tokens; beyond that it is higher (0.50 / 2.50 USD per million input / output tokens), so the
ratios above overstate the gap for long prompts. Take each piece of work through these
questions and stop at the first yes:

1. **Can plain code do it exactly?** Then write the code.
2. **Is it bulk and checkable?** 30 or more similar items, each fits the model's context, one text in and one
   structured answer out, and the answer can be checked by code. Then the local model, if you have one.
3. **Is it a lookup or a mechanical step with no judgement call?** Then `scout` (Haiku).
4. **Is it building to a brief whose result can be checked?** Then `builder` (Sonnet). If you cannot write the
   acceptance check into the brief, it is not ready to hand down.
5. **Otherwise** it stays on the main session (Opus): deciding, vague goals, text outside readers will see,
   writes to live data, reviewing what was handed down.

`architect` (Fable) is called only for a design that is hard to undo, a bug two Opus attempts did not solve, or
the last check of a high-stakes deliverable, and only to think, never to build. The full rules, including the
hard limits for the local model and who checks whose work, are in `skills/model-select/SKILL.md`.

## What is in this repository

```
install.sh, uninstall.sh       install into a Claude Code config folder, or take it out again
tools/installer.py             does the work for both (standard library Python)
CLAUDE-snippet.md              a short section to add to your own CLAUDE.md
skills/model-select/           SKILL.md (the rules) and evidence.md (the measurements)
agents/                        scout, builder, builder-browser, batch-runner, reviewer, architect
hooks/model-select.sh          SessionStart: tells the session to route, shows the weekly share
hooks/model-select-agent.sh    PreToolUse on Agent|Task: refuses a generic agent with no model
bin/token-report               token share per model and main/agent, from the session transcripts
bin/route-log                  records each delegation's outcome; report per kind of work and model
bin/model-select-weekly        runs both reports, writes the one-line summary the hook shows
bin/local-batch                optional: bulk job on a local model with schema and verbatim checks
bin/local-model, local_model.py  optional: one checked question to the local model
config/local-models.json       optional: local server address and model names
```

## Requirements

- Claude Code, with access to the models the agents name (`haiku`, `sonnet`, `opus`, `fable`). If a model is not
  available to you, change the `model:` line of that agent.
- macOS or Linux (not Windows: the scripts use `fcntl` and the hooks are bash). The memory figures in the
  `local-batch` run log come from macOS tools (`vm_stat`, `memory_pressure`) and are empty on Linux.
- `python3` 3.9 or later (used by the installer, the hook and the scripts). The agent hook fails open: without
  `python3` on the PATH it exits with an error that Claude Code treats as non-blocking, so no agent is refused.
- `builder-browser` needs the Playwright MCP server; without it, use `builder`.
- Local tier only: an OpenAI-compatible server on this machine (all measurements used LM Studio) and the Python
  package `requests`. Without a local server everything else works: the skill sends bulk work to `scout` or
  `builder` instead, and `batch-runner` stops with "no local model available".

## Install

```
git clone <this repository> model-select
cd model-select
./install.sh                    # into ~/.claude
./install.sh /path/to/config    # or into another folder, for example your CLAUDE_CONFIG_DIR
```

What it does:
- first reads `settings.json`; if that file cannot be parsed as JSON (a comment or a trailing comma is enough),
  it stops with a message before copying anything, and changes nothing;
- copies the skill to `skills/model-select/`, the agents to `agents/`, the hooks to `hooks/`, and the scripts to
  `model-select/bin/` inside the config folder, with the paths in the skill, agents and hook filled in;
- adds two entries to `settings.json` (SessionStart, and PreToolUse with matcher `Agent|Task`) without removing
  or changing any other entry;
- before replacing a file that exists with other content, copies it to `NAME.bak-YYYYMMDD-HHMMSS`;
- never replaces `model-select/local-models.json` once it exists;
- records what it did in `model-select/install-manifest.json`, which the uninstaller reads.

Running it a second time changes nothing. Then add `CLAUDE-snippet.md` to your own `CLAUDE.md` (optional; the
hook and the skill work without it, the snippet keeps the rule in view).

Optional, weekly measurement, for example with cron (Mondays 08:07):

```
7 8 * * 1 /path/to/config/model-select/bin/model-select-weekly
```

Optional local model: edit `model-select/local-models.json` (server address, model names, default model). With
LM Studio's `lms` command line present, `local-batch` loads the model it needs and puts the default back
afterwards; without it, load the model in your server yourself. Note for the `lms` case: `local-batch` treats
any loaded chat model whose identifier is not `local-default` or `batch-*` as another job's, waits up to 10 minutes
for it to be unloaded, and then stops with "model busy". After a swap it always reloads the configured default
model under the identifier `local-default`. If you use LM Studio with your own loaded model, either load it as
`local-default`, or point `lms_cli` in `local-models.json` at a path that does not exist, so that `local-batch`
works without `lms` and uses whatever the server has loaded.

## Uninstall

```
./uninstall.sh                  # from ~/.claude
./uninstall.sh /path/to/config
```

It removes only files from its fixed list whose content is still what the installer wrote, puts back files the
installer had replaced, removes only its own two hook entries (and `settings.json` itself only if the installer
created it and it is now empty), and removes folders it created if they are empty. Files you edited, logs, and
backup copies of `settings.json` are kept and listed. If `settings.json` cannot be parsed, the files are still
removed, `settings.json` is left alone, and the two hook entries are listed for you to delete by hand.

## Check that it works

1. `python3 tools/installer.py check /path/to/config` lists any missing file or unregistered hook.
2. Start a new Claude Code session. Its first context should include a block beginning `MODEL-SELECT is active`.
3. Ask the session to start a `general-purpose` agent without naming a model. The hook refuses the call with a
   message beginning `Model-Select: this agent names no model`; the same call with a model, or with `scout` or
   `builder`, goes through.
4. You can test the hook alone, without a session:
   `echo '{"tool_name":"Agent","tool_input":{"subagent_type":"general-purpose","prompt":"x"}}' | hooks/model-select-agent.sh; echo $?`
   prints the refusal and `2`; add `"model":"sonnet"` to `tool_input` and it prints nothing and `0`.
5. After a week, `~/.claude/model-select/bin/token-report --days 7` (use your config folder if it is another one)
   shows how the token share moved. `token-report` reads the transcripts of the folder given with `--config-dir`, else the one named in the
   environment variable `CLAUDE_CONFIG_DIR` if it is set, and otherwise those of the folder it was installed into; if you
   installed into one folder and run it from a shell with another `CLAUDE_CONFIG_DIR`, it reports the other.

## One user's result

These are the measurements of one person, on one machine (an Apple silicon computer with 64 GB of memory), with
their own mix of work. They show the size of the effect, not what you will get.

| Share of Claude tokens | Opus | Fable | Sonnet | Haiku |
|---|---:|---:|---:|---:|
| Before routing, 5 to 16 Nov 2026 | 86.7 % | 13.1 % | 0.2 % (Sonnet, Haiku and others together) | in the Sonnet figure |
| After routing, 7 days to 7 Dec 2026 | 24.1 % | 18.8 % | 56.9 % | 0.3 % |

Both rows come from `token-report`. Known flaw in that count: `token-report` labels every top-level headless
session (`claude -p`) as "main", so workers started as separate headless sessions are counted as conversations,
not as agents. The model shares are not affected; the split between main sessions and agents is. The full tables
and the tests behind each rule (including the local-model benchmark) are in `skills/model-select/evidence.md`.

## What it does not do

- It does not choose a model by itself. The routing is done by the session following the skill; the only hard
  enforcement is the hook that refuses a generic agent with no model.
- It does not change the model of your main session, and does not stop an agent that names an expensive model.
- It does not check that a cheaper tier's result is right. The skill says who checks whom; the checking is work
  the session still has to do.
- It does not install or run a local model, and the local-model tier was measured only with LM Studio and two
  particular models. Treat its rules as a starting point and run the pilot gate on your own models.
- It does not count tokens spent outside the transcripts in the config folder it reads.
- It sends nothing anywhere: the scripts read local files, and the only network call is to a local model server
  you configure.

## Agent setting not tested: `omitClaudeMd`

`agents/builder.md` and `agents/builder-browser.md` carry `omitClaudeMd: true`, meant to start those agents without
your `CLAUDE.md` files so that they begin with a smaller context. That the setting is recognised by Claude Code
2.1.341 was seen only as the name appearing in the program; its effect was not tested. If your version rejects it
or you want your `CLAUDE.md` rules in the builders, delete that line from the installed agent files.

## Licence

MIT, Copyright (c) 2026 Michal Feigler. The full text is in `LICENSE`.
