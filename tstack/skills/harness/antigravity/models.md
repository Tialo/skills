# Models in Antigravity

- Detect: the tiers are the `Model` values in the `invoke_subagent` schema (`inherit`, `flash_lite`, `flash`, `pro`). There is no separate reasoning effort parameter.
- Role value: a tier from `invoke_subagent`'s `Model` enum (`pro`, `flash`, `flash_lite`, or `inherit`), with no separate effort token.
- Default roles: on the tier ladder `pro` > `flash` > `flash_lite`, budget labels are `large — pro tier`, `medium — flash tier`, and `small — flash_lite tier`. `large` keeps each default tier, `medium` lowers each one step (`pro` to `flash`, `flash` to `flash_lite`), and `small` lowers each two steps with a floor at `flash_lite`. There is no `escalation` line on `large` because `pro` is the top subagent tier. Set `escalation: pro` when code roles run on `flash` or `flash_lite`.
- Harness options: none.
- Rule file: `.agents/rules/tstack.md` in the project, with YAML frontmatter `trigger: always_on` and `description: tstack configuration (roles, models, harness options)`. Antigravity loads it into each new session in this project.

Shape, with the default roles:

```
---
trigger: always_on
description: tstack configuration (roles, models, harness options)
---
# tstack configuration, written by setup-tstack. Rerun it to change. A role with no line runs on the parent model.
harness: antigravity
budget: large (pro)
feature, refactoring: pro
bug-fix: pro
perf-issue: pro
hillclimb: pro
judgment and prose: pro
arena runners: pro, pro, flash
arena cross-judge pool: pro, flash
swarm workers: flash
interrogate reviewers: pro, pro, flash
```
