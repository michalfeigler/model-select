#!/bin/bash
# Remove Model-Select from a Claude Code configuration folder.
#   ./uninstall.sh               removes it from ~/.claude
#   ./uninstall.sh /path/to/dir  removes it from that folder
# Removes only the files on the installer's fixed list whose content is unchanged, puts back any file the
# installer had replaced, and removes only its own two hook entries from settings.json. Files you changed are
# kept and listed. The work is done by tools/installer.py.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
exec python3 "$HERE/tools/installer.py" uninstall "${1:-$HOME/.claude}"
