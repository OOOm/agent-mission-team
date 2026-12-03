# 发版与维护

本页写给维护者；只想装上试用的话，看[5 分钟上手](quickstart.md)。

## 版本源与三处同步

`package.json` 的 `version` 是版本源，下面三处必须一致，`scripts/check_package.py` 会校验：

1. `package.json` 的 `version`
2. `.codebuddy-plugin/plugin.json`
3. `.codebuddy-plugin/marketplace.json`

当前版本 `0.6.0`。改版本时还要同步 README 里的 tarball 名 `dsh-agent-mission-team-0.6.0.tgz`——`check_version_docs` 要求 README 出现当前 tarball 名（`check_version_docs`）。

## 发布前校验

```bash
npm test          # = check_package.py + unittest discover
npm pack --dry-run
```

期望：前者末行 `OK`、退出码 0（`npm test` 先跑 `check_package.py`，再跑单测）；后者退出码 0，并打印 `dsh-agent-mission-team-0.6.0.tgz`。`package.json` 的 `files` 逐个列出 7 个已跟踪的 `docs/` 文件；**新增 `docs/` 文件不会自动入包，必须手动加进 `files`**，而 `check_package.py` 只断言 `packed ⊆ tracked`，不会提醒你漏了。

## tag 与 Release

1. 提交后打 annotated tag 并推送：

   ```bash
   git tag -a v0.6.0 -m "v0.6.0"
   git push origin main v0.6.0
   ```

2. 从 tag 干净构建，避免工作区里未跟踪的文件混进资产：

   ```bash
   mkdir -p /tmp/rel && git archive v0.6.0 | tar -x -C /tmp/rel
   (cd /tmp/rel && npm pack)
   ```

3. 创建 Release 并附上 tarball：

   ```bash
   (cd /tmp/rel && sha256sum dsh-agent-mission-team-0.6.0.tgz > SHA256SUMS.txt)
   gh release create v0.6.0 \
     /tmp/rel/dsh-agent-mission-team-0.6.0.tgz /tmp/rel/SHA256SUMS.txt \
     --title v0.6.0 --notes-file /tmp/notes.md
   ```

Release notes 按 Added / Changed / 安装与校验面向使用者整理，写到 `/tmp/notes.md`；内部任务编号、evidence 路径和未完成事项不要出现在 notes 里。`--generate-notes` 只作兜底。

Release 资产与 `main` 相互独立：资产固定为 tag 内容，而 `github:` 源默认仍跟 `main`。本页只写命令与机制；远程 Release 是否已经存在，用下面的命令查询，不要预设在文档里。

```bash
gh api repos/OOOm/agent-mission-team/releases/latest --jq .tag_name
```

## 固定版本安装

需要固定版本的用户走 tag 或 tarball：

```bash
npx -y github:OOOm/agent-mission-team#v0.6.0 install --profile ato-demo \
  --force --source github:OOOm/agent-mission-team#v0.6.0
```

```bash
gh release download v0.6.0 -R OOOm/agent-mission-team
dsh plugin --profile ato-demo add ./dsh-agent-mission-team-0.6.0.tgz
```

两处 `#v0.6.0` 含义不同：npx 那处决定运行哪个版本的 CLI，`--source` 那处决定写进 profile 的依赖；省略 `--source` 会退回 `main`。`--force` 只在已有本地 `link:` 安装时必需。

## Nightly

`.github/workflows/nightly.yml` 每天 01:30（Asia/Shanghai，cron `30 17 * * *`）从 `main` 构建，也可以在 Actions 页手动触发。

```bash
npx -y github:OOOm/agent-mission-team#nightly install --profile ato-demo \
  --force --source github:OOOm/agent-mission-team#nightly
```

- 版本形如 `0.6.1-nightly.20261203.abc1234`：patch 号 +1（当前 stable 是 0.6.0，所以下一轮 nightly 是 0.6.1），日期取 `date -u +%Y%m%d`，是 **UTC 日期**，再接短 commit hash。UTC 的 12-02 对应 01:30 CST 的 12-03，读版本号时按 UTC 算，不要按本地日期算。
- 发布为覆盖式 prerelease tag `nightly`：CI 先在机器人提交上写入版本号并提交，再强制移动 `nightly` tag，最后发布 prerelease（含 tarball 与 `SHA256SUMS.txt`）。nightly 提交不在 `main` 上，不要合并。
- `nightly` 是移动 tag：pnpm 会把依赖钉到具体 commit，`update --latest` 会重新解析。

只用于尝鲜与回归；`releases/latest` 不返回 prerelease，要稳定版本就用上面的 Release 或 tarball。

## npx 入口的可观察行为

`bin/dsh-agent-mission-team.mjs` 把 install、update、uninstall、status 委托给本机 `dsh plugin`，自身无依赖。

- `install` 在已安装时自动走更新，并保持现有来源（npm 安装不会被悄悄换成 GitHub 源）。
- `--profile` 省略时先读 `DSH_PROFILE`；没有设置时，若本机只存在一个 profile 就用它，否则依次尝试 `desktop`（存在时）与 `web`。
- 更新 `dsh plugin … update --latest` 只用于远端渠道：pnpm 只在 `update` 时把 `github:` 依赖重新解析到默认分支的最新 commit，重复 `add` 会沿用锁文件里的旧 commit。pnpm 的解析细节以 pnpm 文档为准，本仓库不对其内部行为作断言。
- 由 `dsh plugin add ./…` 产生的 `link:` 本地安装不会被 npx 覆盖；确认要切换到远端源时加 `--force`，此时会改为 `add` 默认源（或 `--source` 指定的源）。
- 安装或更新后重启对应 Harness，再用 `dsh --profile <name> --dump-config` 确认 `agent-mission-team-skills` 行。
