#!/bin/bash
# Install Model-Select into a Claude Code configuration folder.
#   ./install.sh                 installs into ~/.claude
#   ./install.sh /path/to/dir    installs into that folder (for example a CLAUDE_CONFIG_DIR)
# Existing files with other content are backed up as NAME.bak-YYYYMMDD-HHMMSS before they are replaced.
# Running it twice changes nothing the second time. The work is done by tools/installer.py.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
exec python3 "$HERE/tools/installer.py" install "${1:-$HOME/.claude}"
