#!/usr/bin/env python3
"""OpenBIM IFC 4.3 Inspector: Spatial tree, element counts, and Qto_* 5D quantity extraction."""

import argparse
import csv
from collections import Counter
from pathlib import Path
import ifcopenshell
import ifcopenshell.util.element as ifc_elem


def print_spatial_tree(obj, level: int = 0) -> None:
    indent = "  " * level
    print(f"{indent}- {obj.is_a()}: {getattr(obj, 'Name', None) or '(unnamed)'} [{obj.GlobalId}]")
    for rel in getattr(obj, "IsDecomposedBy", []):
        for child in rel.RelatedObjects:
            print_spatial_tree(child, level + 1)


def inspect_ifc(ifc_path: Path, csv_out: Path | None = None) -> None:
    model = ifcopenshell.open(str(ifc_path))
    print(f"=== IFC MODEL: {ifc_path.name} (Schema: {model.schema}) ===\n")

    print("--- SPATIAL HIERARCHY ---")
    for proj in model.by_type("IfcProject"):
        print_spatial_tree(proj)

    elements = model.by_type("IfcProduct")
    counts = Counter(e.is_a() for e in elements)
    print("\n--- ELEMENT COUNTS ---")
    for cls, n in counts.most_common():
        print(f"  {cls:<30} {n:>6}")

    if csv_out:
        csv_out.parent.mkdir(parents=True, exist_ok=True)
        rows = []
        for elem in model.by_type("IfcElement"):
            qtos = ifc_elem.get_psets(elem, qtos_only=True)
            flat_qto = {}
            for qset_name, props in qtos.items():
                for k, v in props.items():
                    if k != "id":
                        flat_qto[f"{qset_name}.{k}"] = v
            rows.append({
                "GlobalId": elem.GlobalId,
                "IfcClass": elem.is_a(),
                "Name": elem.Name or "",
                "PredefinedType": getattr(elem, "PredefinedType", "") or "",
                "NetVolume": next((v for k, v in flat_qto.items() if k.endswith(".NetVolume")), ""),
                "NetArea": next((v for k, v in flat_qto.items() if k.endswith(".NetArea") or k.endswith(".NetSideArea")), ""),
                "Length": next((v for k, v in flat_qto.items() if k.endswith(".Length")), ""),
            })
        with csv_out.open("w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=["GlobalId", "IfcClass", "Name", "PredefinedType", "NetVolume", "NetArea", "Length"])
            w.writeheader()
            w.writerows(rows)
        print(f"\nSaved 5D Qto CSV -> {csv_out} ({len(rows)} elements)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect an IFC file and export base Qto_* quantities.")
    parser.add_argument("ifc", type=Path, help="Path to .ifc file")
    parser.add_argument("--out", type=Path, default=None, help="Optional CSV output path")
    args = parser.parse_args()
    inspect_ifc(args.ifc, args.out)


if __name__ == "__main__":
    main()
