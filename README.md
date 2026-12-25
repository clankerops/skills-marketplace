# clankerops skills marketplace

Vendor-neutral agent plugins for the clankerops organization. Every plugin is a portable
[Agent Plugins 1.0.0](https://github.com/agentplugins/agent-plugins-spec/blob/main/spec/1.0.0.md)
package whose skills follow the [Agent Skills](https://agentskills.io/specification) spec.
Each client reads its own catalog file; all of them are generated from the plugins.

## Plugins

| Plugin | Skills |
|---|---|
| `daily` | cut-to-the-chase, deep-research, grill-me, yagni |
| `rca-suite` | analysis-technique, evidence-reduce, rca-report, root-cause-analysis |
| `authoring` | create-skill |

### Third-party credits

Skills here are written for clankerops. Someone else's skill is not republished as
ours; where one of ours depends on or grew out of another author's work, it is
credited here and inside the skill.

| Skill | Original | Relationship |
|---|---|---|
| `create-skill` | [`writing-great-skills`](https://github.com/mattpocock/skills/blob/6bcbcb09e2f1ed5fa20b4e890c732ecbb58c6b64/skills/productivity/writing-great-skills/SKILL.md) by Matt Pocock (MIT) | **Bundled as a dependency.** `PRINCIPLES.md` is adapted from it; licence in [THIRD_PARTY_NOTICES.md](plugins/authoring/skills/create-skill/THIRD_PARTY_NOTICES.md) |
| `grill-me` | [`grill-me`](https://github.com/mattpocock/skills/tree/main/skills/productivity/grill-me) by Matt Pocock (MIT) | Name and idea; the text is our own |

## Install

| Client | Commands |
|---|---|
| Claude Code | `claude plugin marketplace add clankerops/skills-marketplace`, then `claude plugin install <plugin>@clankerops` |
| GitHub Copilot CLI | `copilot plugin marketplace add clankerops/skills-marketplace`, then `copilot plugin install <plugin>@clankerops` |
| OpenAI Codex | `codex plugin marketplace add clankerops/skills-marketplace`, then `codex plugin add <plugin>@clankerops` |
| Cursor | A team admin imports the repository as a team marketplace (Cursor Teams or Enterprise plan) |
| omp | `omp plugin marketplace add clankerops/skills-marketplace`, then `omp plugin install <plugin>@clankerops` |
| pi | `pi install git:github.com/clankerops/skills-marketplace@<ref>` (installs every plugin's skills; narrow with the package `skills` filter in pi settings) |

To install single skills without a plugin, in any agent the [skills CLI](https://skills.sh) supports:
`npx skills add clankerops/skills-marketplace`

## Upgrade

After a new version is pushed, for each installed plugin:

```bash
omp plugin marketplace update clankerops && omp plugin upgrade <plugin>@clankerops
claude plugin marketplace update clankerops && claude plugin update <plugin>@clankerops
codex plugin marketplace upgrade clankerops && codex plugin add <plugin>@clankerops
```

Then start a new session. `python3 scripts/status.py` reports anything missing, outdated,
duplicated or broken in omp, Claude Code and Codex on this machine.

## Layout

```
plugins/<plugin>/
├── plugin.json                  # Agent Plugins 1.0.0 manifest: the only source of name, version, description
├── skills/<skill>/SKILL.md      # Agent Skills
└── mcp.json                     # optional, Agent Plugins MCP format
scripts/catalog.py               # validates plugins, generates the files below
scripts/status.py                # compares plugins with what is installed locally
.claude-plugin/marketplace.json  # generated: Claude Code, Copilot CLI, omp
.agents/plugins/marketplace.json # generated: Codex
.cursor-plugin/marketplace.json  # generated: Cursor
package.json                     # generated: pi
```

Never edit generated files by hand.

## Adding or changing a plugin

`plugins/<plugin>/plugin.json`:

```json
{
  "$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
  "name": "<plugin>",
  "version": "0.1.0",
  "description": "One line shown in every client's plugin browser",
  "extensions": {
    "io.github.clankerops": { "category": "Developer Tools" }
  }
}
```

Rules (enforced by `scripts/catalog.py` and CI):

- `$schema` stays on 1.0.0: Codex rejects 1.1.0 manifests and omp only loads 1.0.0.
- `name` matches the directory; skill `name` matches its directory; skill names are unique across all plugins (pi has one flat namespace).
- No client-specific manifests in a plugin (`.claude-plugin/`, `.codex-plugin/`, `.cursor-plugin/`, `.plugin/`, `.github/`, `.mcp.json`).
- SKILL.md frontmatter uses only Agent Skills fields: `name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`.
- No third-party skills. If a skill depends on or adapts someone else's work, credit it with a link under [Third-party credits](#third-party-credits) and in the skill, and include the original licence notice when text is reused.
- Bump `version` (semver) whenever anything under the plugin changes. Clients only update when the version changes.

Then:

```bash
python3 scripts/catalog.py build                       # validate and regenerate catalogs
python3 scripts/catalog.py check --base origin/main    # what CI runs: also enforces version bumps
```

Local testing from the repo root: `claude plugin marketplace add ./` (or the equivalent for your client).

## License

[MIT](LICENSE). Adapted third-party material keeps its own notice; see
[Third-party credits](#third-party-credits).
