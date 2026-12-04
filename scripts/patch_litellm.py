#!/usr/bin/env python3
"""Backport LiteLLM PR #54093 to the pinned 1.110.4 image."""

from __future__ import annotations

import argparse
from pathlib import Path


PATCHES = (
    (
        Path("litellm_core_utils/get_litellm_params.py"),
        '            "github_copilot_auth_type",\n            "github_copilot_host",\n',
        '            "github_copilot_auth_type",\n'
        '            "litellm_credential_name",\n'
        '            "github_copilot_host",\n',
    ),
    (
        Path("main.py"),
        '                    "github_copilot_auth_type",\n                    "github_copilot_host",\n',
        '                    "github_copilot_auth_type",\n'
        '                    "litellm_credential_name",\n'
        '                    "github_copilot_host",\n',
    ),
)


def patched_content(path: Path, source: str, original: str, replacement: str) -> str:
    replacement_count = source.count(replacement)
    if replacement_count == 1:
        return source
    if replacement_count > 1:
        raise ValueError(f"{path}: patched block appears {replacement_count} times")

    original_count = source.count(original)
    if original_count != 1:
        raise ValueError(f"{path}: expected one upstream block, found {original_count}")
    return source.replace(original, replacement, 1)


def patch_tree(root: Path) -> tuple[Path, ...]:
    updates: list[tuple[Path, str]] = []
    changed: list[Path] = []

    for relative_path, original, replacement in PATCHES:
        path = root / relative_path
        source = path.read_text(encoding="utf-8")
        updated = patched_content(path, source, original, replacement)
        updates.append((path, updated))
        if updated != source:
            changed.append(path)

    # Validate both upstream files before writing either one.
    for path, updated in updates:
        path.write_text(updated, encoding="utf-8")
    return tuple(changed)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True, help="LiteLLM package root")
    args = parser.parse_args()

    changed = patch_tree(args.root)
    for path in changed:
        print(f"patched {path.relative_to(args.root)}")
    if not changed:
        print("LiteLLM Responses bridge patch already present")


if __name__ == "__main__":
    main()
