"""Offline checks for the bundle and workflow files (real validation runs in CI)."""

import os
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]


def _load(rel: str) -> dict:
    return yaml.safe_load((ROOT / rel).read_text(encoding="utf-8"))


def test_bundle_has_no_workspace_host() -> None:
    cfg = _load("bundle/databricks.yml")
    assert "host" not in str(cfg), "public repo: the host must come from env/profile, not git"
    assert cfg["bundle"]["name"] == "trattoria_vasastan"


def test_simulation_job_schedule_is_paused_and_stockholm() -> None:
    job = _load("bundle/resources/simulation_job.yml")["resources"]["jobs"]["simulation_tick"]
    sched = job["schedule"]
    assert sched["pause_status"] == "PAUSED"
    assert sched["timezone_id"] == "Europe/Stockholm"
    assert sched["quartz_cron_expression"] == "0 0 0,6,12,18 * * ?"


def test_job_python_file_exists() -> None:
    job = _load("bundle/resources/simulation_job.yml")["resources"]["jobs"]["simulation_tick"]
    rel = job["tasks"][0]["spark_python_task"]["python_file"]
    assert (ROOT / "bundle/resources" / rel).resolve().exists()


def test_deploy_needs_validate_and_environment_approval() -> None:
    wf = _load(".github/workflows/deploy.yml")
    deploy = wf["jobs"]["deploy"]
    assert deploy["needs"] == "validate"
    assert deploy["environment"] == "dev"
    assert "main" in wf[True]["push"]["branches"]  # PyYAML parses the key `on` as True


def test_workflows_never_inline_secrets() -> None:
    for wf in (ROOT / ".github" / "workflows").glob("*.yml"):
        text = wf.read_text(encoding="utf-8")
        assert "dapi" not in text and "https://" not in text.replace("https://json", "")


SECRET_CHECK = ROOT / ".github" / "scripts" / "check_databricks_secrets.sh"
GOOD_ENV = {
    "DATABRICKS_HOST": "https://dbc-example.cloud.databricks.com",
    "DATABRICKS_CLIENT_ID": "12345678-1234-1234-1234-123456789abc",
    "DATABRICKS_CLIENT_SECRET": "dose-fake-secret-value",
}


def _run_secret_check(**overrides: str) -> subprocess.CompletedProcess:
    env = {"PATH": os.environ["PATH"], **GOOD_ENV, **overrides}
    return subprocess.run(
        ["bash", str(SECRET_CHECK)], env=env, capture_output=True, text=True, check=False
    )


def test_secret_check_accepts_good_shapes() -> None:
    assert _run_secret_check().returncode == 0


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("DATABRICKS_HOST", "https://dbc-example.cloud.databricks.com/"),
        ("DATABRICKS_HOST", "https://dbc-example.cloud.databricks.com\n"),
        ("DATABRICKS_HOST", ""),
        ("DATABRICKS_CLIENT_ID", "1111111111111111"),
        ("DATABRICKS_CLIENT_ID", ""),
        ("DATABRICKS_CLIENT_SECRET", "dose-fake secret"),
        ("DATABRICKS_CLIENT_SECRET", "dose-fake-secret\n"),
        ("DATABRICKS_CLIENT_SECRET", ""),
    ],
)
def test_secret_check_rejects_bad_shapes_without_printing_values(name: str, value: str) -> None:
    res = _run_secret_check(**{name: value})
    assert res.returncode == 1
    assert "PROBLEM" in res.stdout
    assert GOOD_ENV["DATABRICKS_CLIENT_SECRET"] not in res.stdout + res.stderr


def test_workflows_force_service_principal_auth() -> None:
    for wf in (ROOT / ".github" / "workflows").glob("*.yml"):
        text = wf.read_text(encoding="utf-8")
        assert text.count("DATABRICKS_AUTH_TYPE: oauth-m2m") == text.count("DATABRICKS_HOST:")
