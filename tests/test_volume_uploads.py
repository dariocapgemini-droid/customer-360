"""The deploy job's upload plan (ADR-0008): what goes into the manual landing volume."""

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".github" / "scripts" / "plan_volume_uploads.py"
VOLUME = "/Volumes/trattoria_landing/manual/files/"


def _module():
    spec = importlib.util.spec_from_file_location("plan_volume_uploads", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_plan_covers_documents_and_owner_files() -> None:
    plan = dict(_module().plan())
    assert plan["business/menu/dinner-menu.md"] == VOLUME + "documents/menu/dinner-menu.md"
    assert plan["data/manual/menu_item_cost.csv"] == VOLUME + "menu_item_cost.csv"
    assert plan["business/staff/staff-roster.md"].startswith(VOLUME + "documents/")


def test_plan_stays_in_the_manual_volume_and_skips_instructions() -> None:
    plan = _module().plan()
    assert all(dest.startswith(VOLUME) and ".." not in dest for _, dest in plan)
    assert not any(src.endswith(("README.md", "CLAUDE.md")) for src, _ in plan)
    assert len({dest for _, dest in plan}) == len(plan)


def test_plan_refuses_a_target_outside_the_volume(tmp_path: Path) -> None:
    doc = tmp_path / "business" / "x.md"
    doc.parent.mkdir(parents=True)
    doc.write_text("---\nlakehouse_target: /Volumes/other_catalog/x/files/\n---\nbody\n")
    with pytest.raises(ValueError):
        _module().plan(tmp_path)


def test_deploy_job_uploads_after_the_bundle_deploy_and_only_there() -> None:
    text = (ROOT / ".github" / "workflows" / "deploy.yml").read_text(encoding="utf-8")
    assert text.count("plan_volume_uploads.py") == 2  # comment + call, in the deploy job only
    assert text.index("bundle deploy") < text.index("fs cp --overwrite")
    assert text.index("environment: dev") < text.index("fs cp --overwrite")
    pr = (ROOT / ".github" / "workflows" / "pr-validate.yml").read_text(encoding="utf-8")
    assert "fs cp" not in pr
