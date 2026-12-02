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
- Plugin/Bundle: a DSH bundle is an npm package whose `package.json` declares `dsh.bundle.patch`.
- This package's `cordis.patch.yml` mounts `@deepseek-ai/dsh-skill-filesystem` and points it at `skills/`.
- Install with `dsh plugin --profile <profile> add <package-path-or-tarball>`.
- Use DSH subagent/workflow tools only when exposed by the active profile.
- Sub-Agent communication must follow the host's subagent tree and return results to the Parent Developer.

## CodeBuddy

- Project Skill location: `.codebuddy/skills/agent-mission-team`.
- Project memory may use `CODEBUDDY.md`, `.codebuddy/CODEBUDDY.md`, or `AGENTS.md`.
- If custom Agents are supported, place role prompts from `agent-prompts.md` under `.codebuddy/agents/`.
- Use Sub-Agents only after the approved Team Manifest.
- If no subagent capability is active, simulate roles sequentially and report that no separate team was spawned.

## Common fallback

When Git hosting tools are unavailable:

1. Generate a local Mission workspace with `scripts/init_mission.py`.
2. Keep mission state in `mission.json` and templates.
3. Do not claim issue or PR creation.
4. If the user later connects Git tools, import the local artifacts before implementation.
