# 发版与维护（v0.9.2）

- 当前版本：`0.9.2`
- 版本源三处同步：`package.json`、`docs/` 提到的 tarball 名 `dsh-agent-mission-team-0.9.2.tgz`、`.codebuddy-plugin/{plugin,marketplace}.json`。
- `check_version_docs` 要求 `README.md` 里出现当前 tarball 名，并保留 `npx -y github:OOOm/agent-mission-team install` 与 `npx -y github:OOOm/agent-mission-team update` 两条命令。

## 发布前检查

```bash
npm test              # check_package.py + unittest discover（当前 124 个）
npm pack --dry-run    # 期望末行 dsh-agent-mission-team-0.9.2.tgz
```

`npm test` 必须两个都绿：`check_package.py` 校验包、DSH bundle、npx 入口、CodeBuddy、Skill/schema、示例、initializer、历史 Mission、打包清单；`unittest discover` 跑 `skills/agent-mission-team/scripts/test_validate_mission.py`。

## 发版步骤（需用户批准后才做）

```bash
# 1. 版本号：package.json、.codebuddy-plugin/plugin.json、.codebuddy-plugin/marketplace.json、文档里的 tarball 名
# 2. 写 CHANGELOG，提交
git add -A
git commit -m "chore: 发布 v0.9.2"
git tag -a v0.9.2 -m "v0.9.2"
git push origin main v0.9.2

# 3. 从 tag 做干净构建并附校验和
mkdir -p /tmp/rel && git archive v0.9.2 | tar -x -C /tmp/rel
(cd /tmp/rel && npm pack)
(cd /tmp/rel && shasum -a 256 dsh-agent-mission-team-0.9.2.tgz > SHA256SUMS.txt)
gh release create v0.9.2 \
  /tmp/rel/dsh-agent-mission-team-0.9.2.tgz /tmp/rel/SHA256SUMS.txt \
  --title v0.9.2 --notes-file /tmp/notes.md
```

## 固定版本安装

```bash
npx -y github:OOOm/agent-mission-team#v0.9.2 install --profile ato-demo \
  --force --source github:OOOm/agent-mission-team#v0.9.2
```

## 说明

- npm registry 未发布；只走 GitHub 源或 tarball。
- 发 tag / push / Release 属于远端不可逆动作：必须获得用户明确批准，不能由 Agent 自行做。
- 改 CI 触发、必需检查、发布步骤或路径过滤时，同步更新根目录 `DELIVERY-PROFILE.md`。
