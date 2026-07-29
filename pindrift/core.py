from __future__ import annotations

from typing import List, Tuple

from pindrift._parser import DEFAULT_FILES
from pindrift._parser import PackageSummary as PackageSummary
from pindrift._parser import Pin as Pin
from pindrift._parser import parse_files as parse_files
from pindrift._parser import packages_summary as packages_summary
from pindrift._parser import summarize_counters as summarize_counters
from pindrift._parser import summarize_packages as summarize_packages

# Re-export parser symbols under `pindrift.core` to preserve editable-install behavior.
__all__ = [
    "DEFAULT_FILES",
    "PackageSummary",
    "Pin",
    "parse_files",
    "packages_summary",
    "summarize_counters",
    "summarize_packages",
]
