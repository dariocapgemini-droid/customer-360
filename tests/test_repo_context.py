"""Smoke tests: the repo's context files are present and well-formed."""

import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
REQUIRED_FRONT_MATTER = {
    "doc_type",
    "title",
    "language",
    "version",
    "effective_from",
    "owner",
    "status",
    "lakehouse_target",
}


def _front_matter(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    assert text.startswith("---\n"), f"{path} has no front-matter"
    block = text.split("---\n", 2)[1]
    return {
        line.split(":", 1)[0].strip(): line.split(":", 1)[1].strip()
        for line in block.splitlines()
        if ":" in line and not line.startswith(" ")
    }


BUSINESS_DOCS = sorted(
    p for p in (ROOT / "business").rglob("*.md") if p.name not in {"README.md", "CLAUDE.md"}
)


@pytest.mark.parametrize("doc", BUSINESS_DOCS, ids=lambda p: str(p.relative_to(ROOT)))
def test_business_doc_front_matter(doc: Path) -> None:
    fm = _front_matter(doc)
    missing = REQUIRED_FRONT_MATTER - fm.keys()
    assert not missing, f"{doc} missing {missing}"
    assert fm["status"] in {"draft", "confirmed"}


def test_claude_settings_is_valid_json() -> None:
    json.loads((ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("skill", sorted((ROOT / ".claude" / "skills").glob("*/SKILL.md")))
def test_skill_front_matter(skill: Path) -> None:
    fm = _front_matter(skill)
    assert fm.get("name") == skill.parent.name
    assert fm.get("description")


def test_relative_markdown_links_resolve() -> None:
    import re

    broken = []
    for md in ROOT.rglob("*.md"):
        if ".git" in md.parts:
            continue
        for target in re.findall(r"\]\(([^)#\s]+)", md.read_text(encoding="utf-8")):
            if target.startswith(("http", "mailto:")):
                continue
            if not (md.parent / target).exists():
                broken.append(f"{md.relative_to(ROOT)} -> {target}")
    assert not broken, broken


def test_business_docs_target_the_landing_catalog() -> None:
    for doc in BUSINESS_DOCS:
        target = _front_matter(doc)["lakehouse_target"]
        assert target.startswith("/Volumes/trattoria_landing/manual/files/"), f"{doc}: {target}"


def test_business_docs_use_the_simulated_opening_date() -> None:
    for doc in BUSINESS_DOCS:
        text = doc.read_text(encoding="utf-8")
        assert _front_matter(doc)["effective_from"] == "2019-01-12", doc
        assert "2027" not in text, f"{doc} still mentions 2027"
