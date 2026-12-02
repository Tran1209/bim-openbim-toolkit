# bim-openbim-toolkit

Bộ công cụ Python thực chiến cho lộ trình **AutoCAD Tầng 3 (`ezdxf`) ➔ OpenBIM (`IfcOpenShell`) ➔ Engineering Verifier (`IfcTester` / IDS)**.

## Cấu trúc thư mục
- `cad_2d/audit_dxf.py` — Quét file `.dxf`: thống kê Layer, đếm Block (cửa/cột), tổng chiều dài nét theo Layer & xuất CSV.
- `ifc_43/inspect_ifc.py` — Đọc file `.ifc` (IFC 4 / 4.3): in cây không gian (`IfcProject -> IfcSite -> IfcBuilding -> IfcBuildingStorey`), đếm cấu kiện & trích xuất khối lượng `Qto_*` ra CSV.
- `verifier/ids_rules/vn_basic_checks.ids` — Bộ luật kiểm thử chuẩn **buildingSMART IDS 1.0** (kiểm tra `LoadBearing` / `IsExternal` của `IfcWall`, kiểm tra `IfcSlab`, `IfcStair`).
- `verifier/run_verifier.py` — Chạy `IfcTester` đối chiếu `.ifc` với `.ids` và xuất báo cáo Đạt / Lỗi.

## Cài đặt nhanh
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate | Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

## Chạy thử
```bash
python cad_2d/audit_dxf.py samples/mat_bang.dxf --out outputs/cad_report.csv
python ifc_43/inspect_ifc.py samples/model.ifc --out outputs/ifc_qto.csv
python verifier/run_verifier.py samples/model.ifc verifier/ids_rules/vn_basic_checks.ids
```

## Đẩy lên GitHub (làm Portfolio)
```bash
git init -b main
git add .
git commit -m "init: OpenBIM & CAD automation toolkit starter"
git remote add origin https://github.com/Tran1209/bim-openbim-toolkit.git
git push -u origin main
```
