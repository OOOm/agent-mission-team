# Specialist Hire UI-SPEC-01

```text
[HIRE=UI-SPEC-01][ROLE=ui][REPORT=owner-agent][TYPE=HIRE]
Mission: ATO-2026-006
Hire ID: UI-SPEC-01
Role: ui
Owner request (why a specialist instead of an existing lane): 用一次玩具设置页验证 hiring_policy/hires 的 UI 岗位闭环
Assignment (task id or none): none
Brief version and date: v1 / 2026-12-02
Read paths: .bench/dryrun/**
Write paths (declaration only; never authorization): .bench/dryrun/index.html, .bench/dryrun/styles.css
Forbidden actions: 改 check.py/README；运行 git；push/merge；访问仓库其他路径
Deliverables: 卡片式设置页、grid 布局、check.py 通过、diff 摘要
Acceptance command: python3 check.py
Timebox and timezone: 1h / Asia/Shanghai
Evidence to return: check.py 输出 + 改动文件 + diff 摘要
Stop conditions: 需要改 check.py 或越出允许路径；需求歧义
Dismissal and handover: 交付后由 Owner-Agent 记录证据并标记 delivered
```

## Permission note

`write` 只是声明，不是授权。专家不 push、不 merge、不持有生产凭据。

## Reporting

只向 Owner-Agent 汇报；不向 Parent Developer、Review 或其他专家汇报。
