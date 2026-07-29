# pindrift

<p align="left">
  <img src="https://img.shields.io/badge/python-3.10%2B-blue" alt="Python" />
  <img src="https://img.shields.io/badge/status-stable-green" alt="Status" />
  <img src="https://img.shields.io/badge/cli-audit-green" alt="CLI" />
</p>

Scan requirements-like files and report where each dependency is pinned.

## About

`pindrift` collects package references from `requirements.txt`, `pyproject.toml`, and similar manifest files, normalizes package names, and shows which files define each dependency. It is designed to reduce manual grep work when auditing pins across a multi-file project.

## Features

- Resolve `requirements*.txt`, `Pipfile`, `pyproject.toml`, and other common manifest files.
- Normalize package names to PEP 503 form.
- Report the file and pinned specifier for each dependency.
- Drop duplicate package references after first discovery.
- Emit human-readable lines or JSON output.

## Installation

```bash
python -m pip install -e .
```

Or run it directly from this checkout:

```bash
python -m pindrift path/to/project
```

## Usage

```bash
pindrift [paths ...]
```

Default `paths` is `.`.

```bash
pindrift --json my-package
```

```json
{
  "requests": {
    "files": [
      "requirements.txt"
    ],
    "specifiers": [
      "==2.31.0"
    ]
  }
}
```

## Project structure

```text
pindrift/
  pindrift/        package code
    core.py        parsing, normalization, summaries
    cli.py         argparse entrypoint
  README.md
  LICENSE
```

## Tags / keywords

`audit`, `dependencies`, `pins`, `requirements`, `python`
