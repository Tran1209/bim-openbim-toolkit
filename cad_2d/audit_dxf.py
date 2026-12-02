#!/usr/bin/env python3
"""AutoCAD Tang 3 Starter: Audit DXF layers, block counts, and total line/polyline lengths."""

import argparse
import csv
import math
from collections import Counter, defaultdict
from pathlib import Path
import ezdxf


def entity_length(entity) -> float:
    etype = entity.dxftype()
    if etype == "LINE":
        return entity.dxf.start.distance(entity.dxf.end)
    if etype == "LWPOLYLINE":
        pts = list(entity.get_points("xy"))
        if len(pts) < 2:
            return 0.0
        total = sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1))
        if entity.closed:
            total += math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1])
        return total
    if etype == "ARC":
        r = entity.dxf.radius
        a = (entity.dxf.end_angle - entity.dxf.start_angle) % 360.0
        return r * math.radians(a)
    if etype == "CIRCLE":
        return 2.0 * math.pi * entity.dxf.radius
    return 0.0


def audit_dxf(dxf_path: Path, csv_out: Path | None = None) -> None:
    doc = ezdxf.readfile(str(dxf_path))
    msp = doc.modelspace()

    layer_counts: Counter[str] = Counter()
    layer_lengths: defaultdict[str, float] = defaultdict(float)
    block_counts: Counter[str] = Counter()

    for e in msp:
        layer = e.dxf.layer
        layer_counts[layer] += 1
        layer_lengths[layer] += entity_length(e)
        if e.dxftype() == "INSERT":
            block_counts[e.dxf.name] += 1

    print(f"=== DXF AUDIT: {dxf_path.name} ===")
    print(f"Total entities in Modelspace: {sum(layer_counts.values())}")
    print(f"Total active layers: {len(layer_counts)}\n")

    print(f"{'Layer':<35} {'Entities':>10} {'Total Length (drawing units)':>30}")
    print("-" * 78)
    for layer, count in layer_counts.most_common():
        print(f"{layer:<35} {count:>10} {layer_lengths[layer]:>30.2f}")

    if block_counts:
        print("\n=== TOP BLOCKS (INSERT) ===")
        for name, count in block_counts.most_common(30):
            print(f"  {name:<35} x{count}")

    if csv_out:
        csv_out.parent.mkdir(parents=True, exist_ok=True)
        with csv_out.open("w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["Layer", "EntityCount", "TotalLength"])
            for layer, count in layer_counts.most_common():
                w.writerow([layer, count, round(layer_lengths[layer], 3)])
        print(f"\nSaved CSV report -> {csv_out}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit DXF layers, lengths, and block counts.")
    parser.add_argument("dxf", type=Path, help="Path to .dxf file")
    parser.add_argument("--out", type=Path, default=None, help="Optional CSV output path")
    args = parser.parse_args()
    audit_dxf(args.dxf, args.out)


if __name__ == "__main__":
    main()
