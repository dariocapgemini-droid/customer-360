#!/usr/bin/env python3
"""PostToolUse hook for Edit/Write: auto-format edited Python files with ruff.

Never blocks (always exit 0): it is a helper, not a guardrail.
"""

import json
import shutil
import subprocess
import sys

payload = json.load(sys.stdin)
path = payload.get("tool_input", {}).get("file_path", "")
if path.endswith(".py") and shutil.which("ruff"):
    subprocess.run(["ruff", "format", "--quiet", path], check=False)
    subprocess.run(["ruff", "check", "--fix", "--quiet", path], check=False)
