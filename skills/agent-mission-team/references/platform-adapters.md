# Platform Adapters

## Capability detection

At Mission start, record:

```text
Git provider:
Issues available:
MR/PR available:
CI available:
Subagents available:
Worktrees available:
External write permission:
```

If a capability is unavailable, use the fallback below and state it in the Mission Manifest.

## Codex

- Skill location: project `.agents/skills/agent-mission-team` or the client's user-level skill directory.
- Repository guidance: use `AGENTS.md` for durable conventions.
- Subagents: use native subagent tools only if available and only after the user approves the manifest.
- Isolation: prefer native worktrees for parallel delivery or Sub-Agent work.
- Fallback: run roles sequentially in one agent without claiming that separate agents were created.

## DeepSeek Harness

- Universal Skill: `SKILL.md` plus references, scripts, and assets.
- Project discovery commonly includes `.dsh/skills` and `.agents/skills`.
- Bundle: a DSH bundle is an npm package whose `package.json` declares `dsh.bundle.patch`. This package's `cordis.patch.yml` inserts a `@deepseek-ai/dsh-skill-filesystem` row.
- The row uses `providerName: agent-mission-team`, `includeDefaultRoots: false`, `watch: true` (so edits to a directory install refresh the catalog), and one `customSkillDirs` entry. The entry is a `!!js` value evaluated by the Loader: `baseUrl` is the profile config directory, so `createRequire(baseUrl)` resolves this package from the profile's `node_modules` for directory, tarball, and registry installs.
- Display metadata: `locale/en.json` and `locale/zh.json` provide `meta.title` and `meta.description`; `icon.svg` provides the icon. They are exported as `./locale/*.json` and `./icon`, so Plugin Manager can show them without activating the bundle.
- Version gate: `engines.dsh` declares the supported DSH range (`^0.2.3-alpha.2 || ^0.3.0-rc.2 || ^0.4.0-alpha.1`). DSH 0.2.3-alpha.4 was verified before the 0.3 upgrade and 0.3.0-rc.2 was verified after it. Re-check against the running DSH version before widening it.
- Install with `dsh plugin --profile <profile> add <directory-or-tarball>`; the profile's bundle list is updated automatically. Inspect the composed tree with `dsh --profile <profile> --dump-config` and remove with `dsh plugin --profile <profile> remove dsh-agent-mission-team`.
- Skill catalog: the bundle contributes one isolated provider serving only `agent-mission-team`; it does not add or replace project and user skill roots.
- Model catalog: DSH shows only `name` and `description` (the description is clipped at 500 characters by default), so keep every trigger and exclusion in `description`. Portable fields such as `license` and `compatibility` are accepted metadata but are not surfaced there; `allowed-tools` is experimental and is not enforced by DSH.
- Permissions come from the active profile's tools, sandbox, and approval policy, never from skill frontmatter or a declaration in this Skill.
- Use DSH subagent/workflow tools only when exposed by the active profile.
- Sub-Agent communication must follow the host's subagent tree and return results to the Parent Developer.

## CodeBuddy

- Project config lives in `.codebuddy/`: `skills/`, `agents/`, `commands/`, `rules/`, and `CODEBUDDY.md`; the memory file may also sit at the project root as `CODEBUDDY.md`. User scope is `~/.codebuddy/` with the same layout.
- Skills use `.codebuddy/skills/<name>/SKILL.md`; frontmatter `name` and `description` are optional but recommended. The model invokes eligible skills automatically, and users can also run `/skill-name`.
- Agents use `.codebuddy/agents/<name>.md` with frontmatter `name`, `description`, `model`, `effort`, `maxTurns`, `tools`, `disallowedTools`, `skills`, `memory`, `background`, and `isolation`. Plugin agents do not support `hooks`, `mcpServers`, or `permissionMode`.
- The Steward stays read-only (`disallowedTools: Write, Edit`). Owner-Agent and Reviewer may write their own Mission artifacts and records, so they do not disable Write/Edit; their prompts forbid application-code or Delivery-owned-doc changes.
- This repository is also a CodeBuddy plugin and marketplace: `.codebuddy-plugin/plugin.json`, `.codebuddy-plugin/marketplace.json`, `skills/`, and `agents/`. Install with `codebuddy plugin marketplace add OOOm/agent-mission-team` then `codebuddy plugin install agent-mission-team@agent-mission-team --scope project`. Verified with CodeBuddy Code 2.188.1: manifest validation, local directory marketplace add, and project-scope install all succeed.
- Alternatively, `scripts/install_codebuddy.py --scope project|user` copies the Skill and the five role agents into `.codebuddy/` and idempotently updates `CODEBUDDY.md`.
- Use Sub-Agents only after the approved Team Manifest. If no subagent capability is active, simulate roles sequentially and report that no separate team was spawned.

## Common fallback

When Git hosting tools are unavailable:

1. Generate a local Mission workspace with `scripts/init_mission.py`.
2. Keep mission state in `mission.json` and templates.
3. Do not claim issue or PR creation.
4. If the user later connects Git tools, import the local artifacts before implementation.
