#!/usr/bin/env python3
"""Compare this checkout's plugins with what omp, Claude Code and Codex have installed.

    python3 scripts/status.py

Reports plugins that are missing or outdated, skills that would load twice, and
broken skill links. Exits 1 when it finds a problem. Reads only; changes nothing.

Standard library only; runs on Python 3.9+.
"""

import json
import sys
from pathlib import Path

from catalog import MARKETPLACE_NAME, PLUGINS_DIR

HOME = Path.home()
SKILL_DIRS = {
    "omp": HOME / ".omp/agent/skills",
    "claude": HOME / ".claude/skills",
    "codex": HOME / ".codex/skills",
}


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def installed_versions():
    """{client: {plugin: version}} from each client's own install records."""
    found = {}
    for client, path in (
        ("omp", HOME / ".omp/plugins/installed_plugins.json"),
        ("claude", HOME / ".claude/plugins/installed_plugins.json"),
    ):
        found[client] = {}
        if path.is_file():
            for key, installs in load(path).get("plugins", {}).items():
                name, _, source = key.partition("@")
                for install in installs:
                    if source == MARKETPLACE_NAME and install.get("scope") == "user":
                        found[client][name] = install.get("version")
    found["codex"] = {
        p.parent.name: p.name
        for p in (HOME / ".codex/plugins/cache" / MARKETPLACE_NAME).glob("*/*")
        if p.is_dir()
    }
    return found


def main():
    plugins = [load(p) for p in sorted(PLUGINS_DIR.glob("*/plugin.json"))]
    skills = {
        m["name"]: {s.parent.name for s in (PLUGINS_DIR / m["name"] / "skills").glob("*/SKILL.md")}
        for m in plugins
    }
    problems = []
    for client, versions in installed_versions().items():
        for manifest in plugins:
            name, want, have = manifest["name"], manifest["version"], versions.get(manifest["name"])
            state = "ok" if have == want else "not installed" if have is None else f"outdated (have {have})"
            print(f"{client:7} {name:12} {want:8} {state}")
            if have != want:
                problems.append(f"{client}: {name} {state}")
        packaged = {skill for name in versions for skill in skills.get(name, ())}
        folder = SKILL_DIRS[client]
        for entry in sorted(folder.iterdir()) if folder.is_dir() else ():
            if entry.is_symlink() and not entry.exists():
                problems.append(f"{client}: broken link {entry}")
            elif entry.name in packaged:
                problems.append(f"{client}: {entry.name} is installed by a plugin and also at {entry}")
    for problem in problems:
        print(f"problem: {problem}", file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
