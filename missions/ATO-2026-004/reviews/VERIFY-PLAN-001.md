# VERIFY-PLAN-001 — ATO-2026-004 文档产品化验收计划

```text
[ROLE=REVIEWER][AGENT=REV-01][TYPE=VERIFY-PLAN]
Mission: ATO-2026-004
Issue: —（本 Mission 不开远程 Issue）
Decision reviewed: DECISION-001 / D10（Pages 分支部署 main:/docs）；IMPLEMENTATION-PACKET-001
Result: APPROVE
Accepted: 目标与非目标、15 个文件的级别规格、README 首屏文案、主张-证据映射、视觉规格、链接策略、风险与停止条件
Required changes: 无阻塞实现项；结项前需 Owner 处理 §6 的两项（acceptance 在线条款、README.en.md 打包口径）
Acceptance tests: 见 §2（自动）、§3（人工）、§4（逐交付物）
May implementation start: yes
```

## 1. 结论

- **Result: APPROVE**；**May implementation start: yes**。
- 实现边界：只许改 README.md、README.en.md、docs/、locale/、CONTRIBUTING.md、SECURITY.md、CHANGELOG.md、research/；禁区 `skills/`、`agents/`、`bin/`、`scripts/`、`package.json`、`cordis.patch.yml`、`paths.cjs`、`.codebuddy-plugin/`、`.github/`、`missions/` 一律不动。
- 实现前必须确认：B1/B2 三字符串落位（Packet §4）；CodeBuddy 表述用「已在 CodeBuddy Code 2.188.1 上验证（证据：提交 19c8c9b 提交说明）」，不得写「本机已验证/可复现」；Pages 未启用前全篇不出现「在线/已上线」。
- 本计划不把「Pages 在线可访问」作为本轮 gate（原因见 §6）。

## 2. 自动验收命令（逐条执行，期望值写在注释）

```bash
# 0) 基础闸门
python3 scripts/check_package.py
# 期望：末行 OK，exit 0（覆盖 playbook 锚点、README 关键字、packed 清单、locale、icon、CLI）
npm_config_cache=/tmp/ato-npm-cache npm pack --dry-run
# 期望：exit 0，打印 dsh-agent-mission-team-0.4.0.tgz

# 1) CI 硬字符串（B1/B2），任一为 0 即失败
grep -c 'dsh-agent-mission-team-0.4.0.tgz' README.md
grep -c 'npx -y github:OOOm/agent-mission-team install' README.md
grep -c 'npx -y github:OOOm/agent-mission-team update' README.md
# 期望：三个计数均 ≥1

# 2) 禁区词与不可承诺数字（期望无输出；有输出即失败）
grep -nE '45 ?秒|180 ?秒|4×|快 ?[0-9]+ ?倍|企业级|生产级|任意 Git|Q05|Agent Team OS|Cursor|Devin|已上线|在线体验|社区活跃|下载量' \
  README.md README.en.md docs/quickstart.md docs/faq.md docs/releasing.md docs/index.html docs/playbook.html
# 期望：无输出（README.en.md 允许 "Verified with CodeBuddy Code 2.188.1"，属 #9 有据主张）

# 3) 内部文档已归位且对外零链接
ls docs/agent-team-os-* 2>/dev/null && echo FAIL || echo ok
grep -rn 'agent-team-os' --include='*.md' --include='*.html' --exclude-dir=research --exclude-dir=missions . || echo ok
ls research/
# 期望：ok / ok / README.md + agent-team-os-assessment.md + agent-team-os-plan.html
git status --short
# 期望：出现 R（重命名）而非 D+A

# 4) locale 三条工作线
python3 - <<'PY'
import json
for n in ('en', 'zh'):
    m = json.load(open(f'locale/{n}.json'))['meta']
    assert m['title'] and m['description'], n
    print(n, ':', m['description'])
PY
# 期望：zh 含「Discovery、Review、Delivery」；en 含 Discovery / Review / Delivery

# 5) index.html 与 SVG 自包含
grep -nE '<script|<link[^>]+href="https?://|@import|fonts\.googleapis|https?://[^"]*\.(css|js|woff)' docs/index.html docs/assets/architecture.svg || echo ok
python3 -c "import xml.etree.ElementTree as ET; ET.parse('docs/assets/architecture.svg'); print('svg ok')"
# 期望：ok / svg ok

# 6) 打包范围（research 与 docs/agent-team-os-* 不入包；docs 新文件入包）
npm_config_cache=/tmp/ato-npm-cache npm pack --dry-run --json 2>/dev/null | python3 -c "
import json,sys
p={f['path'] for f in json.load(sys.stdin)[0]['files']}
need=['docs/playbook.html','docs/index.html','docs/quickstart.md','docs/faq.md','docs/releasing.md','docs/assets/architecture.svg','docs/.nojekyll','README.md','bin/dsh-agent-mission-team.mjs']
missing=[x for x in need if x not in p]
assert not missing, missing
assert not any(x.startswith('research/') for x in p), 'research leaked into pack'
print('pack scope ok; README.en.md in pack =', 'README.en.md' in p, '(已知：npm 强制收录，非失败项)')
"
# 期望：pack scope ok；README.en.md 为 True 或 False 均不判失败（§6 待 Owner 决定）
```

## 3. 人工检查项

| # | 检查 | 方法 | 通过标准 |
|---|---|---|---|
| M1 | 首屏不滚动 | 浏览器 1440×900（或等效视口） | 定位、三条价值、安装命令 + 校验行、三个链接全部可见；无横向滚动 |
| M2 | 首屏预算 | 数中文字符（含 2 行代码） | ≤420 字符；只 1 条安装命令、1 个版本号、3 个链接 |
| M3 | 三个首屏链接 | GitHub 渲染后点击 | `docs/quickstart.md` 可达；`#三种形态怎么选` 生效；`docs/playbook.html` 可打开且注明「HTML 源文件」 |
| M4 | 术语一致性 | 对照 DOCS-BRIEF §9 | `Mission`、`Owner-Agent`、`Mission Team`、`Team Manifest` 不译；首现括注一致；`Implementation Packet` 首现括注「实现包」 |
| M5 | 语气与禁区 | 通读全文 | 无感叹号、emoji、「最/唯一/首个」；无竞品名、无社交证明、无「已验证」误用 |
| M6 | 不适用场景 | 结构检查 | 位于第二屏第 4 位，不在文末 FAQ；3 条与 brief §10 一致 |
| M7 | index.html 渲染 | 本地 `file://` 打开 + DevTools 深色仿真 | 无网络请求（除导航外）；深色底可读；三链接与表格正常；无 JS 依赖 |
| M8 | SVG 可读性 | 深色与浅色页面各看一次 | 文字对比充分；无外部字体回退错乱；1200×640 比例正确 |
| M9 | playbook 编辑 | 浏览器 + `grep` | 14 节编号连续；无 Q05/`#appendix`；侧栏与页脚用新表述；TOC 全部可跳 |
| M10 | README 目录树 | 对照 `find . -maxdepth 2` | 与实际一致（含 `research/` 一行；docs 新文件已列出） |
| M11 | CHANGELOG 事实 | 对照 `git log`/`git tag` | 0.4.0 日期 2026-12-02（tag cc0738c）；Unreleased 只含 4c171af、7cbcab1 与本 Mission 文档改动 |
| M12 | 中英一致 | README.md 与 README.en.md 并排 | 事实、命令、链接一一对应；英文版无中文版没有的主张 |

## 4. 逐交付物判定

| 交付物 | 判定方式 | 通过标准 |
|---|---|---|
| README.md | 命令 §2.1/§2.2 + 人工 M1-M6,M10 | 首屏达标；B1/B2 命中；无禁区词；结构为 Packet §3.2 |
| README.en.md | 人工 M12 + `grep` | 事实与链接对齐中文版；命名字符串保留；不新增主张 |
| docs/quickstart.md | 人工走查 + 命令核对 | 6 步可执行；成功标志可观察；含「首次 npx 含下载，时间未实测」免责 |
| docs/faq.md | `grep` + 人工 | 10 问；不含竞品名/倍数；npm 与 Pages 状态如实 |
| docs/releasing.md | 对照 check_package.py:171-179、nightly.yml:39-99 | 版本同步三处、tag/Release 步骤、nightly 标注 UTC 日期、npx 行为不写 pnpm 内部断言 |
| docs/index.html | §2.5 + M7 | 自包含；链接策略符合 Packet §7；无「在线」误述 |
| docs/assets/architecture.svg | §2.5 + M8 | XML 合法；调色板与 Packet §6 一致；无外链；深色底可读 |
| docs/.nojekyll | `ls -a docs` | 存在且为空；Pages 分支部署不改写文件 |
| docs/playbook.html | check_playbook + §2.2 + M9 | 五处编辑到位；无死锚点；`<title>` 保留 |
| locale/en.json、locale/zh.json | check_dsh_bundle + §2.4 | 仅 description 变更；三条工作线；JSON 合法 |
| CONTRIBUTING.md | 人工 | 新增「文档纪律」；1-10 条保留；指向 releasing.md |
| SECURITY.md | `git diff` | 仅新增段落；原两段语义不变 |
| CHANGELOG.md | M11 | 版本/日期/条目与 git 事实一致 |
| research/ | §2.3 + `git status` | 两个文件为重命名；README.md 声明「内部分析，不对外」；docs 下无残留 |
| 整体 | §2.0 | check_package 通过；npm pack 成功；无禁区路径改动（`git status` 只含允许路径） |

## 5. 本轮不判定（留待 Owner / 后续）

| 项 | 原因 |
|---|---|
| `docs/index.html` 与 `docs/playbook.html` 在线可访问 | Pages 未启用；push 后由 ORCH-01 启用 `main:/docs` 再验（§6-3） |
| npm 已发布 / `npx -y dsh-agent-mission-team@latest` | registry 仍 404；README 只写 GitHub 源并标「发布后可用」 |
| GitLab 实测 | 仓库只有映射表；本轮只验证「协议可映射」表述，不验证平台行为 |
| CodeBuddy 现场复现 | 本机未安装 codebuddy；以提交 19c8c9b 说明为证据，README 不得写「本机已验证/可复现」 |
| README.en.md 是否入 npm 包 | npm 强制收录该文件名（实测）；属 Owner 裁决项（§6-2），不作失败项 |

## 6. 结项前需 Owner 处理

1. **acceptance 在线条款**：`mission.json` 的「docs/index.html 与 docs/playbook.html 在 GitHub Pages 在线可访问」与「Pages 未启用」冲突，需重写为「push 后由 Owner 启用 Pages 并验证」，否则 Review 无法结项（DOCS-BRIEF §0 已记录）。
2. **README.en.md 打包口径**：实测 npm 对根目录 `README.en.md` 强制收录（与 `files` 白名单、`.npmignore` 无关；`README-en.md`、`EN.md` 才不入包）。选择 A（默认）：保留文件名，接受随包分发；选择 B：改名并在 allowed paths 内批准。
3. **启用 Pages**：push 后以 `main:/docs` 分支部署启用，然后由 ORCH-01 追加 README 一行「在线规范：<URL>」并复验 index/playbook 可访问；本计划不预写该行。

## 7. 失败与阻断处理

- `check_package.py` 红：按错误信息定位；若修复必须落在禁区文件（package.json、.github、scripts 等）→ **停止**，回 Owner/Review，不得绕过。
- B1/B2 字符串缺失、出现禁区词、出现「在线/已发布/本机已验证」→ **停止**，按 Packet §8 停止条件处理。
- 死链或锚点失效：先修链接；若是 CJK 锚点问题，改标题为 ASCII 并同步链接（Packet §7）。
- 需要新增第四种形态、运行时叙事、竞品对比或未验证数字 → **停止**并回 Review 重写文案。
- push 前必须附：`check_package.py` 输出、`npm pack --dry-run` 输出、§2 全部 grep 结果、M1-M12 勾选记录，写入 `EVIDENCE-001.md`。
