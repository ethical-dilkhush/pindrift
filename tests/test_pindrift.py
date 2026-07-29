from __future__ import annotations

import sys
from pathlib import Path
from tempfile import TemporaryDirectory

PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR))

from pindrift.core import (
    DEFAULT_FILES,
    parse_files,
    summarize_counters,
    summarize_packages,
)


def make_project(tmp_path: Path, files: dict[str, str]) -> Path:
    project = Path(tmp_path) / "sample"
    for name, content in files.items():
        target = project / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
    return project


def test_basic_pins() -> None:
    with TemporaryDirectory() as tmpdir:
        project = make_project(Path(tmpdir), {"requirements.txt": "requests==2.31.0\nflask>=2.0\nhttpx===0.25.2\n"})
        pins, skipped = parse_files([project], ["requirements.txt"])
        names = {pin.name: pin.specifier for pin in pins}
        assert names["requests"] == "==2.31.0"
        assert names["flask"] == ">=2.0"
        assert names["httpx"] == "===0.25.2"
        assert skipped == []


def test_duplicate_packages_are_omitted() -> None:
    with TemporaryDirectory() as tmpdir:
        project = make_project(Path(tmpdir), {"requirements.txt": "requests==2.31.0\nrequests>=2.0\n"})
        pins, _ = parse_files([project], ["requirements.txt"])
        assert len([pin for pin in pins if pin.name == "requests"]) == 1


def test_summarize_aggregates_files() -> None:
    with TemporaryDirectory() as tmpdir:
        project = make_project(
            Path(tmpdir),
            {
                "requirements.txt": "requests==2.31.0\n",
                "requirements-dev.txt": "pytest==7.4.0\n",
            },
        )
        pins, _ = parse_files([project], ["requirements.txt", "requirements-dev.txt"])
        packages = summarize_packages(pins)
        assert "requests" in packages
        assert any(path.name == "requirements.txt" for path in packages["requests"].files)
        assert packages["requests"].specifiers == ["==2.31.0"]


def test_counters_split_pins() -> None:
    with TemporaryDirectory() as tmpdir:
        project = make_project(Path(tmpdir), {"requirements.txt": "requests==2.31.0\nflask\nrich>=13.0\n"})
        pins, _ = parse_files([project], ["requirements.txt"])
        pinned, loose = summarize_counters(pins)
        assert pinned["requests"] == 1
        assert loose["flask"] == 1
        assert loose["rich"] == 1
