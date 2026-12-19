"""Tests for the Claude Code guard hook (.claude/hooks/guard_bash.py)."""

import importlib.util
from pathlib import Path

import pytest

HOOK = Path(__file__).resolve().parents[1] / ".claude" / "hooks" / "guard_bash.py"
spec = importlib.util.spec_from_file_location("guard_bash", HOOK)
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)

DBX = "databricks"  # keeps this file's text from looking like a real CLI call


@pytest.mark.parametrize(
    "command",
    [
        f"{DBX} bundle deploy -t dev",
        f"cd bundle && {DBX} bundle run simulation_job",
        f"{DBX} bundle destroy",
        f"{DBX} -p trattoria-dev jobs run-now 123",
        f"DATABRICKS_CONFIG_PROFILE=x {DBX} bundle deploy",
        f"echo hi\n{DBX} bundle deploy",
        f"echo 'a;b' && {DBX} bundle run job",
        "git push origin main",
        "git push -u origin HEAD:main",
        "git push origin +feature:refs/heads/master",
        "git push --force origin claude/x",
        "git push -f",
    ],
)
def test_blocked_on_feature_branch(command: str) -> None:
    assert guard.check(command, branch="claude/x") is not None


@pytest.mark.parametrize("command", ["git push", "git push origin HEAD", "git commit -m x"])
def test_blocked_on_main(command: str) -> None:
    assert guard.check(command, branch="main") is not None


@pytest.mark.parametrize(
    "command",
    [
        f"{DBX} bundle validate -t dev",
        f"{DBX} auth profiles",
        f"echo 'run {DBX} bundle deploy yourself'",
        f"sed -i 's|a|b|; s|{DBX} bundle deploy|x|' notes.md",
        f"git commit -q -F - <<'EOF'\n{DBX} bundle deploy mentioned in a message\nEOF",
        f'git commit -m "docs: {DBX} bundle run; later"',
        "git push -u origin claude/sharp-fermat-70r48v",
        "git push",
        "git push --force-with-lease origin claude/x",
        "git commit -m 'add hooks'",
        "echo maintenance && git status",
    ],
)
def test_allowed_on_feature_branch(command: str) -> None:
    assert guard.check(command, branch="claude/x") is None


def test_commit_detection() -> None:
    assert guard.is_commit("ruff check . && git commit -m x")
    assert not guard.is_commit("echo 'git commit later'")
