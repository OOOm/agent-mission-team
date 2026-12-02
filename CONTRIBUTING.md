# Contributing

This repository contains a portable Skill, a DeepSeek Harness bundle, and a CodeBuddy plugin/marketplace.

Before opening a pull request:

1. Keep the core protocol provider-neutral.
2. Update the Skill, templates, and platform adapters together when behavior changes.
3. Preserve `Mission`, `Owner-Agent`, and `Team Manifest` as custom concepts and do not describe them as platform-native features.
4. Confirm that locale is collected before team approval.
5. When changing the DSH bundle, update these together: `package.json` (`engines.dsh`, `exports`, `files`), `cordis.patch.yml`, `locale/en.json`, `locale/zh.json`, and `icon.svg`.
6. When changing the CodeBuddy package, update these together: `.codebuddy-plugin/plugin.json`, `.codebuddy-plugin/marketplace.json`, `agents/mission-*.md`, and `scripts/install_codebuddy.py`. Keep agent frontmatter within CodeBuddy's supported fields (`name`, `description`, `model`, `effort`, `maxTurns`, `tools`, `disallowedTools`, `skills`, `memory`, `background`, `isolation`).
7. Run `python3 scripts/check_package.py`. It validates the DSH display metadata, `paths.cjs`, the CodeBuddy manifests and agents, the installer, the packed file list, the example Mission, and `init_mission.py`.
8. Run `npm pack --dry-run` from the repository root.
9. If DSH is installed, verify composition in a disposable profile without touching your regular profile:

   ```bash
   export DSH_HOME="$(mktemp -d)"
   dsh plugin --profile verify add .
   dsh --profile verify --dump-config
   ```

   The dump must contain the `agent-mission-team-skills` row, and `dsh plugin add` must update the profile's bundle list.

10. If CodeBuddy is installed, validate and install the marketplace:

    ```bash
    codebuddy plugin validate .codebuddy-plugin/plugin.json
    codebuddy plugin marketplace add .
    codebuddy plugin install agent-mission-team@agent-mission-team --scope project
    codebuddy plugin list
    python3 scripts/install_codebuddy.py --target "$(mktemp -d)/.codebuddy" --force
    ```

    The marketplace entry must appear as `agent-mission-team`, the installed plugin must be enabled at project scope, and the installer must produce `skills/agent-mission-team`, the four `agents/mission-*.md` files, and the marked `CODEBUDDY.md` section.

Do not add generated `__pycache__`, tarballs, local Mission workspaces, or credentials.
