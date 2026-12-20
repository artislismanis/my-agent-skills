# my-agent-skills

## Repo Purpose

Personal Claude plugin marketplace hosted on GitHub. Contains topic-organised plugin packages — each bundling skills, agents, and/or MCP servers — plus best-practice documentation, reusable configs, and templates. Plugins are designed to be installable directly from this repo via the Claude plugin mechanism.

## Repo Structure

```text
README.md                  # Human-readable marketplace catalog (GitHub homepage)
AGENTS.md                  # This file. CLAUDE.md imports it
REVIEW.md                  # What a code review looks for
.claude-plugin/
  marketplace.json         # Machine-readable plugin manifest (Claude plugin mechanism)
docs/
  best-practices/          # AI/agent development guides
  templates/               # Reusable prompt and config templates
configs/
  system-prompts/          # Reusable system prompts
  agent-configs/           # Reusable agent configuration files
plugins/
  <topic>/                 # e.g. coding/, productivity/, devops/
    <plugin-name>/         # Self-contained plugin package
      README.md
      .claude-plugin/
        plugin.json        # Plugin metadata
      .mcp.json            # MCP server config (if plugin includes servers)
      skills/
        <skill-name>/
          SKILL.md
          scripts/         # Optional
          references/      # Optional
          assets/          # Optional
      agents/
        <agent-name>.md
      hooks/               # Optional
      rules/               # Optional
      output-styles/       # Optional
      mcp-servers/
        <server-name>/
          README.md
          src/
          package.json or pyproject.toml
.claude/                   # Claude Code config (settings, hooks)
```

Single-type plugins (e.g. `skills`) may omit unused type subfolders (e.g., `agents` and `mcp-servers`).

## Plugin Package Standard

Each plugin folder is a self-contained Claude plugin package.

**`.claude-plugin/plugin.json`** declares plugin metadata: name, version, description, and capabilities. Plugins install to `~/.claude/plugins/cache/<marketplace>/<plugin>/<version>/` via the Claude plugin mechanism. Bump `version` (semver) whenever a plugin's files change — rules, skills, agents, or MCP servers — in the same PR as the change.

**`README.md`** (required in every plugin) covers:

- What the plugin is and why it exists
- What each included skill/agent/MCP server does
- Specific use case examples
- Installation instructions for each component type
- A **Sources and attribution** section whenever the plugin is derived from or inspired by external work: the source repo, its licence, what it contributed, and any deliberate deviations. Add a row to the Attribution table in the root README too.

## Skills (agentskills.io format)

Each skill is a **folder** — not a flat file — containing `SKILL.md` at its root.

```text
skill-name/
├── SKILL.md          # Required
├── scripts/          # Optional: executable code
├── references/       # Optional: reference docs loaded on demand
└── assets/           # Optional: templates, images, data files
```

**`SKILL.md` frontmatter**:

| Field           | Required | Notes                                                         |
| --------------- | -------- | ------------------------------------------------------------- |
| `name`          | Yes      | Lowercase, hyphens only, max 64 chars; must match folder name |
| `description`   | Yes      | What it does AND when to use it — drives auto-invocation      |
| `license`       | No       |                                                               |
| `compatibility` | No       | Environment/tool requirements                                 |
| `metadata`      | No       | Arbitrary key-value pairs (author, version, etc.)             |
| `allowed-tools` | No       | Space-delimited pre-approved tools (experimental)             |

Claude Code-specific extensions: `disable-model-invocation`, `user-invocable`, `context: fork`, `effort`, `agent`.

**Scripts** in `scripts/` should use self-contained dependency declarations so they run without external setup: PEP 723 inline deps for Python; `npm:`/`jsr:` imports for Deno; auto-install for Bun.

**Installation paths** — depends on scenario:

| Scope                          | Path                                                                              |
| ------------------------------ | --------------------------------------------------------------------------------- |
| User-level                     | `~/.claude/skills/<skill-name>/`                                                  |
| Project-level                  | `.claude/skills/<skill-name>/`                                                    |
| Plugin-bundled | `~/.claude/plugins/cache/<marketplace>/<plugin>/<version>/skills/<skill-name>/` |
| Legacy human-invocable command | `~/.claude/commands/<name>.md` (flat file)                                        |

## Agents

Agent definitions live in `agents/<agent-name>.md` within the plugin folder. Each file contains: system prompt, context window guidance, and example invocations.

## MCP Servers

Follow the [Model Context Protocol](https://modelcontextprotocol.io) specification (JSON-RPC 2.0). Server configuration declared in `.mcp.json` at the plugin root.

- **TypeScript/Node**: `package.json` + `tsconfig.json`, entry point in `src/index.ts`
- **Python**: `pyproject.toml`, source in `src/`

Installable via `claude mcp add` from npm/PyPI or directly from GitHub.

## Technology Rules

- Choose **one primary language** per plugin: Python, TypeScript/Node, or Bash.
- **Supported runtimes**: a plugin script supports Node.js 22+ and Python 3.12+. Work on this repo uses Node.js 26.
- Scripts in `skills/*/scripts/` must use self-contained dependency declarations to avoid requiring manual setup steps.
- Any cross-language use within a plugin requires a **Technology Decisions** section in the plugin's `README.md` with justification.

## Marketplace Files

**`README.md`** (root) serves as the GitHub homepage and human catalog: grouped by topic, one-liner per plugin, install snippet, link to each plugin's README.

**`.claude-plugin/marketplace.json`** is the machine-readable manifest used by the Claude plugin mechanism:

```json
{
	"name": "my-agent-skills",
	"owner": { "name": "Artis Lismanis" },
	"plugins": [
		{
			"name": "plugin-name",
			"source": "./plugins/topic/plugin-name",
			"description": "One-line description"
		}
	]
}
```

Users add this marketplace and install plugins via:

```text
/plugin marketplace add artislismanis/my-agent-skills
/plugin install plugin-name@my-agent-skills
```

Update both `README.md` and `.claude-plugin/marketplace.json` whenever a plugin is added, moved, or removed.

## Branching (GitHub Flow)

Make every change on a feature branch, including docs, config and ad-hoc fixes. Direct commits to `main` are not allowed.

```bash
git checkout -b <short-description>   # e.g. git checkout -b update-readme
# make changes, commit, then merge into main
```

A `PreToolUse` hook in `.claude/settings.json` enforces this by blocking `Edit`, `Write`, and `NotebookEdit` calls when Claude is on `main`.

## Working unattended

- Commit each logical unit of work, a coherent group of related file edits, before starting the next.
- Do not use `--no-verify` to bypass pre-commit hooks. If a hook fails, fix the underlying issue and recommit.
- `--dangerously-skip-permissions` carries less risk inside the devcontainer, but it is not safe there. The container mounts the real `~/.claude` with write access, credentials included. Run `sudo /usr/local/share/init-firewall.sh` first, as the firewall is off until then. The hook on `main` stops the edit tools only, so a shell command can still write there.
