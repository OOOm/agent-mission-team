# Skill evaluations

These fixtures test activation and behavior. They are not evidence that an evaluation ran: no model results are recorded in this repository yet.

- `evals.json` contains output-quality cases in the Agent Skills `evals/evals.json` shape.
- `eval_queries.json` contains trigger queries labelled with `should_trigger`.

Use the methods in the [Agent Skills evaluation guide](https://agentskills.io/skill-creation/evaluating-skills) and [description optimization guide](https://agentskills.io/skill-creation/optimizing-descriptions).

## Trigger evaluation

Run each query through a host where this Skill is installed, three times per query. Record whether the `agent-mission-team` Skill was loaded. A should-trigger query passes when its trigger rate is at least 0.5; a should-not-trigger query passes when its trigger rate is below 0.5.

## Output evaluation

Run each output case with the Skill and with a baseline (without the Skill or with the previous revision). Keep the produced artifacts, the commands run, and grading notes in a workspace outside this Skill directory. Add deterministic checks where the expected output can be verified by command or file inspection, and keep the human-readable expected output for the rest.

## When to rerun

Rerun both sets when `description`, trigger scope, workflow boundaries, or script behavior changes. `scripts/check_package.py` in the repository root validates fixture structure and requires at least eight queries in each direction (the current fixtures are 10/10); it does not call a model.
