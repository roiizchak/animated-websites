import json
import sys
import re

def main():
    data = json.loads(sys.stdin.read())
    tool_name = data.get("tool_name", "")
    tool_input = data.get("tool_input", {})

    blocked = False

    if tool_name in ("Read", "Grep"):
        file_path = tool_input.get("file_path", "") or tool_input.get("path", "")
        # Normalize path separators
        normalized = file_path.replace("\\", "/")
        # Block if path ends with .env or .env.* (e.g. .env.local, .env.production)
        if re.search(r"\.env(\..*)?$", normalized.split("/")[-1] if "/" in normalized else normalized):
            blocked = True

    elif tool_name == "Bash":
        command = tool_input.get("command", "")
        # Block commands that read .env files
        if re.search(r"\b(cat|type|head|tail|less|more|bat)\b.*\.env\b", command):
            blocked = True

    if blocked:
        result = {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny",
                "permissionDecisionReason": "Reading .env files is blocked. These contain secrets and API keys."
            }
        }
        print(json.dumps(result))

if __name__ == "__main__":
    main()
