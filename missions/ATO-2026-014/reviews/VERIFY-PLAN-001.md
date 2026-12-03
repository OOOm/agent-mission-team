# Verify Plan

```text
[ROLE=REVIEWER][AGENT=REV-01][TYPE=VERIFY-PLAN]
Mission: ATO-2026-014
Issue: OOOm/agent-mission-team#2（P0 部分）
Decision reviewed: ATO-2026-014-DECISION-001
Result: APPROVE
Accepted: P0-1..6（check_enum / mission_id 正则 / 闸门+verdict / update --force / 安装器预检与原子写 / schema 全关键字与 fail-closed）、P1-7（CI 跑单测）、P1-8（packed ⊆ tracked）
Required changes: 见「必须避免的误伤」
Acceptance tests: 见「验收命令」
DOC-SYNC required: yes —— mission-reference.md:129/:273 与 CHANGELOG Known 会失真，但两文件都在 scope 外
Doc impact matrix (recorded at merge): 待 DOC-SYNC 阶段填写
May implementation start: yes
```

## 分档结论

- **P0-3 = 档位 B**（存在性 + 非 draft 必须有已填 verdict）。档位 A 不解决「init 开局即满足」；档位 C/D（解析 YAML / 结构化字段）会动协议或升 `schema_version`，超出 bugfix。
- **P0-6 = 档位 A**（stdlib 全关键字 + 未实现关键字硬失败）。不引 `jsonschema`，保住零依赖与离线 `npm test`。

## 必须避免的 8 个误伤（Delivery 逐条对照）

| 朴素做法 | 会失败 | 原因 |
|---|---|---|
| 对所有 status 都要求 verdict | ATO-2026-014（1） | draft 仍是空模板，必须允许 |
| 任何非 draft 都强制 `flow` 存在（不看 steward） | 001–009（9） | legacy manifest 没有 steward，必须继续豁免 |
| 校验 `flow.work_index` 文件存在 | 010–014（5，干净 clone 下） | init 不创建它 |
| `hires[].write` 与 `scope.allowed_paths` 求交 | ATO-2026-006（1） | `.bench/dryrun/` 前缀与 `/**` 语义不一致（D9 已决定不做） |
| 把 `validate()` 的 `root` 参数改成必填 | 55 个既有单测 + example fixture | 必须以 `root=None` 保留纯结构校验语义 |
| 用 manifest 所在目录作 root | example + init 冒烟 | 闸门路径是仓库相对，不是 manifest 相对 |
| 给 `package.json` 升版本 | `check_package.py` | `check_version_docs()` 要求 README 含新 tarball 名，README 在 scope 外 |
| 用 `.npmignore` 排除 docs | P1-8 依旧红 | 已实测：`files` 命中项不受 `.npmignore` 影响 |

## 验收命令（必须在仓库根目录实跑并留输出）

```bash
# 1) 单测：55 → 期望 ≥71，全绿
python3 -m unittest discover -s skills/agent-mission-team/scripts -p 'test_*.py'

# 2) 包检查：schema / init / missions / packed 全绿
python3 scripts/check_package.py

# 3) 既有 14 个 Mission 全部仍通过（回归底线）
for f in missions/*/mission.json; do python3 skills/agent-mission-team/scripts/validate_mission.py "$f" || echo "FAIL $f"; done

# 4) P0-1：坏输入给错误清单而不是 traceback
python3 - <<'PY'
import json, sys
sys.path.insert(0, 'skills/agent-mission-team/scripts')
import validate_mission as v
m = json.load(open('skills/agent-mission-team/assets/examples/minimal-mission.json'))
m['status'] = ['draft']
errs = v.validate(m)
assert errs, "类型错误必须变成错误条目"
print("PASS:", errs[0])
PY

# 5) P0-2：穿越的 mission_id 被拒且 init 不落盘
python3 - <<'PY'
import json, sys
sys.path.insert(0, 'skills/agent-mission-team/scripts')
import validate_mission as v
m = json.load(open('skills/agent-mission-team/assets/examples/minimal-mission.json'))
m['mission_id'] = '../../tmp/pwn'
for k in ('flow', 'hiring_policy', 'hires', 'assignments'):
    m.pop(k, None)
assert v.validate(m), "legacy 形状也必须拒绝穿越的 mission_id"
print("PASS:", v.validate(m)[0])
PY

# 6) P0-3：删掉 flow/ 后必须 exit 1
tmp=$(mktemp -d); mkdir -p "$tmp/missions"
python3 skills/agent-mission-team/scripts/init_mission.py --out "$tmp/missions/GATE-TEST-001" \
  --mission-id GATE-TEST-001 --title T --objective O --repository a/b \
  --platform github --mission-type feature --allowed-path src --acceptance ok \
  --user-locale zh-CN --timezone Asia/Shanghai >/dev/null
rm -rf "$tmp/missions/GATE-TEST-001/flow"
python3 skills/agent-mission-team/scripts/validate_mission.py "$tmp/missions/GATE-TEST-001/mission.json"; echo "exit=$?"

# 7) P0-5：安装器拒绝 --target . 且源码完好
tmp=$(mktemp -d); git archive HEAD | tar -x -C "$tmp"
(cd "$tmp" && python3 scripts/install_codebuddy.py --target . --force); echo "exit=$?"
test -d "$tmp/skills/agent-mission-team" && echo "PASS: 源目录完好" || echo "FAIL: 源目录被删"

# 8) P1-8：packed 必须是 tracked 的子集
npm pack --dry-run --json > /tmp/packed.json
python3 - <<'PY'
import json, subprocess
packed = {f['path'] for f in json.load(open('/tmp/packed.json'))[0]['files']}
tracked = set(subprocess.run(['git','ls-files'], capture_output=True, text=True).stdout.split())
extra = sorted(packed - tracked)
assert not extra, f"packed 夹带未跟踪文件: {extra}"
print(f"PASS: {len(packed)} files, packed ⊆ tracked")
PY
```

## 三条不可妥协的交付底线

1. 14/14 既有 Mission 仍通过——收紧型改动不得误伤历史。
2. `validate(mission)` 的无 root 调用语义不变——55 个既有单测必须原样通过。
3. `packed ⊆ tracked` 且必需文件齐全——不接受「相等」这种不可能满足的度量。

```text
Recorded (REVIEWER): REV-01 — 2026-12-03T14:53+08:00
Owner-Agent: accepted — 见 decisions/DECISION-001.md
```
