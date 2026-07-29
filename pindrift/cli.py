from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List, Optional, Sequence, Tuple

from pindrift.core import DEFAULT_FILES, PackageSummary, parse_files, summarize_counters, summarize_packages


def _render_name(name: str, summary: PackageSummary, loose_only: bool) -> str:
    specs = sorted(summary.specifiers, key=lambda s: s.strip() or " ")
    pinned = any(s.strip() for s in specs)
    if loose_only and pinned:
        return ""
    files = sorted(summary.files)
    files_part = ", ".join(str(file) for file in files)
    spec = specs[0] if len(specs) == 1 else f"{', '.join(specs)} (multiple)"
    name_text = name if spec == "" else f"{name}{spec}"
    return f"{name_text} -> {files_part}"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pindrift",
        description="Audit pinned dependencies across requirements-like files.",
    )
    parser.add_argument("paths", nargs="*", default=["."], help="Project roots.")
    parser.add_argument("--patterns", default=",".join(DEFAULT_FILES), help="Comma-separated file patterns to scan.")
    parser.add_argument("--loose-only", action="store_true", help="Show only unpinned or unspecified packages.")
    parser.add_argument("--summary", action="store_true", help="Show overall pinned and unpinned counts.")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON output.")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    roots: List[Path] = []
    for path in args.paths:
        candidate = Path(path).resolve()
        if not candidate.exists():
            print(f"pindrift: path not found: {path}", file=sys.stderr)
            return 1
        roots.append(candidate)

    patterns = [pattern.strip() for pattern in args.patterns.split(",") if pattern.strip()]
    pins, skipped = parse_files(roots, patterns)
    packages = summarize_packages(pins)

    if args.json:
        payload = {
            name: {
                "files": sorted(set(str(path) for path in summary.files)),
                "specifiers": summary.specifiers,
            }
            for name, summary in packages.items()
        }
        print(json.dumps(payload, indent=2, sort_keys=True))
        return 0

    lines = []
    for name, summary in sorted(packages.items()):
        rendered = _render_name(name, summary, args.loose_only)
        if rendered:
            lines.append(rendered)
    hidden = len(packages) - len(lines)
    for line in lines:
        print(line)
    if skipped:
        print(f"# skipped {len(skipped)} unmatched or unreadable entries", file=sys.stderr)
    if args.summary:
        pinned_counts, loose_counts = summarize_counters(pins)
        print(f"summary: {len(packages)} packages, {sum(pinned_counts.values())} pinned, {sum(loose_counts.values())} unpinned", file=sys.stderr)
    note = f"# output hidden: {hidden}" if args.loose_only and hidden else f"# total packages: {len(packages)}"
    print(note, file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
