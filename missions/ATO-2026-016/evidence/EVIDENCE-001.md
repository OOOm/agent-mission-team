# Evidence

```text
[TEAM=][TYPE=EVIDENCE]
Mission:
Task:
MR / PR:
Commit:
Tests:
Artifacts:
Doc sync:
Residual risk:
Scope deviation:
```

## Commands

## Results

## Not covered

# Evidence EVIDENCE-001 — ATO-2026-016

## 交付

`21d9a37` → `main`，CI `47067314918` 15s success。

- `.gitignore` 去掉 `missions/`，新增 `.DS_Store`（014 提交时踩过一次 `git add -A`）
- `missions/` 164 文件入库（约 1.1MB，最大 57KB）
- `DELIVERY-PROFILE.md:16` 与 `missions/` 下 8 个文件的 14 处本机绝对路径全部脱敏
- `CHANGELOG.md` 的 `[Unreleased]` 增一条
- `DELIVERY-PROFILE.md` 新增事实 7（Mission 记录已入库）

## 验证

### 本地
`check_package.py` exit 0、104 单测 OK、16/16 `mission.json` PASS、`npm pack` 57 文件（`missions/` 0 个）。

### 干净 clone（CI 等价物）
```text
git ls-files missions          -> 164
missions/*/mission.json        -> 16
本机绝对路径 / 用户名           -> 0 命中
check_package.py               -> OK, exit 0（check_missions 真跑了 16 个）
unittest                       -> 104 OK
npm pack                       -> 57 文件，missions/ 0 个
```

## 过程中自己犯的两个错（已修）

1. `DECISION-001` 描述脱敏时，把 `本机路径字面串` 又写回了文档里 —— 等于脱敏后重新引入。`git add` 前用 grep 复查时发现，重写措辞后 amend。
2. `flow/DEDUP-CHECK-001.md` 里记录 grep 命令时同样带了字面路径。同一处理。

**教训**：脱敏后必须对**新增的说明文字**再 grep 一次，而不只是对旧内容 grep。

## 已知残留

- `DELIVERY-PROFILE.md:16` 的旧绝对路径仍在 `38482da`/`e76d5f5` 的历史里（工作树已修，未重写历史）。
- `.bench/harness.sh` 有硬编码本机路径，但 `.bench/` 未被跟踪（`git ls-files .bench` = 0），不会入库。
- `.DS_Store`、`docs/intro.html`、两张 JPG、`issue-draft-git-orchestration.md` 仍为未跟踪（`.DS_Store` 现已 ignore）。
