## Model-Select: decide the model yourself, on the tests in the skill

Do not ask which model to use. Each piece of work goes to the cheapest rung that passes its acceptance check;
the main session plans, briefs, checks, and writes what outside readers will read.

Load the `model-select` skill at the start of any task longer than a few steps, and always before starting an
agent or handling 30 or more similar items. The short form:

| Work | Goes to | How |
|---|---|---|
| A rule, regex, SQL or lookup does it exactly | plain code | a script |
| 30 or more similar items, one text in and one checkable answer out | local model, if configured | `local-batch`, agent `batch-runner` |
| Lookup or mechanical step, no judgement | Haiku | agent `scout` |
| Building to a brief with a checkable result | Sonnet | agent `builder` (`builder-browser` when it needs a browser) |
| Deciding, text for outside readers, live production data, review | Opus | the main session, agent `reviewer` |
| Design that is hard to undo, a bug Opus failed twice, last check of a high-stakes deliverable | Fable, briefly | agent `architect` |

- Never start an agent without a model. Use the agents above, or `general-purpose` with `model` set to `sonnet`
  or `haiku` when the agent needs a connector no lean agent carries. A hook refuses a `general-purpose`,
  `claude`, `Explore` or `Plan` agent that names no model.
- A task with no connector goes to `builder`, not `general-purpose`: a general-purpose agent carries the
  session's whole connector list on every step.
- A result that fails its check goes up one rung with the failure as evidence, never round the same rung again.
- Mail sorting, screenshots and anything needing zero misses never go to the local model.
- Log each delegation's outcome with `route-log`; `token-report` shows the shares per model.
