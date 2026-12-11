#!/bin/bash
# SessionStart hook: Model-Select. Tells every session (terminal, remote, headless) to route work by the tests in
# the model-select skill, and shows the latest weekly token share if model-select-weekly has run.
# __MS_HOME__ and __CLAUDE_DIR__ are replaced with absolute paths by the installer.
MS_HOME="__MS_HOME__"
echo "MODEL-SELECT is active. Choose the model for each piece of work yourself; do not ask which one."
echo "- Before the first agent, builder or bulk job of this session, load the \`model-select\` skill and follow it."
echo "- Cheapest rung that passes the check: plain code > local model (optional; \`$MS_HOME/bin/local-batch\`, 30 or more similar items with a code-checkable answer) > scout (Haiku) > builder (Sonnet) > the main session and reviewer (Opus) > architect (Fable, briefly, only for hard-to-undo design, a bug Opus failed twice, or a last high-stakes check)."
echo "- Every agent names its model: use scout, builder, builder-browser, batch-runner, reviewer or architect, or general-purpose with model sonnet or haiku. A generic agent with no model is refused by a hook."
echo "- Never local: mail sorting, screenshots, text an outside reader will read, free drafting of copy, anything needing zero misses."
if [ -f "$MS_HOME/logs/model-select-latest.txt" ]; then
  cat "$MS_HOME/logs/model-select-latest.txt"
fi
exit 0
