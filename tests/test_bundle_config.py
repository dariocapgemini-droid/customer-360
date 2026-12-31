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
    job = _load("bundle/resources/jobs/sim_service_tick.yml")["resources"]["jobs"][
        "sim_service_tick"
    ]
    sched = job["schedule"]
    assert sched["pause_status"] == "PAUSED"
    assert sched["timezone_id"] == "Europe/Stockholm"
    assert sched["quartz_cron_expression"] == "0 0 0,6,12,18 * * ?"


def test_job_python_file_exists() -> None:
    job = _load("bundle/resources/jobs/sim_service_tick.yml")["resources"]["jobs"][
        "sim_service_tick"
    ]
    rel = job["tasks"][0]["spark_python_task"]["python_file"]
    assert (ROOT / "bundle/resources/jobs" / rel).resolve().exists()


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
    jobs = _load("bundle/resources/jobs/sim_service_tick.yml")["resources"]["jobs"]
    for key, job in jobs.items():
        assert SNAKE.match(job["name"]), f"{job['name']} must be <domain>_<purpose>_<action>"
        assert key == job["name"], "resource key and deployed name must be identical"


CATALOGS = {"landing", "sources", "dataproducts", "ops"}


def _unity_catalog_resources() -> dict:
    """schemas.yml and volumes.yml merged into one resources dict."""
    res: dict = {}
    for name in ("schemas", "volumes"):
        res.update(_load(f"bundle/resources/unity_catalog/{name}.yml")["resources"])
    return res


def test_unity_catalog_structure_follows_adr_0006() -> None:
    res = _unity_catalog_resources()
    assert "catalogs" not in res, "catalogs are created by hand on Free Edition (ADR-0005)"
    for key, schema in res["schemas"].items():
        cat_key = key.removesuffix("_" + schema["name"])
        assert cat_key in CATALOGS, f"schema key {key} must be <catalog>_<schema>"
        assert schema["catalog_name"] == f"trattoria_{cat_key}"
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
        assert vol["catalog_name"] == res["schemas"][schema_key]["catalog_name"]
        assert SNAKE_ANY.match(vol["name"])
    assert {v["name"] for v in res["volumes"].values()} == {"files", "state"}


def test_no_medallion_names_in_bundle() -> None:
    text = "".join(
        f.read_text(encoding="utf-8")
        for f in (ROOT / "bundle" / "resources" / "unity_catalog").glob("*.yml")
    )
    for word in ("bronze", "silver", "gold"):
        assert word not in text.lower()


def test_bundle_is_not_in_development_mode() -> None:
    assert "mode" not in _load("bundle/databricks.yml")["targets"]["dev"]


def test_owner_group_comes_from_secret_not_from_git() -> None:
    assert "default" not in _load("bundle/databricks.yml")["variables"]["owner_group"]
    for wf in (ROOT / ".github" / "workflows").glob("*.yml"):
        assert "BUNDLE_VAR_owner_group: ${{ secrets.OWNER_GROUP }}" in wf.read_text()


def test_bundle_wide_permissions_go_to_owner_group_only() -> None:
    perms = _load("bundle/databricks.yml")["permissions"]
    assert perms == [{"group_name": "${var.owner_group}", "level": "CAN_MANAGE"}]


def test_catalog_names_are_exactly_the_four_agreed_ones() -> None:
    res = _unity_catalog_resources()
    used = {s["catalog_name"] for s in res["schemas"].values()}
    allowed = {f"trattoria_{c}" for c in ("landing", "sources", "dataproducts", "ops")}
    assert used <= allowed


def test_resource_files_are_split_by_kind_and_included() -> None:
    """jobs/ holds only jobs, unity_catalog/ one kind per file; both folders are included."""
    res_dir = ROOT / "bundle" / "resources"
    assert not list(res_dir.glob("*.yml")), "resource files belong in a subfolder"
    for f in (res_dir / "jobs").glob("*.yml"):
        assert set(_load(str(f.relative_to(ROOT)))["resources"]) == {"jobs"}
    assert set(_load("bundle/resources/unity_catalog/schemas.yml")["resources"]) == {"schemas"}
    assert set(_load("bundle/resources/unity_catalog/volumes.yml")["resources"]) == {"volumes"}
    include = _load("bundle/databricks.yml")["include"]
    assert include == ["resources/jobs/*.yml", "resources/unity_catalog/*.yml"]


def test_pr_checks_run_in_parallel_behind_one_required_gate() -> None:
    jobs = _load(".github/workflows/pr-validate.yml")["jobs"]
    assert {"lint_test", "bundle_validate", "validate"} <= set(jobs)
    for name in ("lint_test", "bundle_validate"):
        assert "needs" not in jobs[name], f"{name} must run in parallel, not wait for another job"
    assert set(jobs["validate"]["needs"]) == {"lint_test", "bundle_validate"}
    assert "always()" in str(jobs["validate"]["if"]), (
        "gate must also run (and fail) when a job fails"
    )


def test_volumes_are_protected_from_destroy() -> None:
    """Deleting a managed volume deletes its files, so every volume has prevent_destroy."""
    res = _unity_catalog_resources()
    for key, vol in res["volumes"].items():
        assert vol.get("lifecycle", {}).get("prevent_destroy") is True, key


def test_every_job_carries_the_project_tags_and_a_serverless_environment_version() -> None:
    for path in sorted((ROOT / "bundle" / "resources" / "jobs").glob("*.yml")):
        for key, job in _load(f"bundle/resources/jobs/{path.name}")["resources"]["jobs"].items():
            tags = job.get("tags", {})
            assert tags.get("project") == "trattoria_vasastan", key
            assert tags.get("domain") == key.split("_")[0], f"{key}: domain tag = name prefix"
            assert {"phase", "managed_by"} <= set(tags), key
            for env in job["environments"]:
                spec = env["spec"]
                assert "client" not in spec, "`client` is deprecated: use environment_version"
                assert (
                    spec["environment_version"].isdigit() and int(spec["environment_version"]) >= 6
                )
