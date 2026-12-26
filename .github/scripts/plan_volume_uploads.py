"""Print the upload plan for the deploy job: one line `<local file>\t<volume path>` per file.

- Markdown in business/ goes to the `lakehouse_target` folder of its front-matter (ADR-0008).
- The owner's files in data/manual/ (CSV, XLSX) go to the root of the manual landing volume.
Uploads overwrite (the volume holds the latest version; git keeps the history).
Standard library only, so the workflow needs no install step.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VOLUME_ROOT = "/Volumes/trattoria_landing/manual/files/"
SKIP = {"README.md", "CLAUDE.md"}


def _front_matter(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    match = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not match:
        return {}
    pairs = (line.split(":", 1) for line in match.group(1).splitlines() if ":" in line)
    return {k.strip(): v.strip() for k, v in pairs}


def _destination(folder: str, name: str) -> str:
    if not folder.startswith(VOLUME_ROOT) or ".." in folder:
        raise ValueError(f"upload target outside the manual landing volume: {folder}")
    return folder.rstrip("/") + "/" + name


def plan(root: Path = ROOT) -> list[tuple[str, str]]:
    rows: list[tuple[str, str]] = []
    for doc in sorted((root / "business").rglob("*.md")):
        if doc.name in SKIP:
            continue
        folder = _front_matter(doc).get("lakehouse_target")
        if folder:
            rows.append((str(doc.relative_to(root)), _destination(folder, doc.name)))
    for pattern in ("*.csv", "*.xlsx"):
        for file in sorted((root / "data" / "manual").glob(pattern)):
            rows.append((str(file.relative_to(root)), _destination(VOLUME_ROOT, file.name)))
    destinations = [dest for _, dest in rows]
    if len(destinations) != len(set(destinations)):
        raise ValueError("two files would be uploaded to the same volume path")
    return rows


if __name__ == "__main__":
    try:
        for src, dest in plan():
            print(f"{src}\t{dest}")
    except ValueError as err:
        sys.exit(str(err))
