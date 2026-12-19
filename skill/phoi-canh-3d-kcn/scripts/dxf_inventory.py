#!/usr/bin/env python3
"""Kiểm kê nhanh file DXF trước khi dựng 3D.

Thống kê theo layer: số đối tượng theo loại, polyline kín/hở, tổng diện tích
vùng kín, khoảng tọa độ (extents) và cảnh báo tọa độ lớn / Z khác 0.

Cách dùng:
    pip install ezdxf
    python3 dxf_inventory.py duong_dan/file.dxf [--csv bao_cao.csv]
"""
import argparse
import csv
import math
import sys
from collections import defaultdict

try:
    import ezdxf
    from ezdxf import bbox
except ImportError:
    sys.exit("Cần cài ezdxf: pip install ezdxf")


def poly_area(points):
    s = 0.0
    n = len(points)
    for i in range(n):
        x1, y1 = points[i][0], points[i][1]
        x2, y2 = points[(i + 1) % n][0], points[(i + 1) % n][1]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2.0


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dxf")
    ap.add_argument("--csv", help="Xuất bảng thống kê ra CSV")
    args = ap.parse_args()

    try:
        doc = ezdxf.readfile(args.dxf)
    except (IOError, ezdxf.DXFStructureError) as e:
        sys.exit(f"Không đọc được file: {e}")

    msp = doc.modelspace()
    stats = defaultdict(lambda: {"types": defaultdict(int), "closed": 0, "open": 0,
                                 "area": 0.0, "nonzero_z": 0})
    for e in msp:
        layer = e.dxf.layer
        st = stats[layer]
        t = e.dxftype()
        st["types"][t] += 1
        if t == "LWPOLYLINE":
            if e.closed:
                st["closed"] += 1
                st["area"] += poly_area(list(e.get_points("xy")))
            else:
                st["open"] += 1
            if abs(e.dxf.elevation or 0) > 1e-6:
                st["nonzero_z"] += 1
        elif t == "POLYLINE":
            pts = [v.dxf.location for v in e.vertices]
            if e.is_closed:
                st["closed"] += 1
                st["area"] += poly_area(pts)
            else:
                st["open"] += 1
            if any(abs(p[2]) > 1e-6 for p in pts):
                st["nonzero_z"] += 1
        elif t in ("LINE",):
            if abs(e.dxf.start.z) > 1e-6 or abs(e.dxf.end.z) > 1e-6:
                st["nonzero_z"] += 1

    units = {0: "không xác định", 1: "inch", 4: "mm", 5: "cm", 6: "m"}.get(
        doc.header.get("$INSUNITS", 0), str(doc.header.get("$INSUNITS")))
    ext = bbox.extents(msp, fast=True)

    print(f"File: {args.dxf}")
    print(f"Phiên bản DXF: {doc.dxfversion} | Đơn vị ($INSUNITS): {units}")
    print(f"Số layer có đối tượng: {len(stats)} | Tổng đối tượng: "
          f"{sum(sum(s['types'].values()) for s in stats.values())}")
    if ext.has_data:
        w, h = ext.size.x, ext.size.y
        print(f"Extents: X {ext.extmin.x:.2f} → {ext.extmax.x:.2f} | "
              f"Y {ext.extmin.y:.2f} → {ext.extmax.y:.2f} | "
              f"Z {ext.extmin.z:.2f} → {ext.extmax.z:.2f}")
        print(f"Kích thước bao: {w:.1f} × {h:.1f} (≈ {w * h / 10000:.1f} ha nếu đơn vị m)")
        if max(abs(ext.extmin.x), abs(ext.extmin.y)) > 100000:
            print(f"⚠ Tọa độ lớn (có thể VN-2000). Đề xuất dịch gốc về "
                  f"({math.floor(ext.extmin.x)}, {math.floor(ext.extmin.y)}) "
                  "khi đưa sang SketchUp/Lumion/Blender; ghi lại vector dịch.")
    print()

    header = ["Layer", "Đối tượng", "PL kín", "PL hở", "DT vùng kín (m²)",
              "Z≠0", "Chi tiết loại"]
    rows = []
    for layer in sorted(stats):
        st = stats[layer]
        total = sum(st["types"].values())
        detail = ", ".join(f"{k}:{v}" for k, v in sorted(st["types"].items()))
        rows.append([layer, total, st["closed"], st["open"], round(st["area"], 1),
                     st["nonzero_z"], detail])

    widths = [max(len(str(r[i])) for r in rows + [header]) for i in range(6)]
    print("  ".join(str(header[i]).ljust(widths[i]) for i in range(6)) + "  " + header[6])
    for r in rows:
        print("  ".join(str(r[i]).ljust(widths[i]) for i in range(6)) + "  " + r[6])

    warn_open = [r[0] for r in rows if r[3] > 0 and r[2] == 0]
    if warn_open:
        print("\n⚠ Layer chỉ có polyline HỞ (cần PEDIT Join / BOUNDARY trước khi tạo mặt):")
        print("   " + ", ".join(warn_open))

    if args.csv:
        with open(args.csv, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(header)
            w.writerows(rows)
        print(f"\nĐã xuất CSV: {args.csv}")


if __name__ == "__main__":
    main()
