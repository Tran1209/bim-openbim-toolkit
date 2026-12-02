#!/usr/bin/env python3
"""Engineering Verifier Starter: Validate an .ifc model against a buildingSMART .ids specification."""

import argparse
from pathlib import Path
import ifcopenshell
from ifctester import ids, reporter


def run_verifier(ifc_path: Path, ids_path: Path, html_out: Path | None = None) -> None:
    model = ifcopenshell.open(str(ifc_path))
    specs = ids.open(str(ids_path))
    specs.validate(model)

    reporter.Console(specs).report()

    if html_out:
        html_out.parent.mkdir(parents=True, exist_ok=True)
        rep = reporter.Html(specs)
        rep.report()
        rep.to_file(str(html_out))
        print(f"Saved HTML report -> {html_out}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate an IFC file against an IDS specification.")
    parser.add_argument("ifc", type=Path, help="Path to .ifc model")
    parser.add_argument("ids", type=Path, help="Path to .ids specification")
    parser.add_argument("--html", type=Path, default=None, help="Optional HTML report path")
    args = parser.parse_args()
    run_verifier(args.ifc, args.ids, args.html)


if __name__ == "__main__":
    main()
