# REVIEW-002 — ATO-2026-004 delta 复核（REVIEW-001 修复 + 3 项新改动）

```text
[ROLE=REVIEWER][AGENT=REV-01][TYPE=REVIEW]
Mission: ATO-2026-004
Worktree: .worktrees/ATO-2026-004（branch mission/ATO-2026-004-docs，基于 main@7cbcab1，未提交）
Delta since: REVIEW-001
Result: APPROVE
Required changes: 无
Residual risk: 见 §5
May push: yes（代码侧无阻塞；ORCH-01 的 M1/M3/M7/M8 人工项与 Pages 启用在其后执行）
```

## 1. REVIEW-001 五项 Required changes 逐条确认

| # | 位置 | 现状 | 判定 |
|---|---|---|---|
| 1 | docs/quickstart.md:31 | 「期望：输出一行，含 profile、来源与版本。」 | 已修（与 bin:269-277 实际输出一致） |
| 2 | docs/quickstart.md:23 | 「期望：退出码 0，打印当前版本 `0.4.0`；来源在下一步 status 核对。」 | 已修（与 bin:183-196 一致） |
| 3 | SECURITY.md:9 | 「they are not part of the documentation site」 | 已修（不再称 published） |
| 4 | docs/index.html:56 | 深色新增 `:root{--soft:#c9c2b4;--accent:#ef9a86}`；:58 纸面容器内还原 `--soft:#4c5968;--accent:#c44a31` | 已修；对比度实测 10.11:1 / 8.21:1（原 2.5 / 3.72） |
| 5 | CONTRIBUTING.md:44 | 「一个 tarball 名 + 两条 npx 命令不能动」 | 已修（不再写「两条」） |

## 2. 三项新改动确认

1. **README.md:67 架构图**：`![团队与证据流：…](docs/assets/architecture.svg)`；`docs/assets/architecture.svg` 存在（7,953 B，`ls docs/assets/` 仅此一文件）。alt 与 SVG `<title>/<desc>` 及 index.html:121 图注一致（均为「三条工作线 / Sub-Agent 只有一层 / 证据写回 Git」），无矛盾。路径为仓库相对路径，符合 Packet §7「GitHub README 用仓库相对路径」；非外链、非 Pages 绝对地址，未越界。
2. **index.html 深色行内代码 + 窄屏规则**：新增 `code{background:#25313d;color:#e9e6de}`（:60）、`pre code{background:transparent;color:inherit}`（:61），均在 `@media (prefers-color-scheme: dark)`（:55-62）内；`:52 .figure-scroll img{min-width:900px}` 与 `pre{font-size:12px}` 在 `@media (max-width:640px)`（:51-53）内。`figure` → `.figure-scroll`（:117-120）→ `<img>`（:119）→ `<figcaption>`（:121）结构完整，图注保留在滚动容器外。`grep '<script|@font-face|fonts.googleapis|<link '` 无命中；无外链 CSS/JS/字体。深色行内代码对比度实测 10.62:1。
3. **SVG 字号上调**：字号分布 11.5/12/12.5/13/14.5/15.5/17/26（原最小 9.5）；`width="1200" height="640" viewBox="0 0 1200 640"` 未变；`xmllint --noout` 通过；无 `<script>`、`<image>`、`foreignObject`、`xlink:href`、`spawn`、无外链（仅 xmlns）；配色与结构未变（仍是不透明 `#fffdf8` 纸面）。结构/文案与 README/index 的图注一致。

## 3. 全量复跑（worktree 内）

```text
python3 scripts/check_package.py         → 末行 OK，exit 0（含 playbook 锚点、README 关键字、packed 清单、locale、icon、CLI）
npm pack --dry-run                       → dsh-agent-mission-team-0.4.0.tgz，44 files，63.4 kB
B1/B2（README.md / README.en.md）        → tarball 2/2，install 3/3，update 1/1，均连续原样
禁词扫描（README、README.en、docs/*.md、docs/*.html、docs/assets/*.svg）→ 无命中
research 隔离                            → pack 无 research/；docs/agent-team-os-* 无残留；全库对外文档零引用
相对链接（含新图片）                      → 全部存在；README `#三种形态怎么选` 与 EN `#choose-one-of-three-forms` 均有对应标题
git status                               → 仅允许路径：6 修改 + 2 重命名（docs→research）+ 9 未跟踪；无 package.json/cordis/paths.cjs/skills/agents/bin/scripts/.github/.codebuddy-plugin 改动
```

说明：playbook.html 的 `#abstract`…`#subagents` 在我用 Markdown-only 脚本初筛时被误报，原因是脚本不解析 HTML 的 `id`；`check_playbook`（check_package 内）已逐锚点校验通过，属工具误报，不是缺陷。

## 4. 判定

- 5 项修复全部落地且与 CLI 实际行为、站点措辞、字数口径一致。
- 3 项新改动均为增量（图片、深色细节、字号），未引入外部资源、未改结构/配色/尺寸、未新增主张。
- 机械闸门全绿：check_package OK、44 files、B1/B2、禁词、链接、research 隔离、禁区路径零改动。
- 结论：APPROVE，无 Required changes。

## 5. Residual risk

- **M1/M3/M7/M8**：首屏 1440×900 不滚动、CJK 锚点点击、深色模式与 SVG 目视可读性仍需 ORCH-01 浏览器实测；本次只做了代码与对比度层面验证（对比度均 ≥4.5:1，最小字号 11.5px 处 #657384 on #fffdf8 = 4.76:1）。
- **README.en.md 无架构图**：中文版 :67 有图，英文版同章节无图；不影响事实与链接，如需完全镜像可补，非阻塞。
- **npm 站点渲染**：README 用相对路径引用 `docs/assets/architecture.svg`；GitHub 可渲染，但发布到 npm 后 npmjs 对相对图片的解析不保证，属发布期问题（当前未发布）。
- **Pages 待启用**：index.html/playbook.html 在线可访问未验；README 与 index 均未写「在线」；启用后由 ORCH-01 复验。
- **README.en.md 在 44 files 内**：npm 强制收录，Owner 已裁定为非失败项。
- **SVG 字号上调**：框宽仅少量调整，理论上仍有余量；极窄视口下由 `.figure-scroll` 横向滚动兜底，最终以 M8 目视为准。
- **提交状态**：仅 2 个重命名已暂存，其余修改与 9 个新文件未暂存；push 前需 `git add -A`，确认提交内容与本轮复核一致。
- **CodeBuddy 2.188.1**：仍为提交说明级证据，本机不可复现；与禁区文件 platform-adapters.md:45 同口径。
