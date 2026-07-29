from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, List, Set, Tuple


DEFAULT_FILES = (
    "requirements.txt",
    "requirements-dev.txt",
    "requirements.in",
    "Pipfile",
    "Pipfile.lock",
    "pyproject.toml",
    "setup.cfg",
    "setup.py",
    "constraints.txt",
    "requirements/*.txt",
)
COMMENT_RE = re.compile(r"(?:^|(?<=\s))#.*$")
INLINE_ENV_RE = re.compile(r";\s*[^\r\n]*")
LINE_RE = re.compile(r"^[A-Za-z0-9_.\-]+(?:[^#;\r\n]*)")


@dataclass(frozen=True)
class Pin:
    file: Path
    raw: str
    name: str
    specifier: str = ""


@dataclass
class PackageSummary:
    files: List[Path] = field(default_factory=list)
    specifiers: List[str] = field(default_factory=list)


def _normalize_name(name: str) -> str:
    normalized = re.sub(r"[-_.]+", "-", name.strip()).lower()
    normalized = re.sub(r"^-+|-+$", "", normalized)
    return normalized


def _candidate_paths(roots: List[Path], pattern: str) -> List[Path]:
    paths: List[Path] = []
    has_star = "*" in pattern
    for root in roots:
        base = Path(root)
        if has_star:
            paths.extend(base.glob(pattern))
        else:
            candidate = base / pattern
            if candidate.exists() and candidate.is_file():
                paths.append(candidate)
    return paths


def _is_pinned(specifier: str) -> bool:
    normalized = specifier.strip().lower()
    return bool(
        re.search(r"==\s*[^,\s]+", normalized)
        or re.search(r"~=\s*[^,\s]+", normalized)
        or re.search(r"===\s*[^,\s]+", normalized)
    )


def _require_lines(text: str) -> Iterable[str]:
    for line in text.splitlines():
        cleaned = COMMENT_RE.sub("", line).strip()
        if cleaned:
            yield cleaned


def _split_package_line(line: str) -> Tuple[str, str]:
    text = INLINE_ENV_RE.sub("", line).strip()
    if not text:
        raise ValueError("empty line")
    match = LINE_RE.match(text)
    if not match:
        raise ValueError(f"unrecognized line: {line}")
    segment = match.group(0)
    idx = next((i for i, ch in enumerate(segment) if ch in "=<>!~,"), len(segment))
    return _normalize_name(segment[:idx]), segment[idx:]


def parse_files(
    roots: List[str | Path],
    patterns: List[str | Path],
) -> Tuple[List[Pin], List[str]]:
    norm_roots = [Path(root) for root in roots]
    seen: Set[str] = set()
    pins: List[Pin] = []
    skipped: List[str] = []
    for pattern in patterns:
        files = _candidate_paths(norm_roots, str(pattern))
        for path in files:
            if not path.is_file():
                skipped.append(str(path))
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                skipped.append(str(path))
                continue
            for raw_line in _require_lines(text):
                line = INLINE_ENV_RE.sub("", raw_line).strip()
                if not line:
                    continue
                try:
                    name, spec = _split_package_line(line)
                except ValueError:
                    skipped.append(f"{path}: {raw_line}")
                    continue
                if name in seen:
                    continue
                pins.append(Pin(file=path, raw=raw_line, name=name, specifier=spec))
                seen.add(name)
    return pins, skipped


def summarize_counters(pins: List[Pin]) -> Tuple[Counter, Counter]:
    pinned = Counter()
    loose = Counter()
    for pin in pins:
        if _is_pinned(pin.specifier):
            pinned[pin.name] += 1
        else:
            loose[pin.name] += 1
    return pinned, loose


def summarize_packages(pins: List[Pin]) -> dict[str, PackageSummary]:
    packages: dict[str, PackageSummary] = {}
    for pin in pins:
        summary = packages.setdefault(pin.name, PackageSummary())
        summary.specifiers.append(pin.specifier)
        if pin.file not in summary.files:
            summary.files.append(pin.file)
    return packages


def packages_summary(pins: List[Pin]) -> dict[str, PackageSummary]:
    return summarize_packages(pins)
