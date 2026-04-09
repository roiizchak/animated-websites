#!/usr/bin/env python3
"""
Quick validation script for skills

Usage:
    quick_validate.py <skill_directory>            # Basic structural validation
    quick_validate.py <skill_directory> --audit     # Deep audit with quality checks
"""

import re
import sys
from pathlib import Path

import yaml

MAX_SKILL_NAME_LENGTH = 64
MAX_SKILL_LINES = 500
MAX_DESCRIPTION_LENGTH = 1024

KNOWN_TOOLS = {
    "Read", "Write", "Edit", "MultiEdit", "Bash", "Glob", "Grep",
    "WebSearch", "WebFetch", "Agent", "TodoWrite", "NotebookEdit",
    "NotebookRead", "AskUserQuestion",
}


def validate_skill(skill_path):
    """Basic validation of a skill. Returns (valid, message)."""
    skill_path = Path(skill_path)

    skill_md = skill_path / "SKILL.md"
    if not skill_md.exists():
        return False, "SKILL.md not found"

    content = skill_md.read_text(encoding="utf-8")
    if not content.startswith("---"):
        return False, "No YAML frontmatter found"

    match = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)
    if not match:
        return False, "Invalid frontmatter format"

    frontmatter_text = match.group(1)

    try:
        frontmatter = yaml.safe_load(frontmatter_text)
        if not isinstance(frontmatter, dict):
            return False, "Frontmatter must be a YAML dictionary"
    except yaml.YAMLError as e:
        return False, f"Invalid YAML in frontmatter: {e}"

    allowed_properties = {
        "name", "description", "license", "allowed-tools", "metadata",
        "argument-hint", "disable-model-invocation", "user-invocable",
        "context", "agent", "model", "hooks", "category", "compatibility",
    }

    unexpected_keys = set(frontmatter.keys()) - allowed_properties
    if unexpected_keys:
        allowed = ", ".join(sorted(allowed_properties))
        unexpected = ", ".join(sorted(unexpected_keys))
        return (
            False,
            f"Unexpected key(s) in SKILL.md frontmatter: {unexpected}. Allowed properties are: {allowed}",
        )

    if "name" not in frontmatter:
        return False, "Missing 'name' in frontmatter"
    if "description" not in frontmatter:
        return False, "Missing 'description' in frontmatter"

    name = frontmatter.get("name", "")
    if not isinstance(name, str):
        return False, f"Name must be a string, got {type(name).__name__}"
    name = name.strip()
    if name:
        if not re.match(r"^[a-z0-9-]+$", name):
            return (
                False,
                f"Name '{name}' should be hyphen-case (lowercase letters, digits, and hyphens only)",
            )
        if name.startswith("-") or name.endswith("-") or "--" in name:
            return (
                False,
                f"Name '{name}' cannot start/end with hyphen or contain consecutive hyphens",
            )
        if len(name) > MAX_SKILL_NAME_LENGTH:
            return (
                False,
                f"Name is too long ({len(name)} characters). "
                f"Maximum is {MAX_SKILL_NAME_LENGTH} characters.",
            )
        if "claude" in name or "anthropic" in name:
            return (
                False,
                f"Name '{name}' contains a reserved prefix ('claude' or 'anthropic'). Choose a different name.",
            )

    description = frontmatter.get("description", "")
    if not isinstance(description, str):
        return False, f"Description must be a string, got {type(description).__name__}"
    description = description.strip()
    if description:
        if "<" in description or ">" in description:
            return False, "Description cannot contain angle brackets (< or >)"
        if len(description) > MAX_DESCRIPTION_LENGTH:
            return (
                False,
                f"Description is too long ({len(description)} characters). Maximum is {MAX_DESCRIPTION_LENGTH} characters.",
            )

    return True, "Skill is valid!"


def audit_skill(skill_path):
    """
    Deep audit of a skill. Runs basic validation first, then additional
    quality checks. Returns (results, summary) where results is a list
    of (level, check_name, message) tuples.

    Levels: PASS, WARN, FAIL
    """
    skill_path = Path(skill_path)
    results = []

    # Run basic validation first
    valid, message = validate_skill(skill_path)
    if not valid:
        results.append(("FAIL", "Basic Validation", message))
        return results, {"pass": 0, "warn": 0, "fail": 1}

    results.append(("PASS", "Basic Validation", "Structure and frontmatter valid"))

    # Parse content for audit checks
    skill_md = skill_path / "SKILL.md"
    content = skill_md.read_text(encoding="utf-8")
    lines = content.splitlines()
    line_count = len(lines)

    match = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)
    frontmatter = yaml.safe_load(match.group(1))
    body = content[match.end():]
    name = frontmatter.get("name", "")

    # --- Check 1: SKILL.md line count ---
    if line_count <= MAX_SKILL_LINES:
        results.append(("PASS", "Line Count", f"{line_count} lines (limit: {MAX_SKILL_LINES})"))
    else:
        results.append(("WARN", "Line Count", f"{line_count} lines exceeds {MAX_SKILL_LINES}-line guideline. Consider splitting content into reference files."))

    # --- Check 2: Name matches directory ---
    dir_name = skill_path.resolve().name
    if name == dir_name:
        results.append(("PASS", "Name-Directory Match", f"'{name}' matches directory '{dir_name}'"))
    else:
        results.append(("WARN", "Name-Directory Match", f"Name '{name}' does not match directory '{dir_name}'"))

    # --- Check 3: Description includes trigger language ---
    description = frontmatter.get("description", "").lower()
    trigger_phrases = ["use when", "when", "use for", "use this", "triggered by", "invoke when"]
    has_trigger = any(phrase in description for phrase in trigger_phrases)
    if has_trigger:
        results.append(("PASS", "Description Triggers", "Description includes 'when to use' language"))
    else:
        results.append(("WARN", "Description Triggers", "Description may be missing 'when to use' context. Consider adding 'Use when...' to help Claude know when to trigger this skill."))

    # --- Check 4: Referenced files exist ---
    # Strip code blocks and inline code before scanning for references —
    # paths inside fenced code blocks (```...```) and inline backticks
    # (`path`) are illustrative examples, not real file references.
    body_no_code = re.sub(r'```.*?```', '', body, flags=re.DOTALL)
    body_no_code = re.sub(r'`[^`]+`', '', body_no_code)

    link_pattern = re.compile(r'\[([^\]]*)\]\(([^)]+)\)')
    ref_pattern = re.compile(r'(?:references|scripts|assets)/[\w./-]+(?<!\.)(?<!,)(?<!;)')

    referenced_paths = set()
    for m in link_pattern.finditer(body_no_code):
        path = m.group(2)
        if not path.startswith(('http://', 'https://', '#', 'mailto:')):
            referenced_paths.add(path)
    for m in ref_pattern.finditer(body_no_code):
        referenced_paths.add(m.group(0))

    broken_refs = []
    for ref in referenced_paths:
        ref_path = skill_path / ref
        if not ref_path.exists():
            broken_refs.append(ref)

    if not referenced_paths:
        results.append(("PASS", "File References", "No internal file references found"))
    elif broken_refs:
        results.append(("FAIL", "File References", f"Broken references: {', '.join(sorted(broken_refs))}"))
    else:
        results.append(("PASS", "File References", f"All {len(referenced_paths)} referenced files exist"))

    # --- Check 5: No orphaned files ---
    # Check against full content (including code blocks) since mentioning
    # a file anywhere indicates awareness of it
    resource_dirs = ["scripts", "references", "assets"]
    orphaned = []
    for rdir in resource_dirs:
        rpath = skill_path.resolve() / rdir
        if not rpath.is_dir():
            continue
        for f in rpath.rglob("*"):
            if f.is_file():
                rel = str(f.relative_to(skill_path.resolve())).replace("\\", "/")
                fname = f.name
                # Check if the file or its relative path is mentioned in SKILL.md
                if rel not in content and fname not in content:
                    orphaned.append(rel)

    if orphaned:
        results.append(("WARN", "Orphaned Files", f"Files not referenced in SKILL.md: {', '.join(sorted(orphaned))}"))
    else:
        results.append(("PASS", "Orphaned Files", "All resource files are referenced"))

    # --- Check 6: argument-hint consistency ---
    uses_args = bool(re.search(r'\$(?:ARGUMENTS|[0-9])', body))
    has_hint = "argument-hint" in frontmatter

    if uses_args and not has_hint:
        results.append(("WARN", "Argument Hint", "Body uses $ARGUMENTS/$N but frontmatter has no argument-hint field"))
    elif has_hint and not uses_args:
        results.append(("WARN", "Argument Hint", "Frontmatter has argument-hint but body doesn't use $ARGUMENTS/$N"))
    else:
        results.append(("PASS", "Argument Hint", "Argument usage is consistent"))

    # --- Check 7: allowed-tools syntax ---
    allowed_tools = frontmatter.get("allowed-tools", "")
    if allowed_tools:
        tools_str = str(allowed_tools)
        # Parse tool names — handle Bash(pattern) syntax
        tool_entries = re.split(r',\s*', tools_str)
        invalid_tools = []
        for entry in tool_entries:
            entry = entry.strip()
            if not entry:
                continue
            # Extract base tool name (before parenthesis if present)
            base = re.match(r'^(\w+)', entry)
            if not base:
                invalid_tools.append(entry)
            elif base.group(1) not in KNOWN_TOOLS:
                invalid_tools.append(base.group(1))

        if invalid_tools:
            results.append(("WARN", "Allowed Tools", f"Unrecognized tool name(s): {', '.join(invalid_tools)}. Known tools: {', '.join(sorted(KNOWN_TOOLS))}"))
        else:
            results.append(("PASS", "Allowed Tools", "All tool names are valid"))
    else:
        results.append(("PASS", "Allowed Tools", "No tool restrictions (default: all tools)"))

    # --- Check 8: hooks structure ---
    hooks = frontmatter.get("hooks")
    if hooks:
        valid_events = {"PreToolUse", "PostToolUse", "Stop"}
        hook_issues = []

        if not isinstance(hooks, dict):
            hook_issues.append("hooks must be a mapping of event names")
        else:
            unknown_events = set(hooks.keys()) - valid_events
            if unknown_events:
                hook_issues.append(f"Unknown hook event(s): {', '.join(sorted(unknown_events))}. Valid: {', '.join(sorted(valid_events))}")

            for event, entries in hooks.items():
                if event not in valid_events:
                    continue
                if not isinstance(entries, list):
                    hook_issues.append(f"{event} must be a list of hook entries")
                    continue
                for i, entry in enumerate(entries):
                    if not isinstance(entry, dict):
                        hook_issues.append(f"{event}[{i}] must be a mapping")
                        continue
                    if event != "Stop" and "matcher" not in entry:
                        hook_issues.append(f"{event}[{i}] missing 'matcher' field")
                    if "hooks" not in entry:
                        hook_issues.append(f"{event}[{i}] missing 'hooks' field")

        if hook_issues:
            results.append(("WARN", "Hooks Structure", "; ".join(hook_issues)))
        else:
            results.append(("PASS", "Hooks Structure", "Hook configuration is valid"))
    else:
        results.append(("PASS", "Hooks Structure", "No hooks defined"))

    # Build summary
    counts = {"pass": 0, "warn": 0, "fail": 0}
    for level, _, _ in results:
        counts[level.lower()] += 1

    return results, counts


def print_audit_report(results, counts):
    """Print a formatted audit report."""
    print("=" * 60)
    print("  SKILL AUDIT REPORT")
    print("=" * 60)
    print()

    for level, check, message in results:
        if level == "PASS":
            icon = "[PASS]"
        elif level == "WARN":
            icon = "[WARN]"
        else:
            icon = "[FAIL]"
        print(f"  {icon} {check}")
        print(f"         {message}")
        print()

    print("-" * 60)
    total = counts["pass"] + counts["warn"] + counts["fail"]
    print(f"  Summary: {counts['pass']}/{total} passed, {counts['warn']} warnings, {counts['fail']} failures")

    if counts["fail"] > 0:
        print("  Status: FAILED — fix failures before packaging")
    elif counts["warn"] > 0:
        print("  Status: PASSED with warnings — review recommended")
    else:
        print("  Status: PASSED — all checks clean")
    print("=" * 60)


if __name__ == "__main__":
    if len(sys.argv) < 2 or len(sys.argv) > 3:
        print("Usage: python3 quick_validate.py <skill_directory> [--audit]")
        sys.exit(1)

    skill_dir = sys.argv[1]
    audit_mode = len(sys.argv) == 3 and sys.argv[2] == "--audit"

    if audit_mode:
        results, counts = audit_skill(skill_dir)
        print_audit_report(results, counts)
        sys.exit(1 if counts["fail"] > 0 else 0)
    else:
        valid, message = validate_skill(skill_dir)
        print(message)
        sys.exit(0 if valid else 1)
