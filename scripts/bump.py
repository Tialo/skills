#!/usr/bin/env python3
"""Bump the version field across all plugin manifests in the repository."""

import argparse
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SEMVER = re.compile(r"^(\d+)\.(\d+)\.(\d+)(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?\Z")
VERSION_FIELD = re.compile(r'^([ \t]*"version"\s*:\s*)"([^"]*)"', re.M)


def find_manifests():
    return sorted(REPO.glob("*/.*-plugin/plugin.json"))


def read_version(path):
    rel = path.relative_to(REPO).as_posix()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"{rel} is not valid JSON: {exc}") from exc

    if not isinstance(data, dict) or not isinstance(data.get("version"), str):
        raise ValueError(f"{rel} has no top-level string 'version' field")
    return data["version"]


def bump_minor(version):
    match = SEMVER.match(version)
    if not match:
        raise ValueError(f"cannot bump non-semver version {version!r}")
    major, minor, _ = (int(part) for part in match.groups())
    return f"{major}.{minor + 1}.0"


def bump_manifest(path, new_version, dry_run=False):
    text = path.read_text(encoding="utf-8")
    rel = path.relative_to(REPO).as_posix()
    old_version = read_version(path)

    matches = list(VERSION_FIELD.finditer(text))
    if len(matches) != 1:
        raise ValueError(f"{rel}: expected 1 'version' field, found {len(matches)}")

    updated = VERSION_FIELD.sub(rf'\g<1>"{new_version}"', text, count=1)
    if json.loads(updated).get("version") != new_version:
        raise ValueError(f"{rel}: version verification failed after replacement")

    if old_version == new_version:
        return old_version, False

    if not dry_run:
        path.write_text(updated, encoding="utf-8")
    return old_version, True


def verify_uniform_version(manifests, expected_version):
    versions = {path.relative_to(REPO).as_posix(): read_version(path) for path in manifests}
    unique = set(versions.values())
    if unique != {expected_version}:
        details = ", ".join(f"{rel}={ver}" for rel, ver in versions.items())
        raise ValueError(
            f"version mismatch after update (expected all {expected_version}): {details}"
        )


def main():
    parser = argparse.ArgumentParser(
        description="Update the version in all plugin manifests (*/.*-plugin/plugin.json)."
    )
    parser.add_argument(
        "version",
        nargs="?",
        help="New semver version (e.g. 0.5.0). Omit to bump the minor version.",
    )
    parser.add_argument(
        "-n", "--dry-run", action="store_true", help="Show planned changes without writing files"
    )
    args = parser.parse_args()

    manifests = find_manifests()
    if not manifests:
        print("No plugin manifests found.", file=sys.stderr)
        sys.exit(1)

    if args.version is not None:
        if not SEMVER.match(args.version):
            parser.error(f"invalid version {args.version!r}; expected semver like 0.5.0")
        target_version = args.version
    else:
        try:
            current = {path.relative_to(REPO).as_posix(): read_version(path) for path in manifests}
            unique = set(current.values())
            if len(unique) != 1:
                details = ", ".join(f"{rel}={ver}" for rel, ver in current.items())
                raise ValueError(
                    f"manifests have different versions ({details}); pass an explicit version"
                )
            target_version = bump_minor(next(iter(unique)))
        except ValueError as exc:
            print(f"ERROR {exc}", file=sys.stderr)
            sys.exit(1)

    changed = 0
    for path in manifests:
        rel = path.relative_to(REPO).as_posix()
        try:
            old_version, did_change = bump_manifest(path, target_version, dry_run=args.dry_run)
        except ValueError as exc:
            print(f"ERROR {exc}", file=sys.stderr)
            sys.exit(1)

        if did_change:
            changed += 1
            prefix = "[dry-run] " if args.dry_run else ""
            print(f"{prefix}{rel}: {old_version} -> {target_version}")
        else:
            print(f"{rel}: unchanged ({old_version})")

    if not args.dry_run:
        try:
            verify_uniform_version(manifests, target_version)
        except ValueError as exc:
            print(f"ERROR {exc}", file=sys.stderr)
            sys.exit(1)

    verb = "would update" if args.dry_run else "updated"
    print(f"{verb} {changed}/{len(manifests)} manifest(s) to {target_version}")


if __name__ == "__main__":
    main()
