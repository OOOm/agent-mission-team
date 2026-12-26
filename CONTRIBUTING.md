# Contributing

This repository contains a portable Skill, a DeepSeek Harness bundle, and a CodeBuddy plugin/marketplace.

Before opening a pull request:

1. Keep the core protocol provider-neutral. The default is one main Agent delivering visible Loops; subagents are an exception for context isolation only. Legacy `execution.mode: team` shapes must stay valid.
2. Update the Skill, templates, and platform adapters together when behavior changes, and record a DOC-SYNC row for every reader-facing doc the change touches (see `references/doc-sync.md`).
3. Preserve `Mission`, `Owner-Agent`, and `Team Manifest` as custom concepts and do not describe them as platform-native features.
4. Confirm that locale is collected before team approval.
5. When changing the DSH bundle, update these together: `package.json` (`engines.dsh`, `exports`, `files`), `cordis.patch.yml`, `locale/en.json`, `locale/zh.json`, and `icon.svg`.
6. The v0.8 default has one optional CodeBuddy agent: `agents/mission-reviewer.md` (read-only). To change that closed set, update `agents/`, `scripts/check_package.py` (`expected_agents` and the read-only assertion), `scripts/install_codebuddy.py`, and the README / quickstart / playbook counts together. A new agent file without the closed-set update fails CI.
7. When you change CI triggers, required checks, release steps, or path filters, update `DELIVERY-PROFILE.md` in the same change. A stale profile is a FLOW-REVIEW defect.
8. When changing the CodeBuddy package, update these together: `.codebuddy-plugin/plugin.json`, `.codebuddy-plugin/marketplace.json`, `agents/mission-reviewer.md`, and `scripts/install_codebuddy.py`. Keep agent frontmatter within CodeBuddy's supported fields (`name`, `description`, `model`, `effort`, `maxTurns`, `tools`, `disallowedTools`, `skills`, `memory`, `background`, `isolation`).
9. Run `python3 scripts/check_package.py` (it needs a git working tree). It validates the DSH display metadata, `paths.cjs`, the CodeBuddy manifests and agents, the installer, the packed file list against `git ls-files` (`packed ⊆ tracked`), the example Mission, every local `missions/*/mission.json`, and `init_mission.py`. It also checks the Agent Skills frontmatter contract and the eval fixtures. Schema keywords fail closed, so a keyword the checker does not implement is an error rather than being silently ignored.
10. Run `npm pack --dry-run` from the repository root.
11. If DSH is installed, verify composition in a disposable profile without touching your regular profile:

   ```bash
   export DSH_HOME="$(mktemp -d)"
   dsh plugin --profile verify add .
   dsh --profile verify --dump-config
   ```

   The dump must contain the `agent-mission-team-skills` row, and `dsh plugin add` must update the profile's bundle list.

12. If CodeBuddy is installed, validate and install the marketplace:

    ```bash
    codebuddy plugin validate .codebuddy-plugin/plugin.json
    codebuddy plugin marketplace add .
    codebuddy plugin install agent-mission-team@agent-mission-team --scope project
    codebuddy plugin list
    python3 scripts/install_codebuddy.py --target "$(mktemp -d)/.codebuddy" --force
    ```

    The marketplace entry must appear as `agent-mission-team`, the installed plugin must be enabled at project scope, and the installer must produce `skills/agent-mission-team`, the optional read-only `agents/mission-reviewer.md`, and the marked `CODEBUDDY.md` section.

13. Keep `SKILL.md` metadata current under the Agent Skills specification: `name` matches the directory, `description` states when to use and when not to use the Skill, `license` matches the package, and `compatibility` stays within 500 characters. Keep scalar fields single-line; the lightweight checker fails closed on block or multi-line scalars. DSH clips catalog descriptions at 500 characters by default, so keep the description within that stricter bound. When the description, trigger scope, or workflow changes, update `skills/agent-mission-team/evals/` and run the trigger and output cases with a host; `check_package.py` validates fixture structure only, not model behavior.

Do not add generated `__pycache__`, tarballs, scratch directories, or credentials.

## 文档纪律

对外文档（`README.md`、`docs/`）只写能指回文件、命令或提交的证据：

1. 新主张先补证据。指不回证据的改写或删除；未验证的宿主行为（例如客户端用户级 Skill 目录）标「示例，以客户端文档为准」，不要写成既成事实。
2. 一个 tarball 名 + 两条 npx 命令不能动：README 必须原样包含当前 tarball 名（当前为 `dsh-agent-mission-team-0.9.0.tgz`），以及 `npx -y github:OOOm/agent-mission-team install` 与 `npx -y github:OOOm/agent-mission-team update`。不要换行、改空格或改大小写，`scripts/check_package.py` 会校验。
3. `docs/` 逐个文件入包（`package.json` 的 `files` 列了 7 个已跟踪文件）：往 `docs/` 加文件**默认不进 tarball**，要发布就得手动加进 `files`；也因此往 `docs/` 放图片、字体或大体积资产前先想清楚要不要发布。`docs/index.html` 与 `docs/playbook.html` 必须自包含，不引外部 CSS、JS 或字体。
4. `research/` 是内部分析：不对外链接、不入包、不被 Pages 托管。对外文案不要引用其中的数字、内部结论或未验证假设。
5. 发版、nightly 与 npx 入口的行为写在 `docs/releasing.md`，README 只留入口；版本号与 tarball 名同步也见该页。
6. 改完跑 `npm test`（= `python3 scripts/check_package.py` + 单测）与 `npm pack --dry-run`，并检查新增链接都指向存在的文件。
7. 合并前跑 DOC-SYNC：矩阵落在 `missions/<id>/evidence/DOC-SYNC-00x.md`，MR/PR 描述放 5–10 行摘要；矩阵缺行或理由不可证伪，Review 直接 REVISE。
