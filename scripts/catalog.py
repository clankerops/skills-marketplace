#!/usr/bin/env python3
"""Validate plugins and generate every client's marketplace catalog.

Source of truth: plugins/<name>/plugin.json (Agent Plugins 1.0.0) and
plugins/<name>/skills/<skill>/SKILL.md (Agent Skills). Everything in OUTPUTS
is generated; never edit those files by hand.

    python3 scripts/catalog.py build               # validate, then write catalogs
    python3 scripts/catalog.py check               # validate, fail if catalogs are stale
    python3 scripts/catalog.py check --base REF    # also require version bumps vs REF

Standard library only; runs on Python 3.9+.
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGINS_DIR = ROOT / "plugins"

MARKETPLACE_NAME = "clankerops"
MARKETPLACE_DESCRIPTION = "Agent plugins maintained by the clankerops organization"
OWNER_NAME = "clankerops"
OWNER_URL = "https://github.com/clankerops"
EXTENSION_NAMESPACE = "io.github.clankerops"

# Agent Plugins 1.0.0 is the newest version Codex and omp load; Codex rejects 1.1.0.
PLUGIN_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
MCP_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json"
MANIFEST_FIELDS = {
    "$schema", "name", "version", "description", "author", "homepage",
    "repository", "license", "keywords", "extensions",
}
AUTHOR_FIELDS = {"name", "email", "url"}
# Plugin manifest fields copied into catalog entries when present.
DISPLAY_FIELDS = ("author", "homepage", "repository", "license", "keywords")
# Client-specific manifests that would shadow or bypass the portable root plugin.json.
VENDOR_MANIFEST_DIRS = (".claude-plugin", ".codex-plugin", ".cursor-plugin", ".plugin", ".github")

SKILL_FIELDS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
KEBAB = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SEMVER = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-([0-9A-Za-z.-]+))?(?:\+[0-9A-Za-z.-]+)?$")

OUTPUTS = (
    ".claude-plugin/marketplace.json",  # Claude Code; also read by Copilot CLI and omp
    ".agents/plugins/marketplace.json",  # OpenAI Codex / ChatGPT
    ".cursor-plugin/marketplace.json",  # Cursor
    "package.json",  # pi (git package exposing every plugin's skills)
)


class Errors:
    def __init__(self):
        self.items = []

    def add(self, where, message):
        self.items.append(f"{where}: {message}")


# ---------------------------------------------------------------- frontmatter


def _scalar(raw, where, errors):
    raw = raw.strip()
    if raw.startswith('"'):
        try:
            return json.loads(raw)
        except ValueError:
            errors.add(where, f"unsupported double-quoted string {raw!r}")
            return None
    if raw.startswith("'"):
        if len(raw) < 2 or not raw.endswith("'"):
            errors.add(where, f"unterminated single-quoted string {raw!r}")
            return None
        return raw[1:-1].replace("''", "'")
    return raw.split(" #", 1)[0].rstrip()


def parse_frontmatter(text, where, errors):
    """Parse the YAML subset portable skills need: scalars, block scalars, one-level maps."""
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        errors.add(where, "must start with a '---' frontmatter line")
        return None
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        errors.add(where, "frontmatter is not closed with '---'")
        return None

    body = lines[1:end]
    fields = {}
    i = 0
    while i < len(body):
        line = body[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        match = re.match(r"^([A-Za-z0-9_-]+):(?:\s+(.*))?$", line)
        if not match:
            errors.add(where, f"unsupported frontmatter line {line!r}")
            return None
        key, raw = match.group(1), (match.group(2) or "").strip()
        if key in fields:
            errors.add(where, f"duplicate frontmatter key {key!r}")
        i += 1
        block = []
        while i < len(body) and (not body[i].strip() or body[i][:1] in (" ", "\t")):
            block.append(body[i])
            i += 1
        while block and not block[-1].strip():
            block.pop()

        if raw and raw[0] in "|>":
            if not re.fullmatch(r"[|>][+-]?", raw):
                errors.add(where, f"unsupported block scalar header {raw!r} for {key!r}")
                return None
            stripped = [b.strip() for b in block]
            fields[key] = ("\n" if raw[0] == "|" else " ").join(stripped).strip()
        elif raw:
            value = _scalar(raw, where, errors)
            if block:
                if raw[0] in "'\"":
                    errors.add(where, f"multi-line quoted value for {key!r} is not supported")
                    return None
                value = " ".join([value] + [b.strip() for b in block if b.strip()])
            fields[key] = value
        else:
            mapping = {}
            for entry in block:
                if not entry.strip():
                    continue
                sub = re.match(r"^\s+([A-Za-z0-9_.-]+):\s+(.+)$", entry)
                if not sub:
                    errors.add(where, f"unsupported value under {key!r}: {entry.strip()!r}")
                    return None
                mapping[sub.group(1)] = _scalar(sub.group(2), where, errors)
            fields[key] = mapping
    return fields


# ---------------------------------------------------------------- validation


def validate_skill(skill_dir, errors):
    where = str(skill_dir.relative_to(ROOT) / "SKILL.md")
    path = skill_dir / "SKILL.md"
    if not path.is_file():
        errors.add(str(skill_dir.relative_to(ROOT)), "skill directory has no SKILL.md")
        return None
    fields = parse_frontmatter(path.read_text(encoding="utf-8"), where, errors)
    if fields is None:
        return None
    for key in sorted(set(fields) - SKILL_FIELDS):
        errors.add(where, f"frontmatter field {key!r} is not in the Agent Skills spec")
    name = fields.get("name")
    if not isinstance(name, str) or not name:
        errors.add(where, "'name' is required")
    else:
        if len(name) > 64 or not KEBAB.match(name):
            errors.add(where, f"name {name!r} must be 1-64 chars of a-z, 0-9 and single hyphens")
        if name != skill_dir.name:
            errors.add(where, f"name {name!r} must match its directory {skill_dir.name!r}")
    description = fields.get("description")
    if not isinstance(description, str) or not description.strip():
        errors.add(where, "'description' is required")
    elif len(description) > 1024:
        errors.add(where, f"description is {len(description)} chars; max 1024")
    compatibility = fields.get("compatibility")
    if compatibility is not None and (not isinstance(compatibility, str) or not 1 <= len(compatibility) <= 500):
        errors.add(where, "'compatibility' must be 1-500 chars")
    for key in ("license", "allowed-tools"):
        if key in fields and not isinstance(fields[key], str):
            errors.add(where, f"{key!r} must be a string")
    if "metadata" in fields and not isinstance(fields["metadata"], dict):
        errors.add(where, "'metadata' must be a map of string keys to string values")
    return name


def validate_manifest(plugin_dir, manifest, errors):
    where = str(plugin_dir.relative_to(ROOT) / "plugin.json")
    if not isinstance(manifest, dict):
        errors.add(where, "must be a JSON object")
        return
    for key in sorted(set(manifest) - MANIFEST_FIELDS):
        errors.add(where, f"field {key!r} is not allowed by Agent Plugins 1.0.0; use 'extensions'")
    if manifest.get("$schema") != PLUGIN_SCHEMA:
        errors.add(where, f"'$schema' must be {PLUGIN_SCHEMA}")
    name = manifest.get("name")
    if name != plugin_dir.name:
        errors.add(where, f"name {name!r} must match its directory {plugin_dir.name!r}")
    if not isinstance(name, str) or len(name) > 64 or not KEBAB.match(name):
        errors.add(where, f"name {name!r} must be 1-64 chars of a-z, 0-9 and single hyphens")
    version = manifest.get("version")
    if not isinstance(version, str) or not SEMVER.match(version):
        errors.add(where, f"'version' is required and must be semver (got {version!r})")
    description = manifest.get("description")
    if not isinstance(description, str) or not description.strip():
        errors.add(where, "'description' is required")
    for key in ("homepage", "repository", "license"):
        if key in manifest and not isinstance(manifest[key], str):
            errors.add(where, f"{key!r} must be a string")
    keywords = manifest.get("keywords")
    if keywords is not None and not (isinstance(keywords, list) and all(isinstance(k, str) for k in keywords)):
        errors.add(where, "'keywords' must be an array of strings")
    author = manifest.get("author")
    if author is not None and not (
        isinstance(author, dict)
        and set(author) <= AUTHOR_FIELDS
        and all(isinstance(v, str) for v in author.values())
    ):
        errors.add(where, "'author' must be an object with string 'name', 'email', 'url' only")
    extensions = manifest.get("extensions", {})
    if not isinstance(extensions, dict) or not all(isinstance(v, dict) for v in extensions.values()):
        errors.add(where, "'extensions' must map namespaces to objects")
        return
    category = extensions.get(EXTENSION_NAMESPACE, {}).get("category")
    if not isinstance(category, str) or not category.strip():
        errors.add(where, f"extensions.{EXTENSION_NAMESPACE}.category is required (catalogs need it)")


def validate_mcp(plugin_dir, errors):
    path = plugin_dir / "mcp.json"
    where = str(path.relative_to(ROOT))
    if (plugin_dir / ".mcp.json").exists():
        errors.add(where, "use portable 'mcp.json', not client-specific '.mcp.json'")
    if not path.exists():
        return
    try:
        config = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as exc:
        errors.add(where, f"invalid JSON: {exc}")
        return
    if not isinstance(config, dict) or config.get("$schema") != MCP_SCHEMA:
        errors.add(where, f"'$schema' must be {MCP_SCHEMA}")


def load_plugins(errors):
    plugins = []
    skill_owners = {}
    for plugin_dir in sorted(p for p in PLUGINS_DIR.iterdir() if p.is_dir()):
        rel = str(plugin_dir.relative_to(ROOT))
        for vendor in VENDOR_MANIFEST_DIRS:
            if (plugin_dir / vendor).exists():
                errors.add(rel, f"'{vendor}/' is client-specific; plugins must use only the portable root plugin.json")
        manifest_path = plugin_dir / "plugin.json"
        if not manifest_path.is_file():
            errors.add(rel, "missing plugin.json")
            continue
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except ValueError as exc:
            errors.add(rel + "/plugin.json", f"invalid JSON: {exc}")
            continue
        validate_manifest(plugin_dir, manifest, errors)
        validate_mcp(plugin_dir, errors)

        skills_dir = plugin_dir / "skills"
        skills = []
        if skills_dir.is_dir():
            for skill_dir in sorted(s for s in skills_dir.iterdir() if s.is_dir()):
                skill = validate_skill(skill_dir, errors)
                if skill:
                    skills.append(skill)
                    # pi loads every skill into one flat namespace, so names must be repo-unique.
                    if skill in skill_owners:
                        errors.add(rel, f"skill {skill!r} already exists in {skill_owners[skill]}")
                    skill_owners.setdefault(skill, rel)
        if not skills and not (plugin_dir / "mcp.json").exists():
            errors.add(rel, "plugin has no skills/<name>/SKILL.md and no mcp.json")
        plugins.append(manifest)
    return plugins


# ---------------------------------------------------------------- generation


def _display(manifest):
    return {k: manifest[k] for k in DISPLAY_FIELDS if k in manifest}


def _category(manifest):
    return manifest["extensions"][EXTENSION_NAMESPACE]["category"]


def render(plugins):
    claude = {
        "name": MARKETPLACE_NAME,
        "description": MARKETPLACE_DESCRIPTION,
        "owner": {"name": OWNER_NAME, "url": OWNER_URL},
        "plugins": [
            {
                "name": m["name"],
                "source": f"./plugins/{m['name']}",
                "description": m["description"],
                "version": m["version"],
                "category": _category(m),
                **_display(m),
            }
            for m in plugins
        ],
    }
    codex = {
        "name": MARKETPLACE_NAME,
        "interface": {"displayName": MARKETPLACE_NAME},
        "plugins": [
            {
                "name": m["name"],
                "source": {"source": "local", "path": f"./plugins/{m['name']}"},
                "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                "category": _category(m),
            }
            for m in plugins
        ],
    }
    cursor = {
        "name": MARKETPLACE_NAME,
        "owner": {"name": OWNER_NAME},
        "metadata": {"description": MARKETPLACE_DESCRIPTION},
        "plugins": [
            {
                "name": m["name"],
                "source": f"./plugins/{m['name']}",
                "description": m["description"],
                "version": m["version"],
                "category": _category(m),
                **_display(m),
            }
            for m in plugins
        ],
    }
    pi = {
        "name": "clankerops-skills-marketplace",
        "private": True,
        "description": MARKETPLACE_DESCRIPTION,
        "pi": {"skills": [f"./plugins/{m['name']}/skills" for m in plugins]},
    }
    docs = (claude, codex, cursor, pi)
    return {path: json.dumps(doc, indent=2, ensure_ascii=False) + "\n" for path, doc in zip(OUTPUTS, docs)}


# ---------------------------------------------------------------- version bumps


def _semver_key(version):
    match = SEMVER.match(version)
    major, minor, patch, pre = match.groups()
    # A release sorts after any prerelease of the same version.
    pre_key = (1,) if pre is None else (0,) + tuple(
        (0, int(p), "") if p.isdigit() else (1, 0, p) for p in pre.split(".")
    )
    return (int(major), int(minor), int(patch)) + pre_key


def _git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


def check_bumps(base, plugins, errors):
    if _git("rev-parse", "--verify", "--quiet", f"{base}^{{commit}}").returncode != 0:
        errors.add("--base", f"unknown git ref {base!r}")
        return
    for manifest in plugins:
        name = manifest.get("name")
        version = manifest.get("version")
        if not isinstance(version, str) or not SEMVER.match(version):
            continue  # already reported by validate_manifest
        rel = f"plugins/{name}"
        if _git("diff", "--quiet", base, "--", rel).returncode == 0:
            continue
        old = _git("show", f"{base}:{rel}/plugin.json")
        if old.returncode != 0:
            continue  # new plugin
        try:
            old_version = json.loads(old.stdout).get("version")
        except ValueError:
            continue
        if not isinstance(old_version, str) or not SEMVER.match(old_version):
            continue
        if _semver_key(version) <= _semver_key(old_version):
            errors.add(rel, f"files changed since {base} but version {version} is not greater than {old_version}")


# ---------------------------------------------------------------- main


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("build", "check"))
    parser.add_argument("--base", help="git ref to compare against; changed plugins must bump version")
    args = parser.parse_args()

    errors = Errors()
    plugins = load_plugins(errors)
    if args.base:
        check_bumps(args.base, plugins, errors)
    if errors.items:
        print("\n".join(errors.items), file=sys.stderr)
        print(f"\n{len(errors.items)} error(s)", file=sys.stderr)
        return 1

    rendered = render(plugins)
    if args.command == "build":
        for path, content in rendered.items():
            target = ROOT / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
        print(f"wrote {len(rendered)} catalogs for {len(plugins)} plugin(s)")
        return 0

    stale = [
        path for path, content in rendered.items()
        if not (ROOT / path).is_file() or (ROOT / path).read_text(encoding="utf-8") != content
    ]
    if stale:
        print("stale generated files (run: python3 scripts/catalog.py build):", file=sys.stderr)
        print("\n".join(f"  {p}" for p in stale), file=sys.stderr)
        return 1
    print(f"ok: {len(plugins)} plugin(s), catalogs up to date")
    return 0


if __name__ == "__main__":
    sys.exit(main())
