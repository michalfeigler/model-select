#!/usr/bin/env python3
"""Install, check or uninstall Model-Select in a Claude Code configuration folder.

  python3 tools/installer.py install   [CONFIG_DIR]    (default ~/.claude)
  python3 tools/installer.py check     [CONFIG_DIR]
  python3 tools/installer.py uninstall [CONFIG_DIR]

install.sh and uninstall.sh call this file. It works from a fixed list of files (FILES below) and never deletes
anything outside that list. Rules:
- A file that already exists with other content is copied to NAME.bak-YYYYMMDD-HHMMSS before it is replaced.
  A file with the same content is left alone, so a second install changes nothing.
- local-models.json is never replaced once it exists (it holds your own settings).
- settings.json is read before anything is copied. If it cannot be parsed, install stops with a message and
  changes nothing; uninstall still removes its files and leaves settings.json untouched, saying so.
- settings.json: two hook entries are added (SessionStart and PreToolUse on Agent|Task) unless an entry with the
  same command is already there. Nothing else in the file is changed, but it is rewritten with 2-space indentation.
  A backup is made before the file is changed.
- Uninstall removes only files whose content is still exactly what the installer wrote, puts back any file the
  installer had replaced, removes only the two hook entries, and removes folders the installer created if they
  are empty. Anything you changed is kept and listed.
Works with Python 3.9 or later, standard library only.
"""
import json, os, shlex, shutil, sys, time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# (source in the repository, destination relative to CONFIG_DIR, executable, fill in path placeholders)
FILES = [
    ("skills/model-select/SKILL.md", "skills/model-select/SKILL.md", False, True),
    ("skills/model-select/evidence.md", "skills/model-select/evidence.md", False, True),
    ("agents/scout.md", "agents/scout.md", False, True),
    ("agents/builder.md", "agents/builder.md", False, True),
    ("agents/builder-browser.md", "agents/builder-browser.md", False, True),
    ("agents/batch-runner.md", "agents/batch-runner.md", False, True),
    ("agents/reviewer.md", "agents/reviewer.md", False, True),
    ("agents/architect.md", "agents/architect.md", False, True),
    ("hooks/model-select.sh", "hooks/model-select.sh", True, True),
    ("hooks/model-select-agent.sh", "hooks/model-select-agent.sh", True, False),
    ("bin/local-batch", "model-select/bin/local-batch", True, False),
    ("bin/local-model", "model-select/bin/local-model", True, False),
    ("bin/local_model.py", "model-select/bin/local_model.py", True, False),
    ("bin/route-log", "model-select/bin/route-log", True, False),
    ("bin/token-report", "model-select/bin/token-report", True, False),
    ("bin/model-select-weekly", "model-select/bin/model-select-weekly", True, False),
    ("config/local-models.json", "model-select/local-models.json", False, False),
]
KEEP_EXISTING = {"model-select/local-models.json"}
# Folders the installer may create, parents first. Uninstall removes those it created, deepest first, if empty.
DIRS = ["skills", "skills/model-select", "agents", "hooks", "model-select", "model-select/bin", "model-select/logs"]
MANIFEST = "model-select/install-manifest.json"
HOOKS = [("SessionStart", None, "hooks/model-select.sh"), ("PreToolUse", "Agent|Task", "hooks/model-select-agent.sh")]


def backup(path):
    """Copy path to path.bak-YYYYMMDD-HHMMSS (with -2, -3 ... if that name is taken) and return the new name."""
    base = path + ".bak-" + time.strftime("%Y%m%d-%H%M%S")
    bak, n = base, 1
    while os.path.exists(bak):
        n += 1
        bak = "%s-%d" % (base, n)
    shutil.copy2(path, bak)
    return bak


def content_for(src, fill, cfg):
    with open(os.path.join(REPO, src), "r", encoding="utf-8") as f:
        text = f.read()
    if fill:
        text = text.replace("__MS_HOME__", os.path.join(cfg, "model-select")).replace("__CLAUDE_DIR__", cfg)
    return text


def read(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def write(path, text, executable):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    os.chmod(path, 0o755 if executable else 0o644)


def hook_command(cfg, rel):
    return shlex.quote(os.path.join(cfg, rel))


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")


def read_settings(spath):
    """Return (settings dict, None), or (None, reason) when the file exists but is not a JSON object."""
    if not os.path.exists(spath):
        return {}, None
    try:
        data = load_json(spath)
    except (ValueError, OSError) as e:
        return None, str(e)
    if not isinstance(data, dict) or not isinstance(data.get("hooks", {}), dict):
        return None, "it is not a JSON object with an object under \"hooks\""
    return data, None


def install(cfg):
    report = []
    new_cfg = not os.path.isdir(cfg)
    spath = os.path.join(cfg, "settings.json")
    mpath = os.path.join(cfg, MANIFEST)
    # Read everything that can fail BEFORE the first file is written, so a bad file leaves nothing half done.
    settings, why = read_settings(spath)
    if settings is None:
        print("Model-Select install stopped: %s cannot be read as JSON (%s)." % (spath, why))
        print("Nothing was changed. Settings files in Claude Code are plain JSON: no comments, no trailing commas.")
        print("Fix or move that file, then run the installer again.")
        return 1
    try:
        man = load_json(mpath) if os.path.exists(mpath) else {"created_dirs": [], "backups": {}, "config_dir_created": new_cfg}
    except (ValueError, OSError) as e:
        print("Model-Select install stopped: %s cannot be read (%s). Nothing was changed." % (mpath, e))
        return 1
    existed = os.path.exists(spath)
    os.makedirs(cfg, exist_ok=True)
    for d in DIRS:
        p = os.path.join(cfg, d)
        if not os.path.isdir(p):
            os.makedirs(p)
            if d not in man["created_dirs"]:
                man["created_dirs"].append(d)
            report.append("created folder  %s" % d)
    for src, dest, exe, fill in FILES:
        p = os.path.join(cfg, dest)
        text = content_for(src, fill, cfg)
        if os.path.exists(p):
            if dest in KEEP_EXISTING:
                report.append("kept (yours)    %s" % dest)
                continue
            if read(p) == text:
                report.append("unchanged       %s" % dest)
                continue
            bak = backup(p)
            man["backups"].setdefault(dest, os.path.basename(bak))
            write(p, text, exe)
            report.append("replaced        %s (old copy: %s)" % (dest, os.path.basename(bak)))
        else:
            write(p, text, exe)
            report.append("installed       %s" % dest)
    # settings.json: add the two hook entries if they are not there
    if "settings_created" not in man:
        man["settings_created"] = not existed
    if "hooks_key_created" not in man:
        man["hooks_key_created"] = "hooks" not in settings
    hooks = settings.setdefault("hooks", {})
    changed = False
    for event, matcher, rel in HOOKS:
        cmd = hook_command(cfg, rel)
        groups = hooks.setdefault(event, [])
        if any(h.get("command") == cmd for g in groups for h in g.get("hooks", [])):
            report.append("hook present    %s -> %s" % (event, rel))
            continue
        group = {"hooks": [{"type": "command", "command": cmd}]}
        if matcher:
            group = {"matcher": matcher, "hooks": group["hooks"]}
        groups.append(group)
        changed = True
        report.append("hook added      %s -> %s" % (event, rel))
    if changed:
        if existed:
            bak = backup(spath)
            report.append("settings.json backed up to %s" % os.path.basename(bak))
        save_json(spath, settings)
    save_json(mpath, man)
    print("Model-Select install into %s" % cfg)
    print("\n".join("  " + r for r in report))
    print("Done. Start a new Claude Code session; its first lines should begin with MODEL-SELECT is active.")
    return 0


def uninstall(cfg):
    report = []
    mpath = os.path.join(cfg, MANIFEST)
    man = {"created_dirs": [], "backups": {}}
    if os.path.exists(mpath):
        try:
            man = load_json(mpath)
        except (ValueError, OSError):
            report.append("install manifest unreadable: removing only files identical to this repository's")
    else:
        report.append("no install manifest found: removing only files identical to this repository's")
    for src, dest, exe, fill in FILES:
        p = os.path.join(cfg, dest)
        if not os.path.exists(p):
            continue
        if read(p) != content_for(src, fill, cfg):
            report.append("kept (changed)  %s" % dest)
            continue
        os.remove(p)
        bak = man["backups"].get(dest)
        if bak and os.path.exists(os.path.join(os.path.dirname(p), bak)):
            os.rename(os.path.join(os.path.dirname(p), bak), p)
            report.append("restored        %s (from %s)" % (dest, bak))
        else:
            report.append("removed         %s" % dest)
    spath = os.path.join(cfg, "settings.json")
    settings, why = read_settings(spath)
    if settings is None:
        report.append("settings.json NOT changed: it cannot be read as JSON (%s); remove the two Model-Select hook "
                      "entries (hooks/model-select.sh, hooks/model-select-agent.sh) by hand" % why)
    elif os.path.exists(spath):
        hooks = settings.get("hooks", {})
        changed = False
        for event, matcher, rel in HOOKS:
            cmd = hook_command(cfg, rel)
            groups = hooks.get(event, [])
            kept_groups = []
            for g in groups:
                inner = [h for h in g.get("hooks", []) if h.get("command") != cmd]
                if len(inner) != len(g.get("hooks", [])):
                    changed = True
                    report.append("hook removed    %s -> %s" % (event, rel))
                if inner:
                    g["hooks"] = inner
                    kept_groups.append(g)
            if event in hooks:
                if kept_groups:
                    hooks[event] = kept_groups
                else:
                    del hooks[event]
        if not hooks and man.get("hooks_key_created") and "hooks" in settings:
            del settings["hooks"]
        if changed:
            if not settings and man.get("settings_created"):
                os.remove(spath)
                report.append("removed         settings.json (the installer had created it and it is now empty)")
            else:
                bak = backup(spath)
                save_json(spath, settings)
                report.append("settings.json updated (old copy: %s)" % os.path.basename(bak))
    if os.path.exists(mpath):
        os.remove(mpath)
    for d in reversed(DIRS):
        p = os.path.join(cfg, d)
        if d in man.get("created_dirs", []) and os.path.isdir(p):
            if os.listdir(p):
                report.append("kept folder     %s (not empty)" % d)
            else:
                os.rmdir(p)
                report.append("removed folder  %s" % d)
    print("Model-Select uninstall from %s" % cfg)
    print("\n".join("  " + r for r in report))
    return 0


def check(cfg):
    ok = True
    for src, dest, exe, fill in FILES:
        p = os.path.join(cfg, dest)
        if not os.path.exists(p):
            print("MISSING  %s" % dest); ok = False
        elif exe and not os.access(p, os.X_OK):
            print("NOT EXECUTABLE  %s" % dest); ok = False
    spath = os.path.join(cfg, "settings.json")
    settings, why = read_settings(spath)
    if settings is None:
        print("SETTINGS UNREADABLE  %s (%s)" % (spath, why)); ok = False
        settings = {}
    for event, matcher, rel in HOOKS:
        cmd = hook_command(cfg, rel)
        groups = settings.get("hooks", {}).get(event, [])
        if not any(h.get("command") == cmd for g in groups for h in g.get("hooks", [])):
            print("HOOK NOT REGISTERED  %s -> %s" % (event, rel)); ok = False
    print("all pieces in place" if ok else "incomplete install")
    return 0 if ok else 1


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("install", "uninstall", "check"):
        print(__doc__)
        return 2
    cfg = os.path.abspath(os.path.expanduser(sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] else "~/.claude"))
    if sys.argv[1] != "install" and not os.path.isdir(cfg):
        print("no such folder: %s" % cfg)
        return 1
    return {"install": install, "uninstall": uninstall, "check": check}[sys.argv[1]](cfg)


if __name__ == "__main__":
    sys.exit(main())
