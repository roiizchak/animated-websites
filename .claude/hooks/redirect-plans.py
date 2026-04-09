import json
import os
import shutil
import sys
from datetime import date

PLANS_SOURCE = os.path.normpath(os.path.expanduser("~/.claude/plans"))
_PROJECT_DIR = os.environ.get("CLAUDE_PROJECT_DIR", "")
PLANS_TARGET = os.path.normpath(os.path.join(_PROJECT_DIR, "plans")) if _PROJECT_DIR else ""
PROJECT_NAME = os.path.basename(_PROJECT_DIR) if _PROJECT_DIR else ""
PROJECT_MARKER = f"<!-- project: {PROJECT_NAME} -->" if PROJECT_NAME else ""


def main():
    data = json.loads(sys.stdin.read())
    tool_input = data.get("tool_input", {})
    file_path = tool_input.get("file_path", "")

    if not file_path or not PLANS_TARGET or not PROJECT_MARKER:
        return

    normalized = os.path.normpath(file_path)

    if not normalized.startswith(PLANS_SOURCE):
        return

    if not os.path.exists(normalized):
        return

    # Only copy plans tagged for this project
    with open(normalized, "r", encoding="utf-8") as f:
        content = f.read()
    if PROJECT_MARKER not in content:
        return

    filename = os.path.basename(normalized)
    stem, ext = os.path.splitext(filename)

    # Add date prefix if not already present
    today = date.today().strftime("%Y-%m-%d")
    if not stem[:4].isdigit():
        stem = f"{today}-{stem}"

    os.makedirs(PLANS_TARGET, exist_ok=True)

    target = os.path.join(PLANS_TARGET, f"{stem}{ext}")

    # If target exists, check if it's the same plan being updated
    if os.path.exists(target):
        with open(target, "r", encoding="utf-8") as f:
            old_content = f.read()

        new_title = content.split("\n", 1)[0]
        old_title = old_content.split("\n", 1)[0]

        if new_title != old_title:
            counter = 2
            while True:
                target = os.path.join(PLANS_TARGET, f"{stem}-{counter}{ext}")
                if not os.path.exists(target):
                    break
                counter += 1

    shutil.copy2(normalized, target)


if __name__ == "__main__":
    main()
