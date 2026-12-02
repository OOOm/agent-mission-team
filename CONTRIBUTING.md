# Contributing

This repository contains a portable Skill and a DeepSeek Harness bundle wrapper.

Before opening a pull request:

1. Keep the core protocol provider-neutral.
2. Update the Skill, templates, and platform adapters together when behavior changes.
3. Preserve `Mission`, `Owner-Agent`, and `Team Manifest` as custom concepts and do not describe them as platform-native features.
4. Confirm that locale is collected before team approval.
5. Run `python3 scripts/check_package.py`.
6. Run `npm pack --dry-run` from the repository root.

Do not add generated `__pycache__`, tarballs, local Mission workspaces, or credentials.
