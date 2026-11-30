"""Command line for pal-csv."""
from __future__ import annotations

import argparse
import json
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

from . import __version__
from .check import DEFAULT_MAX_HEIGHT_CM, DEFAULT_MAX_WEIGHT_KG, audit


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="pal-csv",
        description="Check pallet height and weight against planning maxima.",
    )
    p.add_argument("--version", action="version", version=f"pal-csv {__version__}")
    p.add_argument("file")
    p.add_argument("--max-height", default=str(DEFAULT_MAX_HEIGHT_CM), help="planning maximum height in cm (default 180)")
    p.add_argument("--max-weight", default=str(DEFAULT_MAX_WEIGHT_KG), help="planning maximum weight in kg (default 1000)")
    p.add_argument("--height-col")
    p.add_argument("--weight-col")
    p.add_argument("--strict", action="store_true")
    p.add_argument("--format", choices=("text", "json"), default="text")
    a = p.parse_args(argv)
    try:
        findings, summary = audit(
            Path(a.file),
            max_height=Decimal(a.max_height),
            max_weight=Decimal(a.max_weight),
            height_col=a.height_col,
            weight_col=a.weight_col,
        )
    except (OSError, ValueError, UnicodeDecodeError, InvalidOperation) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    if a.format == "json":
        json.dump({"summary": summary, "findings": [f.__dict__ for f in findings]}, sys.stdout, indent=2, default=str)
        sys.stdout.write("\n")
    else:
        print(f"{summary['rows']} row(s): {summary['errors']} error(s), {summary['warnings']} warning(s)")
        for f in findings:
            print(f"  {f.line()}")
    errors = any(f.level == "error" for f in findings)
    warnings = any(f.level == "warning" for f in findings)
    if errors or (a.strict and warnings):
        return 1
    return 0
