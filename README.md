# My Agent Skills

Personal Claude plugin marketplace — skills, agents, and MCP servers organised by topic.

## Plugins

| Plugin                                                          | Type  | Description                                                | Install                                               |
|-----------------------------------------------------------------|-------|------------------------------------------------------------|-------------------------------------------------------|
| [excalidraw-diagrams](plugins/diagramming/excalidraw-diagrams/) | Skill | Generate professional Excalidraw diagrams with PNG preview | `/plugin install excalidraw-diagrams@my-agent-skills` |
| [my-claude](plugins/setup/my-claude/)                           | Skill | Personal baseline rules plus a one-step set-up command      | `/plugin install my-claude@my-agent-skills`           |
| [obsidian-tandem-comments](plugins/obsidian/obsidian-tandem-comments/) | Skill | Vendored Obsidian Tandem Comments skill for reading/writing comment threads | `/plugin install obsidian-tandem-comments@my-agent-skills` |
| [obsidian-skills](plugins/obsidian/obsidian-skills/) | Skill | Vendored subset of Obsidian Markdown, Bases, and JSON Canvas skills | `/plugin install obsidian-skills@my-agent-skills` |
| [say-less](plugins/writing/say-less/) | Skill, Agent, Output style, Hooks | Plain-words prose style for docs, comments, commits, PRs and chat, with Vale | `/plugin install say-less@my-agent-skills` |
| [repo-docs](plugins/writing/repo-docs/) | Skill | A repo's docs folder by Diátaxis and OKF v0.3, with ADRs, a glossary and a sweep | `/plugin install repo-docs@my-agent-skills` |
| worktrunk (remote, pinned to `v0.81.0`) | Hooks, Skill | [Worktrunk](https://github.com/max-sixty/worktrunk)'s Claude plugin: `wt` activity markers, worktree hooks and config guidance | `/plugin install worktrunk@my-agent-skills` |

Browse the [`plugins/`](plugins/) directory for all available packages, or see [`.claude-plugin/marketplace.json`](.claude-plugin/marketplace.json) for the machine-readable manifest.

## What's in a plugin?

Each plugin is a self-contained package that can bundle any combination of:

- **Skills** — reusable instructions in [agentskills.io](https://agentskills.io) format
- **Agents** — agent definitions with system prompts and tool configurations
- **MCP Servers** — [Model Context Protocol](https://modelcontextprotocol.io) servers

See [`CLAUDE.md`](CLAUDE.md) for the full plugin package standard and folder structure.

## Installation

First, add this marketplace to your Claude Code:

```text
/plugin marketplace add artislismanis/my-agent-skills
```

Then install individual plugins:

```text
/plugin install <plugin-name>@my-agent-skills
```

Some plugins need more than that. Installing the plugin does not fetch it:

| Plugin | Needs | Then run |
|---|---|---|
| `say-less` | `uv`, Python 3.12 or later, and Vale if you turn it on | `/say-less:set-up`, which installs them |
| `my-claude` | Nothing | `/my-claude:set-up` |
| `repo-docs` | `uv`, which fetches `pyyaml` on first use | Nothing |
| `excalidraw-diagrams` | Node.js 26 or later, and three npm packages | Nothing. Claude asks to install the packages before the first render |
| `worktrunk` | The [`wt`](https://worktrunk.dev/) command | Nothing |

The `README.md` of each plugin in this repo has the details.

## Development Environment (Devcontainer)

### Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (or Colima/Podman)
- [VS Code](https://code.visualstudio.com/) with the [Remote-Containers extension](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers)
- **MesloLGS NF font** installed on your host OS (recommended — terminal fonts render host-side, not in the container). Download from the [Powerlevel10k fonts page](https://github.com/romkatv/powerlevel10k#fonts). The devcontainer works without it (falls back to monospace) but glyphs will be missing.

### Quick start

1. Clone the repository and open it in VS Code
2. When prompted, click **"Reopen in Container"** (or open the command palette and run **"Dev Containers: Reopen in Container"**)
3. Wait for the container to build — Node.js 26, Python 3.12, Claude Code CLI, and all tools will be available automatically

### Firewall (local Docker only — skip in Codespaces)

To restrict container network access to approved domains only (recommended before running Claude Code in autonomous mode):

```bash
sudo /usr/local/share/init-firewall.sh
```

On success, the output shows the count of whitelisted domains. On failure, it prints the step that failed with an actionable error message. The firewall is optional and manually activated — the container works normally without it.

### Pre-commit hooks (outside the container)

If you're working outside the devcontainer, install pre-commit hooks manually (requires Python 3 and pip):

```bash
pip install pre-commit && pre-commit install
```

### Rebuilding the container

Rebuild after changes to `.devcontainer/Dockerfile` or `.devcontainer/devcontainer.json`: open the VS Code command palette and run **"Dev Containers: Rebuild Container"**.

## Other resources

- [`docs/`](docs/) — Best-practice guides and reusable templates
- [`configs/`](configs/) — System prompts and agent configuration files

## Attribution

Plugins here borrow ideas from other people's work. Where a plugin is derived from or inspired by an external repo, its own README carries a **Sources and attribution** section naming the source, its licence, and what it contributed. Check that section before reusing a plugin elsewhere.

| Plugin | Draws on |
|--------|----------|
| [my-claude](plugins/setup/my-claude/#sources-and-attribution) | [multica-ai/andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills) (MIT), Tiago Forte's Master Prompt concept |
| [obsidian-tandem-comments](plugins/obsidian/obsidian-tandem-comments/#sources-and-attribution) | [leonpawelzik/obsidian-tandem-comments](https://github.com/leonpawelzik/obsidian-tandem-comments) (MIT) |
| [obsidian-skills](plugins/obsidian/obsidian-skills/#sources-and-attribution) | [kepano/obsidian-skills](https://github.com/kepano/obsidian-skills) (MIT) |
| [say-less](plugins/writing/say-less/#sources-and-attribution) | Vendored Vale styles: [Google](https://github.com/vale-cli/Google), [proselint](https://github.com/vale-cli/proselint), [write-good](https://github.com/vale-cli/write-good), [alex](https://github.com/vale-cli/alex), [tbhb/vale-ai-tells](https://github.com/tbhb/vale-ai-tells), [krishnasunkam/vale-ai-tells](https://github.com/krishnasunkam/vale-ai-tells) (MIT; proselint BSD-3-Clause) |
| [repo-docs](plugins/writing/repo-docs/#sources-and-attribution) | [Open Knowledge Format](https://github.com/open-knowledge-format/open-knowledge-format) (Apache-2.0), [Diátaxis](https://diataxis.fr/) (CC-BY-SA 4.0), Smart Brevity |
| worktrunk | Installed unchanged from [max-sixty/worktrunk](https://github.com/max-sixty/worktrunk) (MIT OR Apache-2.0) at a pinned commit |

## License

This project is licensed under the MIT License — see [LICENSE](LICENSE) for details.
