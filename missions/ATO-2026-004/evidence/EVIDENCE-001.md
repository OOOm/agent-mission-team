# Evidence

```text
[TEAM=Delivery][TYPE=EVIDENCE]
Mission: ATO-2026-004（文档产品化）
Task: 文档产品化实现（中文 README + docs 站点 + playbook、research 归位、locale、CONTRIBUTING/SECURITY/CHANGELOG；并按 DECISION-002 补写 README.en.md）
Agent: DEV-01（Parent Developer）
MR / PR: 未创建（本 Mission 不 push、不建远程 Issue/PR；改动在 worktree 分支 mission/ATO-2026-004-docs）
Commit: 未提交（A0，仅工作区改动）
Tests: python3 scripts/check_package.py → OK；npm pack --dry-run → exit 0，44 files；VERIFY-PLAN-001 §2 grep 断言全绿（含 README.en.md）
Artifacts: README.md、README.en.md、docs/quickstart.md、docs/faq.md、docs/releasing.md、docs/index.html、docs/.nojekyll、docs/playbook.html、research/（2 个 git mv + README.md）、locale/en.json、locale/zh.json、CONTRIBUTING.md、SECURITY.md、CHANGELOG.md
Worktree: <repo>/.worktrees/ATO-2026-004（base main@7cbcab1，包版本 0.4.0）
时点: 2026-12-02
Residual risk: Pages 未启用，index/playbook 的在线可访问不在本轮；SVG 由 DEV-01-A 交付；首屏口径按 ORCH-01 裁定取 CJK ≤420（实测 184）；README.en.md 被 npm 强制收录（见 §4-2）
Scope deviation: 无禁区路径改动（package.json、.github、scripts、skills、bin 等未动）
```

## 1. 改动清单（按 Packet §9 顺序）

1. `git mv docs/agent-team-os-assessment.md research/` 与 `git mv docs/agent-team-os-plan.html research/`；新增 `research/README.md`（内部分析声明：不对外、不入包、不被 Pages 托管）。两份原文件内容未改。
2. `docs/playbook.html` 五处精确编辑：删 TOC `#appendix` 行（原 69）、侧栏改「协议层与宿主无关 …三种适配」（原 71）、chip 改「宿主无关」（原 79）、删整个 appendix 节（原 546-558，含 2 个死链）、页脚改「协议层与宿主无关 · 三种适配：DSH / CodeBuddy / Codex」（原 562）。01-14 节、样式、其余 `#id` 未动。
3. 新建 `docs/quickstart.md`（DSH 主路径 6 步 + 清理 + CodeBuddy/Codex 各 2 行备选 + 「首次 npx 含下载，时间未实测」）、`docs/faq.md`（10 问）、`docs/releasing.md`（版本源与三处同步 / 发布前校验 / tag 与 Release / 固定版本 / nightly UTC / npx 可观察行为）、`docs/index.html`（单文件、内联 CSS、无 JS、无外链资源）、`docs/.nojekyll`（空文件）。index 的 md 链接一律 GitHub blob 绝对地址，站内只用 `playbook.html` 与 `assets/architecture.svg`。
4. 重写 `README.md`：按 Packet §3.2 的 13 段序列；首屏逐字采用 Packet §4 文案；B1/B2 三字符串按 §4 指定位置落位。
5. `locale/en.json`、`locale/zh.json`：只改 `meta.description`，统一 Discovery / Review / Delivery 三条工作线；`meta.title` 与 JSON 结构未动。
6. `CONTRIBUTING.md` 追加「文档纪律」（证据优先、B1/B2、docs 全量入包、research 不对外、发版见 releasing.md、改完跑校验）；`SECURITY.md` 追加英文静态站点段（无服务端/凭据/遥测，research 不发布）；新建 `CHANGELOG.md`（Unreleased + 0.4.0 2026-12-02 + 0.3.0 未打 tag 注记）。
7. `README.en.md`（DECISION-002 把写权限划给 DEV-01）：以 `README.md` 为母本逐段镜像，同结构、同事实、同链接目标；B1/B2 三字符串原样；CodeBuddy 只写 “Verified with CodeBuddy Code 2.188.1 (evidence: commit 19c8c9b)”；Codex 用户级目录写 “example; consult your client's documentation”；顶部注明规范性文档为 zh-CN，文末 `[中文](README.md)` 反向入口。

## 2. Commands

```bash
# C1 工作区状态
git -C <repo>/.worktrees/ATO-2026-004 status --short

# C2 包校验
cd <repo>/.worktrees/ATO-2026-004
npm_config_cache=/tmp/ato-npm-cache python3 scripts/check_package.py

# C3 打包
npm_config_cache=/tmp/ato-npm-cache npm pack --dry-run
npm_config_cache=/tmp/ato-npm-cache npm pack --dry-run --json   # 打包范围断言

# C4 CI 硬字符串（B1/B2）
grep -c 'dsh-agent-mission-team-0.4.0.tgz' README.md
grep -c 'npx -y github:OOOm/agent-mission-team install' README.md
grep -c 'npx -y github:OOOm/agent-mission-team update' README.md

# C5 禁区词
grep -nE '45 ?秒|180 ?秒|4×|快 ?[0-9]+ ?倍|企业级|生产级|任意 Git|Q05|Agent Team OS|Cursor|Devin|已上线|在线体验|社区活跃|下载量' \
  README.md docs/quickstart.md docs/faq.md docs/releasing.md docs/index.html docs/playbook.html

# C6 research 归位与对外零链接
ls docs/agent-team-os-* 2>/dev/null && echo FAIL || echo ok
grep -rn 'agent-team-os' --include='*.md' --include='*.html' --exclude-dir=research --exclude-dir=missions .
ls research/

# C7 locale
python3 - <<'PY'
import json
for n in ('en', 'zh'):
    m = json.load(open(f'locale/{n}.json'))['meta']
    assert m['title'] and m['description'], n
    print(n, ':', m['description'])
PY

# C8 index/SVG 自包含
grep -nE '<script|<link[^>]+href="https?://|@import|fonts\.googleapis|https?://[^"]*\.(css|js|woff)' \
  docs/index.html docs/assets/architecture.svg || echo ok
python3 -c "import xml.etree.ElementTree as ET; ET.parse('docs/assets/architecture.svg'); print('svg ok')"

# C9 playbook 锚点自检（check_package 已兜底，另跑一次）
python3 - <<'PY'
from html.parser import HTMLParser
class P(HTMLParser):
    def __init__(self): super().__init__(); self.ids=set(); self.anchors=[]
    def handle_starttag(self, tag, attrs):
        d=dict(attrs)
        if d.get('id'): self.ids.add(d['id'])
        if tag=='a' and (d.get('href') or '').startswith('#'): self.anchors.append(d['href'][1:])
p=P(); p.feed(open('docs/playbook.html',encoding='utf-8').read())
print('ids:', len(p.ids), 'anchors:', len(p.anchors),
      'broken:', sorted({a for a in p.anchors if a not in p.ids}))
PY

# C10 相对链接存在性（排除锚点/外链）
python3 - <<'PY'
import re, os
for f in ['README.md','docs/quickstart.md','docs/faq.md','docs/releasing.md','CHANGELOG.md','research/README.md']:
    base = os.path.dirname(f)
    for l in re.findall(r'\[[^\]]*\]\(([^)]+)\)', open(f, encoding='utf-8').read()):
        if l.startswith('http') or l.startswith('#'): continue
        t = os.path.normpath(os.path.join(base, l.split('#')[0]))
        print(f, '->', l, 'OK' if os.path.exists(t) else 'MISSING')
PY

# C11 首屏字符预算
python3 - <<'PY'
import re
first = open('README.md', encoding='utf-8').read().split('## 30 秒看懂差异')[0]
print('total(no newline):', len(first.replace('\n','')),
      'non-space:', len(re.sub(r'\s','',first)),
      'CJK:', sum(1 for c in first if '\u4e00' <= c <= '\u9fff')),
      'links:', len(re.findall(r'\]\(', first)),
      'install cmds:', first.count('agent-mission-team install'))
PY
```

## 3. Results

**C1 `git status --short`**

```text
 M CONTRIBUTING.md
 M README.md
 M SECURITY.md
 M docs/playbook.html
 M locale/en.json
 M locale/zh.json
R  docs/agent-team-os-assessment.md -> research/agent-team-os-assessment.md
R  docs/agent-team-os-plan.html -> research/agent-team-os-plan.html
?? CHANGELOG.md
?? README.en.md
?? docs/.nojekyll
?? docs/assets/            （DEV-01-A 交付的 architecture.svg，本 lane 未编辑）
?? docs/faq.md
?? docs/index.html
?? docs/quickstart.md
?? docs/releasing.md
?? research/README.md
```

- 两个内部文档显示 `R`（重命名），不是 D+A；除 `docs/assets/`（DEV-01-A）外，全部改动都落在本 lane 所有权内。

**C2 `check_package.py`**

```text
OK: package, docs, DSH bundle, npx entry, CodeBuddy plugin/marketplace, skill, example Mission, initializer, and packed files are valid
exit=0
```

**C3 `npm pack --dry-run`**

```text
filename: dsh-agent-mission-team-0.4.0.tgz
package size: 63.2 kB
unpacked size: 199.0 kB
total files: 44
exit=0
```

- 基线（FACTS-AUDIT-001）：39 files / 204.0 kB unpacked（含两份内部文档）；本 lane 移出 2 个内部文件（-78.4 kB），新增 6 个 docs 文件（SVG 计 7.9 kB），净 44 files / 199.0 kB；README.en.md 被 npm 强制收录（实测，与 `files` 白名单无关，见 §4-2）。
- `CHANGELOG.md` 不在包内：`package.json` 的 `files` 未列它，`check_packed_files` 也不要求；属禁区文件，未改。

**C4 B1/B2 计数**

```text
dsh-agent-mission-team-0.4.0.tgz          → 2
npx -y github:OOOm/agent-mission-team install → 3
npx -y github:OOOm/agent-mission-team update  → 1
```

- B1 出现在 §「安装的其他方式 → 固定到 Release」与「本地目录、npm pack 与宿主备选」；B2-install 出现在首屏代码块、三种形态表、5 分钟上手第 2 步；B2-update 出现在 §「安装的其他方式 → 升级」。三条子串连续、未换行、未改空格。

**C5 禁区词**：`no output`（7 个文件全过，含 README.en.md；英文侧另跑 strict 扫描：45s/180s/4×/times faster/enterprise/production-grade/any git/Q05/Agent Team OS/Cursor/Devin/online/published/stars/download counts/community 均无命中）。额外全量扫描（含 CHANGELOG/CONTRIBUTING/SECURITY/research/README.md）亦无命中；CHANGELOG 初稿含「Q05」一词，已改写为「外部项目案例附录」，避免该 token 在仓库任何对外文件中出现。

**C6 research 归位**

```text
ok            # docs/agent-team-os-* 不存在
ok            # 排除 research/ 与 missions/ 后，全仓库无 agent-team-os 引用
README.md
agent-team-os-assessment.md
agent-team-os-plan.html
```

**C7 locale**（仅 `meta.description` 变化）

```text
en : Git-native Mission Team workflow: one requirement becomes one Mission, orchestrated by an Owner-Agent across Discovery, Review, and Delivery lanes, with explicit human approval and Git-based handoffs.
zh : Git-Native 的 Mission 团队协作规范：一个需求对应一个 Mission，由 Owner-Agent 编排 Discovery、Review、Delivery 三条工作线，执行前需获得用户明确批准，交接证据沉淀在 Git 中。
```

**C8 自包含**

```text
ok            # index.html 无 <script>、无外链 CSS/JS/字体、无 @import
svg ok        # docs/assets/architecture.svg XML 合法（DEV-01-A 交付）
```

- index.html 内仅 3 个绝对 URL，均为 `https://github.com/OOOm/agent-mission-team` 及其 `blob/main/docs/{quickstart,faq}.md`；站内链接只有 `playbook.html` 与 `assets/architecture.svg`。标签开合配平（div/section/table/tr/td/ul/li/p/pre/figure/details 等逐一核过），`<title>` 非空，无 JS。

**C9 playbook 锚点**

```text
ids: 14 anchors: 14 broken: []
```

- 14 节编号 01-14 连续；已无 `#appendix`、无 `id="appendix"`、无 `Q05`、无「任意 Git」、无「平台无关」。

**C10 相对链接**

- README → `docs/quickstart.md`、`docs/playbook.html`、`docs/releasing.md`、`docs/faq.md`、`CONTRIBUTING.md`、`SECURITY.md`、`CHANGELOG.md`、`LICENSE`：全部 OK。
- README ↔ `README.en.md`：双向 OK（README 末尾 `[English](README.en.md)`，英文版末尾 `[中文](README.md)`）。
- docs/*.md 互链只用本目录文件名，无 `../` 越界；`research/` 无任何对外入链。

**C11 首屏字符预算**

```text
total(no newline): 679   non-space: 625   CJK: 184
links: 3   install cmds: 1
```

- 首屏主体与 Packet §4 文案逐字一致；按 lead 复审意见做了两处术语修正（`不 spawn` → `不拉起子 Agent（spawn）`、`两个本地脚本` → `几个本地校验脚本`），比 Packet 原文多 12 字符。口径问题不是本 lane 引入的，见 §4。

**C12 `README.en.md` 校验**

```text
B1 tarball 名: 2   B2-install: 3   B2-update: 1
锚点: ## Choose one of three forms → #choose-one-of-three-forms（slug 复算一致）
strict 扫描: 无命中（见 C5）
```

- 13 段结构与中文版一一对应；表格、代码块、命令、版本号、链接目标同源；顶部有一行「The normative documentation is the Chinese README」；文末 `[中文](README.md)`。

## 4. 偏差与口径冲突

1. **首屏 ≤420 字符口径：已由 ORCH-01 裁定为「CJK 字符 ≤420」，文案不改**。实测首屏 CJK 184（达标）、总字符 679（含 2 行代码与英文 token）；Packet §4 原文同法计数为 667 / CJK 179。VERIFY-PLAN-001 M2 按 CJK 口径执行，本条不再视为冲突。
2. **README.en.md 已交付，但会随 npm 包分发**：DECISION-002 把写权限划给 DEV-01，文件已落地且与中文版双向可达。实测 `npm pack` 会强制收录根目录 `README.en.md`（44 files 中含它），与 `files` 白名单和 `.npmignore` 无关；这属 Packet §8/§10-2 的已知项，非本 lane 可改（`package.json` 为禁区）。
3. **`docs/assets/architecture.svg` 由 DEV-01-A 交付**，本 lane 只引用、未编辑；index.html 的 `<img>` 指向它，alt 与图注按 Packet §6 语义撰写。
4. **CHANGELOG.md 不入 npm 包**（`package.json` `files` 未列，禁区）；GitHub 上的 README 链接仍成立，但安装后的用户拿不到该文件。

## 5. Not covered

| 项 | 原因 | 归属 |
|---|---|---|
| 中英并排一致性（M12） | 英文版已交付并逐段对照（结构/命令/链接/事实同源），最终并排抽检仍建议 Review 做 | Review（人工） |
| `docs/assets/architecture.svg` 的视觉规格与深色底可读性（M8） | 同上，本 lane 只做 XML 合法与无外链的自包含检查 | DEV-01-A / Review |
| 首屏 1440×900 不滚动（M1）与 index.html 渲染/深色仿真（M7） | 本 lane 未做浏览器渲染验证；首屏字符预算已按 §4 记录（见 §4-1） | Review（人工） |
| GitHub 渲染后 `#三种形态怎么选` 锚点可点（M3） | 需 push 后在 GitHub 上点验；标题与链接用同一串 CJK，按 GitHub slug 规则应一致 | ORCH-01 / Review |
| Pages 在线可访问 | Pages 未启用；push 后由 ORCH-01 以 `main:/docs` 启用并追加 README 在线入口行 | ORCH-01 / Owner |
| npm 已发布 / `@latest` 渠道 | registry 仍 404；只写 GitHub 源并标「发布后可用」 | 后续 Mission |
| CodeBuddy 现场复现 | 本机未安装 codebuddy；按 Owner 裁定只引提交 19c8c9b 提交说明，未写「本机已验证/可复现」 | Owner 裁定（已闭） |
| M9 人工浏览器走查 playbook | 已用 grep + 锚点解析覆盖 Q05/死锚点/编号连续性，浏览器外观未扫 | Review（人工） |

## 6. Lead 复审修正（2026-12-02，全部已落地）

| # | 指令 | 落点 | 结果 |
|---|---|---|---|
| 1 | 「不 spawn」首现加括注 | `README.md:9`、`docs/index.html` 价值卡 | 改为「不拉起子 Agent（spawn）、不改文件」 |
| 2 | 「只有 Skill、模板和两个本地脚本」不准确 | `README.md:11`、`docs/index.html` 零运行时卡 | 改为「只有 Skill、模板和几个本地校验脚本」（仓库另有 `scripts/check_package.py`、`scripts/install_codebuddy.py`） |
| 3 | SECURITY 新增段口吻早于 Pages 启用 | `SECURITY.md` | “The documentation published from `docs/`” → “The documentation under `docs/`” |
| 4 | CONTRIBUTING 不写轮次 | `CONTRIBUTING.md` 文档纪律第 2 条 | 「本轮为」→「当前为」 |
| 5 | CHANGELOG 0.3.0 状态 | `CHANGELOG.md` | `[0.3.0] - 未打 tag` → `[0.3.0] - 未发布`，正文保留「历史提交中出现、无 tag」说明 |
| 6 | 复核 CJK 锚点 | `README.md` 标题 + 链接 | 按 github-slugger 规则计算：`## 三种形态怎么选` → `三种形态怎么选`，与链接 `#三种形态怎么选` 完全一致，未改名（Packet §7 第一选择） |
| 7 | index 无「在线/已上线」、安装块与 README 一致 | `docs/index.html` | `grep 在线/已上线` 无命中；`<pre><code>` 内容与 README 首屏代码块逐字相同（程序比对 True） |

修正后重跑：`check_package.py` → OK（exit 0）；`npm pack --dry-run` → `dsh-agent-mission-team-0.4.0.tgz`，43 files / 60.0 kB；B1/B2 计数 2 / 3 / 1；禁区词无命中；research 归位 ok / 对外零链接 ok；首屏 679 字符（CJK 184）。

残留（非本 lane 文件）：`docs/assets/architecture.svg`（DEV-01-A 交付）图内仍有一处 `批准前：不 spawn、不改文件` 的简写标签，与 README 新的括注写法不完全一致；如要求全文统一，需 DEV-01-A 调整该 SVG。

## 7. DECISION-002 变更与 README.en.md 交付（2026-12-02）

- 裁决：选 A。`README.en.md` 写权限由 DEV-01-A 划给 DEV-01；DEV-01-A 只保留 `docs/assets/architecture.svg`。DECISION-002 已记录，mission.json assignments 与 TEAM_CHARTER 已更新（由 lead/ORCH-01 执行，本 lane 未改 missions/ 下其他文件）。
- 交付：`README.en.md` 新建，以 `README.md` 为母本逐段镜像 13 段结构；顶部一行 “The normative documentation is the Chinese README (`README.md`); this page is an English mirror.”；文末 `[中文](README.md)`。中文版未改动（除 §6 的两处术语修正）。
- 复跑结果（补写 README.en.md 后）：

```text
python3 scripts/check_package.py → OK，exit 0
npm pack --dry-run → dsh-agent-mission-team-0.4.0.tgz，44 files，63.2 kB（unpacked 199.0 kB）
B1/B2（README.en.md）→ 2 / 3 / 1
README ↔ README.en.md 双向链接 → 均存在
VERIFY §2.2 禁区词（含 README.en.md）→ 无输出
VERIFY §2.6 打包范围 → 9 项齐全，research/ 未入包，README.en.md 在包内（npm 强制收录，已知项）
```

- 英文侧术语对照：`Mission`、`Owner-Agent`、`Mission Team`、`Team Manifest`、`Implementation Packet`、`Discovery / Review / Delivery`、`Sub-Agent` 原样；CodeBuddy 语句为 “verified with CodeBuddy Code 2.188.1 (evidence: commit 19c8c9b)”；Codex 用户级目录为 “example; consult your client's documentation”。
- 仍开放（非本 lane）：Pages 启用与在线入口由 ORCH-01 在 push 后处理；SVG 图内 “不 spawn” 简写标签归属 DEV-01-A；M1/M7/M8 与 M12 的浏览器/并排人工项归 Review。

## 8. REV-01 final review 修复（REVISE ×5 + Owner 视觉增强，2026-12-02）

| # | 位置 | 改动 |
|---|---|---|
| 1 | `docs/quickstart.md`（status 一步） | 「显示 profile、来源、版本三行」→「输出一行，含 profile、来源与版本」（bin 只输出一行） |
| 2 | `docs/quickstart.md`（install 一步） | 「退出来源 … 与版本 0.4.0」→「退出码 0，打印当前版本 `0.4.0`；来源在下一步 status 核对」（install 收尾只打印版本与重启提示） |
| 3 | `SECURITY.md` 静态站点段 | "not part of the published site" → "not part of the documentation site"（Pages 未启用） |
| 4 | `docs/index.html` 深色模式 | 在 `@media (prefers-color-scheme: dark)` 内补 `:root{--soft:#c9c2b4;--accent:#ef9a86}`；**同一规则内**给 paper 容器（`header.top`/.card/figure/.table-wrap）还原 `--soft:#4c5968;--accent:#c44a31`，避免纸面上的说明文字与链接在深色模式失去对比 |
| 5 | `CONTRIBUTING.md` 文档纪律第 2 条 | 「两条硬字符串不能动」→「一个 tarball 名 + 两条 npx 命令不能动」 |
| 6 | `README.md`「工作方式」 | 8 阶段代码块之后、三条工作线段落之前插入 `![团队与证据流：…](docs/assets/architecture.svg)`，alt 与 `docs/index.html` 的 `<img alt>` 同一语义；其余文字未动 |

复跑结果（全部在修复后执行）：

```text
python3 scripts/check_package.py → OK，exit 0
npm pack --dry-run → dsh-agent-mission-team-0.4.0.tgz，44 files，63.3 kB（unpacked 199.2 kB）
B1/B2（README.md）→ 2 / 3 / 1
VERIFY §2.2 禁区词（7 个文件）→ 无输出
相对链接（含图片语法）→ missing 0；README → docs/assets/architecture.svg 存在（7934 B，DEV-01-A 交付）
docs/index.html → 无 <script>，标签配平
深色对比：--soft #c9c2b4 on #101820 = 10.1:1；--accent #ef9a86 on #101820 = 8.2:1；纸面 --soft #4c5968 on #fffdf8 = 7.0:1
```

- 首屏未受影响：图片位于第 7 段「工作方式」，首屏仍为 679 字符 / CJK 184 / 3 链接 / 1 安装命令。
- 视觉项（M7/M8 深色与图片渲染）仍需 Review 在浏览器确认；本条只给出 token 对比度计算与结构检查。

## 9. 深色模式行内 code 对比修复（2026-12-02）

问题：`p code` 的 `background:var(--page)` 在深色下仍是浅色 #e7e3d9，而段落文字继承浅色系，实测 `#install .hint code` 约 1.2:1。

修复（`docs/index.html`，只加 CSS，结构未动）：在 `@media (prefers-color-scheme: dark)` 末尾补

```css
code,p code,li code,td code{background:#25313d;color:#e9e6de}
pre code{background:transparent;color:inherit}
```

- 选择器写成 `code,p code,li code,td code`：基础规则 `td code,p code,li code{background:var(--page)}` 的特异度是 (0,0,2)，单写 `code` 会被它压过，必须同特异度并在媒体查询内后置才能生效。
- `pre code` 单独还原为透明 + 继承，避免代码块内部出现一块不同深浅的底。
- 深色下纸面卡片内的 `td code` 变成深底浅字 chip（Owner 已认可，更一致）。

自检方式（等价于浏览器计算样式）：解析 `index.html` 的 `<style>`，把基础规则与深色媒体块拆开，按「最右 token 命中目标元素 + 祖先匹配 + 特异度 + 源码顺序」逐属性求胜出声明，再按 WCAG 公式算对比度：

```text
#install .hint code   bg=#25313d  fg=#e9e6de  contrast=10.62:1
section li code       bg=#25313d  fg=#e9e6de  contrast=10.62:1
td code               bg=#25313d  fg=#e9e6de  contrast=10.62:1
pre code（回归）      bg=#172231  fg=#fffdf8  contrast=15.77:1
```

复跑：`check_package.py` → OK（exit 0）；`npm pack --dry-run` → `dsh-agent-mission-team-0.4.0.tgz`，44 files，63.3 kB（unpacked 199.4 kB）；`docs/index.html` 仍无 `<script>`、标签配平；浅色模式规则未改（新规则只在 dark 媒体查询内）。

## 10. 移动端架构图与代码块可用性修复（2026-12-02）

问题（390×844 实测）：`docs/index.html` 的 SVG 被压到约 340px 宽，图内文字不可读；`pre` 在窄屏被横向裁切。

修复（HTML + CSS，结构性文本未动）：

- `<figure>` 内新增 `<div class="figure-scroll">` 包裹 `<img>`，`<img>` 原属性与 `<figcaption>` 原文未改。
- CSS：`figure img{…}` 替换为 `.figure-scroll{overflow-x:auto;-webkit-overflow-scrolling:touch}` + `.figure-scroll img{display:block;width:100%;height:auto;border-radius:8px}`。
- 新增 `@media (max-width:640px){ .figure-scroll img{min-width:900px} pre{font-size:12px} }`；`pre` 的 `overflow-x:auto` 保持不变。

自检方式：Playwright + Chromium（本机 `~/npm-global/bin/playwright`，chromium-1243）直接打开 `file://…/docs/index.html` 取 `window.innerWidth` / `documentElement.scrollWidth` / `getComputedStyle`：

```text
390×844   innerWidth=390  docScrollWidth=390  bodyScrollWidth=390（无整页横向溢出）
          .figure-scroll clientWidth=312  scrollWidth=900  scrollable=true  imgWidth=900
          pre font-size=12px  overflow-x=auto
1440×900  innerWidth=1440 docScrollWidth=1440  .figure-scroll clientWidth=882  imgWidth=882（自适应满宽）
深色（真实计算样式）
          #install .hint code  bg=rgb(37,49,61)  color=rgb(233,230,222)  10.62:1
          .card p code         bg=rgb(37,49,61)  color=rgb(233,230,222)  10.62:1
          table td code        bg=rgb(37,49,61)  color=rgb(233,230,222)  10.62:1
          pre code             transparent 继承 pre 底 #172231 / 字 #fffdf8  15.77:1
浅色（未受影响）
          #install .hint code  bg=rgb(231,227,217) color=rgb(76,89,104)   5.58:1
          table td code        bg=rgb(231,227,217) color=rgb(23,34,49)    12.51:1
```

- 说明：页面没有 `section li code` 的实例（「不适用」列表未含行内代码），改用同一选择器族的 `.card p code` 与 `table td code` 覆盖；两者与 `#install .hint code` 同一条 dark 规则。
- 复跑：`check_package.py` → OK（exit 0）；`npm pack --dry-run` → `dsh-agent-mission-team-0.4.0.tgz`，44 files，63.4 kB（unpacked 199.6 kB）。
- 浏览器脚本放在 `/tmp`，未写入仓库。

## 11. 中英架构图一致性补丁（REV-002 APPROVE，2026-12-02）

- 变更：`README.en.md` 在 8 阶段代码块之后、`The three lanes are a coarser division of labour:` 之前插入 `![Team and evidence flow: …](docs/assets/architecture.svg)`；alt 与中文版 `![团队与证据流：…]` 语义一致。其余内容未动。
- 校验：`README.en.md → docs/assets/architecture.svg` 存在（7953 B）；两 README 的全部相对链接逐条存在性检查通过。
- 复跑：`check_package.py` → OK（exit 0）；`npm pack --dry-run` → `dsh-agent-mission-team-0.4.0.tgz`，44 files，63.4 kB（unpacked 199.8 kB）。

## 12. Pages 在线入口更新（2026-12-02）

- 前置状态变化：Pages 已由 Owner 以 `main:/docs` 启用并验证；`https://ooom.github.io/agent-mission-team/` 的 index、playbook.html、assets/architecture.svg 均返回 200。§5「Pages 在线可访问」一行自此满足（历史记录保留，不改写）。
- `README.md`：首屏第三条 `[规范全文](docs/playbook.html)（HTML 源文件）` → `[在线规范](https://ooom.github.io/agent-mission-team/playbook.html)`；「工作方式」段末 `完整规范见 [playbook.html](docs/playbook.html)（HTML 源文件，下载后用浏览器打开）。` → `完整规范见[在线规范](https://ooom.github.io/agent-mission-team/playbook.html)。`
- `README.en.md`：首屏第三条 `[Full specification](docs/playbook.html) (HTML source file)` → `[Full specification](https://ooom.github.io/agent-mission-team/playbook.html)`；「How it works」段末 → `The full specification is the [online playbook](https://ooom.github.io/agent-mission-team/playbook.html).`
- 首屏链接数保持 3（两版各自核对）；其余结构、命令与链接未动。

验证：

```text
curl 200  https://ooom.github.io/agent-mission-team/
curl 200  https://ooom.github.io/agent-mission-team/playbook.html
curl 200  https://ooom.github.io/agent-mission-team/assets/architecture.svg
check_package.py → OK，exit 0
npm pack --dry-run → dsh-agent-mission-team-0.4.0.tgz，44 files，63.5 kB（unpacked 200.1 kB）
B1/B2（README.md）→ 2 / 3 / 1
```

## 13. 集成、发布与结项验证（ORCH-01，2026-12-02）

- 分支：`mission/ATO-2026-004-docs` → rebase 到 `main@75f24cc` → fast-forward `main` → push。
  - 首个提交 `e094b91`（rebase 前为 `f0a0aab`）：17 files changed，817 insertions(+)，204 deletions(-)。
  - 第二个提交 `ffd0e48`：在线规范入口，2 files changed。
- 冲突处理：`75f24cc`（并行 CI 提交）同时改了 `README.md` 与 `scripts/check_package.py`。解决方式：README 采用本 Mission 重写版；把上游 nightly「盖章提交、强制移动 tag、nightly 提交不在 main 上」的事实补进 `docs/releasing.md` 与 `CHANGELOG.md`，未丢失上游信息；`scripts/check_package.py` 的上游改动未触碰。
- CI（GitHub Actions `validate`）：`46826954741`（e094b91）success；`46827138678`（ffd0e48）success。
- Pages：Owner 以 `main:/docs` 分支部署启用；`pages build and deployment` 两次 success；状态 `built`。
- 线上验证（curl）：`/`、`/playbook.html`、`/assets/architecture.svg` 均 200。
- 浏览器验证（Tabbit，1440×900 与 390×844）：
  - 线上首页：定位、三条价值、安装命令、链接在首屏可见；`scrollWidth == innerWidth`。
  - 深色：行内代码对比 10.62:1；浅色 5.58–12.51:1。
  - 移动端：`.figure-scroll` 可横向滚动（client 312 / scroll 900），整页无横向溢出。
  - GitHub README：`article img[src*="architecture"]` complete=true，naturalSize 1200×640，SVG 渲染正常。
  - 线上 playbook：14 个 TOC 锚点、无 Q05、无附录、chip 为「宿主无关」。
- 合并后复跑（main checkout）：`check_package.py` → OK；`npm pack --dry-run` → 44 files。
- 残余风险：
  1. `README.en.md` 被 npm 强制收录（Root README 规则），已按 DECISION-002 接受。
  2. `skills/agent-mission-team/references/platform-adapters.md:45` 仍写 “Verified with CodeBuddy Code 2.188.1”，本 Mission 禁区未动，与 README 口径一致但证据强度仍只是提交说明。
  3. Pages 依赖仓库设置（main:/docs）；若后续改分支或目录需同步。
  4. `docs/*.md` 在 Pages（.nojekyll）下按原文返回，站内链接一律走 GitHub blob，避免误判 404。
