"""Offline checks for the bundle and workflow files (real validation runs in CI)."""

import os
import re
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
    job = _load("bundle/resources/jobs.yml")["resources"]["jobs"]["sim_service_tick"]
    sched = job["schedule"]
    assert sched["pause_status"] == "PAUSED"
    assert sched["timezone_id"] == "Europe/Stockholm"
    assert sched["quartz_cron_expression"] == "0 0 0,6,12,18 * * ?"


def test_job_python_file_exists() -> None:
    job = _load("bundle/resources/jobs.yml")["resources"]["jobs"]["sim_service_tick"]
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
    "BUNDLE_VAR_owner_group": "example-owner-group",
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
        ("BUNDLE_VAR_owner_group", ""),
        ("BUNDLE_VAR_owner_group", " example-owner-group"),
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


SNAKE = re.compile(r"^[a-z][a-z0-9]*(_[a-z0-9]+)+$")
SNAKE_ANY = re.compile(r"^[a-z][a-z0-9_]*$")


def test_job_names_follow_domain_purpose_action() -> None:
    jobs = _load("bundle/resources/jobs.yml")["resources"]["jobs"]
    for key, job in jobs.items():
        assert SNAKE.match(job["name"]), f"{job['name']} must be <domain>_<purpose>_<action>"
        assert key == job["name"], "resource key and deployed name must be identical"


def test_unity_catalog_structure_follows_adr_0006() -> None:
    res = _load("bundle/resources/unity_catalog.yml")["resources"]
    assert {k: c["name"] for k, c in res["catalogs"].items()} == {
        "landing": "trattoria_landing",
        "sources": "trattoria_sources",
        "data_products": "trattoria_data_products",
        "ops": "trattoria_ops",
    }
    for key, schema in res["schemas"].items():
        cat_key = key.removesuffix("_" + schema["name"])
        assert cat_key in res["catalogs"], f"schema key {key} must be <catalog>_<schema>"
        assert schema["catalog_name"] == f"${{resources.catalogs.{cat_key}.name}}"
        assert SNAKE_ANY.match(schema["name"])
    # landing and sources share the same source-application schema names
    by_catalog = {
        cat: {s["name"] for k, s in res["schemas"].items() if k.startswith(cat + "_")}
        for cat in ("landing", "sources")
    }
    assert by_catalog["landing"] == by_catalog["sources"] == {"pos", "booking", "manual"}
    for key, vol in res["volumes"].items():
        schema_key = key.removesuffix("_" + vol["name"])
        assert schema_key in res["schemas"], f"volume key {key} must be <schema key>_<volume>"
        assert vol["schema_name"] == f"${{resources.schemas.{schema_key}.name}}"
        assert vol["catalog_name"].startswith("${resources.catalogs.")
        assert SNAKE_ANY.match(vol["name"])
    assert {v["name"] for v in res["volumes"].values()} == {"files", "state"}


def test_no_medallion_names_in_bundle() -> None:
    text = (ROOT / "bundle" / "resources" / "unity_catalog.yml").read_text(encoding="utf-8")
    for word in ("bronze", "silver", "gold"):
        assert word not in text.lower()


def test_bundle_is_not_in_development_mode() -> None:
    assert "mode" not in _load("bundle/databricks.yml")["targets"]["dev"]


def test_grants_use_variable_not_a_literal_group_name() -> None:
    catalogs = _load("bundle/resources/unity_catalog.yml")["resources"]["catalogs"]
    for cat in catalogs.values():
        (grant,) = cat["grants"]
        assert grant["principal"] == "${var.owner_group}"  # public repo: no real names in git
        assert {"ALL_PRIVILEGES", "MANAGE"} <= set(grant["privileges"])
    assert "default" not in _load("bundle/databricks.yml")["variables"]["owner_group"]
    for wf in (ROOT / ".github" / "workflows").glob("*.yml"):
        assert "BUNDLE_VAR_owner_group: ${{ secrets.OWNER_GROUP }}" in wf.read_text()


def test_bundle_wide_permissions_go_to_owner_group_only() -> None:
    perms = _load("bundle/databricks.yml")["permissions"]
    assert perms == [{"group_name": "${var.owner_group}", "level": "CAN_MANAGE"}]
