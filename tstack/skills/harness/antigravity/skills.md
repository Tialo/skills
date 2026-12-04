# Skills in Antigravity

| Term | Antigravity |
|---|---|
| explicit-only invocation | Set `disable-model-invocation: true` in the skill frontmatter. |
| project skills folder | `.agents/skills/<name>/SKILL.md` |
| shared project skills folder | `.agents/skills/<name>/SKILL.md` |
| personal skills folder | `~/.gemini/config/skills/<name>/SKILL.md` or `~/.agents/skills/<name>/SKILL.md`. On name collisions, `~/.gemini/config/skills/` takes precedence. |
| installed plugin copy | `~/.gemini/config/plugins/<dir>/` or workspace `.agents/plugins/<dir>/`. Never edit it. |
| external skill (`deslop`, `control-cli`, `control-ui`) | The skill of that name from the `cursor-vendored` plugin, which `setup-tstack` installs. |
| install external skills | If `agy plugin list` does not show `cursor-vendored` as installed, run `agy plugin install https://github.com/Tialo/skills/tree/main/cursor-vendored`. If `agy` is unavailable or the sandbox blocks it, give the user that command. |
| skill-authoring tool | Antigravity has no built-in skill creator. Follow the built-in `/agy-customizations` skill and its `docs/skills.md` reference for frontmatter and layout. Keep each `SKILL.md` at or under 24,000 bytes. Validate plugins with `agy plugin validate --strict <plugin folder>` or a GitHub subpath URL of the form `https://github.com/<owner>/<repo>/tree/<branch>/<path>`. Add `--json` to filter multi-tool warnings. |
