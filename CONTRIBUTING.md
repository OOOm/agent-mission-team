# Contributing

This repository contains a portable Skill and a DeepSeek Harness bundle wrapper.

Before opening a pull request:

1. Keep the core protocol provider-neutral.
2. Update the Skill, templates, and platform adapters together when behavior changes.
3. Preserve `Mission`, `Owner-Agent`, and `Team Manifest` as custom concepts and do not describe them as platform-native features.
4. Confirm that locale is collected before team approval.
5. When changing the DSH bundle, update these together: `package.json` (`engines.dsh`, `exports`, `files`), `cordis.patch.yml`, `locale/en.json`, `locale/zh.json`, and `icon.svg`.
6. Run `python3 scripts/check_package.py`. It validates the DSH display metadata, `paths.cjs`, the packed file list, the example Mission, and `init_mission.py`.
7. Run `npm pack --dry-run` from the repository root.
8. If DSH is installed, verify composition in a disposable profile without touching your regular profile:

   ```bash
   export DSH_HOME="$(mktemp -d)"
   dsh plugin --profile verify add .
   dsh --profile verify --dump-config
   ```

   The dump must contain the `agent-mission-team-skills` row, and `dsh plugin add` must update the profile's bundle list.

Do not add generated `__pycache__`, tarballs, local Mission workspaces, or credentials.
