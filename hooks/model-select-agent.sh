#!/bin/bash
# PreToolUse hook on the Agent tool (matcher "Agent|Task"): Model-Select.
# Refuses a generic agent that names no model, because it would inherit the session's model (often the most
# expensive one). Agents with a model in their own definition (scout, builder, builder-browser, batch-runner,
# reviewer, architect), plugin agents and forks pass.
# Exit 2 with a message on stderr blocks the call and shows the message to the model; exit 0 allows it.
# The list of generic agent types can be changed with MODEL_SELECT_GENERIC (comma separated).
exec python3 -c '
import json, os, sys
generic = [x.strip() for x in os.environ.get("MODEL_SELECT_GENERIC", "general-purpose,claude,Explore,Plan").split(",") if x.strip()]
try:
    d = json.load(sys.stdin)
except Exception:
    sys.exit(0)
i = d.get("tool_input") or {}
t = i.get("subagent_type") or "general-purpose"
if t in generic and not i.get("model"):
    sys.stderr.write("Model-Select: this agent names no model and would run on the session model. Use scout (Haiku), builder or builder-browser (Sonnet), batch-runner, reviewer (Opus) or architect (Fable), or repeat the call with model set to haiku, sonnet, opus or fable according to the model-select skill.\n")
    sys.exit(2)
sys.exit(0)
'
