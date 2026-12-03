# REVIEW-001 — ATO-2026-004 push 前复核

```text
[ROLE=REVIEWER][AGENT=REV-01][TYPE=REVIEW]
Mission: ATO-2026-004
Worktree: .worktrees/ATO-2026-004
Branch: mission/ATO-2026-004-docs（基于 main@7cbcab1，未提交）
Decision reviewed: DECISION-001 / D10；IMPLEMENTATION-PACKET-001；VERIFY-PLAN-001
Result: REVISE
Required changes: 5 条（§4，均为小改，改完可直接复跑 §6）
Residual risk: 见 §5
May merge/push: no（修完 §4 并由 ORCH-01 完成 M1/M3/M7/M8 人工项后改为 yes）
```

## 1. 复核范围与现场证据

- `git status --short`：6 个修改（CONTRIBUTING、README、SECURITY、playbook、locale en/zh）、2 个重命名（docs/agent-team-os-* → research/，已暂存）、9 个未跟踪（README.en、CHANGELOG、docs/{.nojekyll,assets/,faq,index,quickstart,releasing}、research/README.md）；未触及禁区路径。
- `python3 scripts/check_package.py` → 末行 OK，exit 0。
- `npm pack --dry-run` → `dsh-agent-mission-team-0.4.0.tgz`，**44 files**，199.0 kB unpacked。
- B1/B2：README.md 中 `dsh-agent-mission-team-0.4.0.tgz` ×2（:94、:106）、`npx -y github:OOOm/agent-mission-team install` ×3（:14、:30、:41）、`… update` ×1（:86），均连续原样；README.en.md 同：×2 / ×3 / ×1。
- 首屏 M2：README.md 前 20 行 Han 字符 **184**（≤420，按 ORCH-01 裁定口径）。
- 禁区词全扫（README、README.en、docs/*.md、docs/*.html、docs/assets/*.svg）无命中：无 45 秒/180 秒/4×/倍数/企业级/生产级/任意 Git/Q05/竞品名/已上线/在线体验/star/下载量。
- 链接：README、README.en、docs/*.md、index.html 的相对链接与自锚点全部存在（唯一命中是 playbook 的 `data:image/svg+xml` favicon，属误报）；playbook 经 check_playbook 校验，无 `#appendix`、无 Q05。
- research：`git status` 为 R；`npm pack` 清单不含 `research/`；`grep -rn 'agent-team-os' --exclude-dir=research --exclude-dir=missions` 为空；`docs/agent-team-os-*` 无残留。
- locale：仅 `meta.description` 变更（en/zh 均为 Discovery / Review / Delivery 三条工作线），`meta.title` 未动。
- CodeBuddy 表述：README.md:36、README.en.md:38、docs/quickstart.md:76 均只引「已在 CodeBuddy Code 2.188.1 上验证（证据：提交 19c8c9b 提交说明）」；全文无「本机已验证/可复现」。
- Codex 路径：README.md:108、README.en.md:110、quickstart:85 均标「示例，以客户端文档为准」。
- npm/Pages：faq 明确 npm 未发布；README/index 无「在线/已上线」。
- CHANGELOG：0.4.0 = 2026-12-02（tag `v0.4.0` = cc0738c）；0.3.0 注记为「未发布、无 tag」，与 `git tag -l` 一致。
- index.html：单文件内联 CSS，无 `<script>`、无外链 CSS/JS/字体；SVG XML 合法、无外链、纸面不透明。

## 2. 通过项清单

- B1/B2 三字符串连续、中英一致；README.en 与中文版同结构、同命令、同链接。
- 首屏 184 Han 字符、只 1 条安装命令 + 1 行校验 + 3 个链接；锚点 `#三种形态怎么选` 与 `#choose-one-of-three-forms` 均有对应标题。
- playbook 五处编辑全部落地（TOC、侧栏、chip、附录整节、footer），无死锚点。
- research 归位、零外链、不进包；文件内容确为纯重命名（diff stat 0/0）。
- locale 三条工作线；CONTRIBUTING 文档纪律、SECURITY 静态站点段已补；CHANGELOG 与 git 事实一致。
- 打包 44 files；README.en.md 在包内，按 Owner 裁定记为非失败项。

## 3. 判定依据

- `check_package.py` 与 `npm pack --dry-run` 通过；全部机械约束（B1/B2、锚点、打包范围、禁词）满足。
- 但文档正文有 2 处事实与 CLI 实际输出不符、1 处越界措辞、1 处深色模式对比度不达 AA、1 处数量表述错误，均在 5 分钟内可改，故结果为 REVISE。

## 4. Required changes（逐条改法）

1. **docs/quickstart.md:31** — 现「期望：显示 profile、来源、版本三行。」与 `status` 实际输出不符：bin 对每个 profile 只打印**一行** `profile「ato-demo」：<spec>，版本 <v>`（bin/dsh-agent-mission-team.mjs:269-277）。改为：「期望：输出一行，包含 profile、来源与版本，例如 `profile「ato-demo」：github:OOOm/agent-mission-team，版本 0.4.0`。」
2. **docs/quickstart.md:23** — 现「期望：退出码 0，输出来源 `github:OOOm/agent-mission-team` 与版本 `0.4.0`。」CLI 的 install 收尾只打印当前版本与重启提示（bin:183-196），不保证打印来源。改为：「期望：退出码 0，并打印当前版本 `0.4.0`；来源在下一步 `status` 中核对。」
3. **SECURITY.md:9** — 现「they are not part of the published site」把站点说成已发布（Pages 尚未启用）。改为「they are not part of the documentation site」，其余不变。
4. **docs/index.html:50-54** — 深色模式下 `.hint`/`footer` 用 `--soft:#4c5968`、链接用 `--accent:#c44a31`，在 `#101820` 上对比度为 2.5:1 与 3.72:1（低于 AA 4.5:1）。在 `@media (prefers-color-scheme: dark)` 内补一行 `:root{--soft:#c9c2b4;--accent:#ef9a86}`（对比度 10.1:1 / 8.2:1），纸面卡片配色保持不变。
5. **CONTRIBUTING.md:44** — 现「两条硬字符串不能动」实际列了 3 条（tarball 名 + install + update）。改为「三条硬字符串不能动」，或「一个 tarball 名 + 两条 npx 命令不能动」。

## 5. Residual risk

- **M1 首屏不滚动**：1440×900 需 ORCH-01 浏览器实测；本复核只能确认 184 Han 字符预算。
- **M3 锚点**：`#三种形态怎么选` 依赖 GitHub CJK slug 规则，需渲染后点击验证；失败则按 Packet §7 改 ASCII 标题。
- **M7 深色模式**：修完第 4 条后需在 DevTools 深色仿真下复看；**M8 SVG**：需在深/浅背景各看一次（SVG 内部为不透明纸面，理论可读）。
- **Pages 待启用**：index.html/playbook.html 在线可访问未验，README 与 index 均未写「在线」；启用后由 ORCH-01 追加并复验。
- **README.en.md 在 npm 包内**（44 files 含之）：npm 强制收录，Owner 已裁定为非失败项；若后续要求严格不入包，需改名（README-en.md）并同步链接。
- **CodeBuddy 2.188.1**：仅提交说明级证据，本机不可复现；与禁区文件 platform-adapters.md:45 同口径，后者本轮不动。
- **npm 未发布**：依据 DOCS-BRIEF §0 的 registry 404，本次未联网复验。
- **提交状态**：当前仅两个重命名已暂存，其余修改与 9 个新文件未暂存；push 前需 `git add -A`，确认提交内容与本次复核一致（尤其 docs/assets/ 与 .nojekyll）。
- **文件数**：44 files 是当前快照；修完第 4/5 条后若未增删文件应保持 44。

## 6. 修复后复验命令

```bash
python3 scripts/check_package.py                       # OK
npm_config_cache=/tmp/ato-npm-cache npm pack --dry-run  # 44 files，0.4.0
grep -c 'dsh-agent-mission-team-0.4.0.tgz' README.md                                  # ≥1
grep -c 'npx -y github:OOOm/agent-mission-team install' README.md                     # ≥1
grep -c 'npx -y github:OOOm/agent-mission-team update' README.md                      # ≥1
grep -nE '45 ?秒|180 ?秒|4×|快 ?[0-9]+ ?倍|企业级|生产级|任意 Git|Q05|Agent Team OS|已上线|在线体验' \
  README.md README.en.md docs/*.md docs/*.html docs/assets/*.svg                       # 无输出
grep -rn 'agent-team-os' --exclude-dir=research --exclude-dir=missions .              # 无输出
ls docs/agent-team-os-* 2>/dev/null                                                    # 无输出
python3 -c "import xml.etree.ElementTree as ET; ET.parse('docs/assets/architecture.svg')"  # 无异常
grep -nE '<script|<link[^>]+href="https?://|@import|fonts\.googleapis' docs/index.html docs/assets/architecture.svg  # 无输出
```

改完这 5 条 + ORCH-01 的 M1/M3/M7/M8 通过后，可更新为 Result: APPROVE / May merge/push: yes。
