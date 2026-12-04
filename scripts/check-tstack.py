#!/usr/bin/env python3
"""Checks tstack skills, links, and Antigravity plugin manifests."""

import json
import os
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TSTACK = REPO / "tstack"
SKILLS = TSTACK / "skills"
HARNESS = SKILLS / "harness"
HARNESSES = ["antigravity", "claude-code", "codex", "cursor"]
MARKER = re.compile(r"\(harness: ([a-z-]+)")
LINK = re.compile(r"\]\(([^)\s]+)\)")
BARE_SKILL = re.compile(r"(?<!\[)\*\*([a-z0-9-]+)\*\*(?!\]\()")
SKILL_NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
MAX_SKILL_BYTES = 24_000
PLUGIN_NAME = re.compile(r"^[a-zA-Z0-9_-]+\Z")
AGY_PLUGIN_KEYS = {
    "$schema",
    "name",
    "displayName",
    "description",
    "version",
    "disabled",
    "logo",
    "suggestedPrompts",
    "skills",
    "author",
    "homepage",
    "repository",
    "license",
    "keywords",
    "extensions",
}
AGY_STRING_FIELDS = ("repository", "homepage", "license", "version", "description")
# Harness-specific names that belong in skills/harness/<harness>/, not in shared skills.
DENY = re.compile(
    r"AskQuestion|AskUserQuestion|ask_question|update_steps|generalPurpose|run_in_background|"
    r"readonly: |environment: \"|isolation: |cloud_base_branch|inherit-parent|agent-transcripts|"
    r"\.cursor/|\.claude/|\.codex/|\.gemini/|\.agents/skills/|\bspawn_agent\b|\binvoke_subagent\b|"
    r"\.mdc\b|\bclaude-[a-z]+-\d|\bgemini-|\bgpt-\d|\bgrok-\d|-fast\b|\bflash_lite\b|"
    r"\b(Opus|Sonnet|Fable|Haiku)\b|\bAntigravity\b|\bCodex\b|\bCursor\b|Claude Code"
)


def markdown(directory):
    for root, dirs, files in os.walk(directory):
        dirs[:] = [d for d in dirs if d not in ("node_modules", "scripts")]
        for name in files:
            if name.endswith(".md"):
                yield Path(root) / name


def check_antigravity_manifest(plugin_dir, required=False):
    manifest = plugin_dir / ".antigravity-plugin" / "plugin.json"
    rel = manifest.relative_to(REPO).as_posix()
    if not manifest.exists():
        return [f"{rel} is missing"] if required else []
    try:
        data = json.loads(manifest.read_text())
    except (OSError, json.JSONDecodeError) as exc:
        return [f"{rel} is not valid JSON: {exc}"]
    if not isinstance(data, dict):
        return [f"{rel} must be a JSON object"]
    errs = []
    name = data.get("name")
    if not isinstance(name, str) or not PLUGIN_NAME.match(name):
        errs.append(f"{rel}: name {name!r} must match ^[a-zA-Z0-9_-]+$")
    unknown = sorted(set(data) - AGY_PLUGIN_KEYS)
    if unknown:
        errs.append(f"{rel}: unknown or deprecated keys {', '.join(unknown)}")
    for field in AGY_STRING_FIELDS:
        if field in data and not isinstance(data[field], str):
            errs.append(f"{rel}: {field} must be a string")
    if "logo" in data:
        logo = data["logo"]
        if not isinstance(logo, str) or not logo or Path(logo).is_absolute() or not (plugin_dir / logo).is_file():
            errs.append(f"{rel}: logo {logo!r} must be an existing relative file")
    if "suggestedPrompts" in data:
        prompts = data["suggestedPrompts"]
        if (
            not isinstance(prompts, list)
            or len(prompts) > 3
            or any(not isinstance(p, str) or not p.strip() for p in prompts)
        ):
            errs.append(f"{rel}: suggestedPrompts must be at most 3 non-empty strings")
    return errs


skills = {p.name for p in SKILLS.iterdir() if (p / "SKILL.md").exists()}
problems = []

for skill in sorted(skills):
    skill_md = SKILLS / skill / "SKILL.md"
    size = skill_md.stat().st_size
    if size > MAX_SKILL_BYTES:
        problems.append(f"skills/{skill}/SKILL.md is {size} bytes, exceeding {MAX_SKILL_BYTES}-byte limit")
    text = skill_md.read_text()
    frontmatter = text.split("\n---", 1)[0]
    match = re.search(r"^name:\s*(.*)$", frontmatter, re.M)
    name = match.group(1).strip().strip("\"'") if match else ""
    if name != skill:
        problems.append(f"skills/{skill}/SKILL.md has name {name!r}, not its folder name")
    if not SKILL_NAME.match(skill) or len(skill) > 64:
        problems.append(f"skills/{skill} is not lowercase words joined by hyphens, at most 64 characters")
    explicit_only = "disable-model-invocation: true" in frontmatter.splitlines()
    metadata = SKILLS / skill / "agents/openai.yaml"
    codex_policy = metadata.read_text() if metadata.exists() else ""
    codex_explicit_only = "policy:\n  allow_implicit_invocation: false\n" in codex_policy
    if explicit_only != codex_explicit_only:
        problems.append(f"skills/{skill}: Codex invocation policy differs from the skill frontmatter")

for path in markdown(TSTACK):
    rel = path.relative_to(TSTACK).as_posix()
    text = path.read_text()
    shared = (rel.startswith("skills/") or rel.startswith("agents/")) and not rel.startswith("skills/harness/")
    for n, line in enumerate(text.split("\n"), 1):
        for topic in MARKER.findall(line):
            for harness in HARNESSES:
                if not (HARNESS / harness / f"{topic}.md").exists():
                    problems.append(f"{rel}:{n} marks topic {topic!r}, missing for {harness}")
        if shared:
            for m in DENY.finditer(line):
                problems.append(f"{rel}:{n} names {m.group(0)!r}, which belongs in a harness topic")
            for m in BARE_SKILL.finditer(line):
                if m.group(1) in skills or f"principle-{m.group(1)}" in skills:
                    problems.append(f"{rel}:{n} names skill {m.group(1)!r} without a link to its SKILL.md")
    for href in LINK.findall(text):
        if re.match(r"[a-z][a-z0-9+.-]*:", href) or href.startswith("#"):
            continue
        target = (path.parent / re.sub(r"[#?].*", "", href)).resolve()
        if not target.exists():
            problems.append(f"{rel} links to {href}, which does not exist")

problems.extend(check_antigravity_manifest(TSTACK, required=True))
problems.extend(check_antigravity_manifest(REPO / "cursor-vendored", required=False))

for problem in problems:
    print(f"FAIL {problem}")
if problems:
    sys.exit(1)
print(f"{len(skills)} skills, no problems")
