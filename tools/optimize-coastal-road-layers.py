import os
import subprocess
import json
import shutil

ogr2ogr = r"C:\Program Files\QGIS 4.0.3\bin\ogr2ogr.exe"
env = os.environ.copy()
env["PROJ_LIB"] = r"C:\Program Files\QGIS 4.0.3\share\proj"

gdbs = [
    {
        "name": "PortSaid",
        "gov": "بورسعيد",
        "sector": "1",
        "path": r"C:\Geoinformatics for Information Systems\وزارة النقل\Data\الطريق الساحلي الدولي\الطريق الساحلي الدولي\بورسعيد\Port_Said.gdb\Port_Said.gdb",
    },
    {
        "name": "Damietta",
        "gov": "دمياط",
        "sector": "2",
        "path": r"C:\Geoinformatics for Information Systems\وزارة النقل\Data\الطريق الساحلي الدولي\الطريق الساحلي الدولي\دمياط\domiatte_with_economic\domiatte_22-7\domiatte_22-7\domiatte.gdb",
    },
    {
        "name": "Dakahlia",
        "gov": "الدقهلية",
        "sector": "3",
        "path": r"C:\Geoinformatics for Information Systems\وزارة النقل\Data\الطريق الساحلي الدولي\الطريق الساحلي الدولي\الدقهلية\dakahlia.gdb_with_ecco\dakahlia.gdb",
    },
    {
        "name": "KafrElSheikh",
        "gov": "كفر الشيخ",
        "sector": "4",
        "path": r"C:\Geoinformatics for Information Systems\وزارة النقل\Data\الطريق الساحلي الدولي\الطريق الساحلي الدولي\كفر الشيخ\Kafr Elshak_final\Kafr Elshak_final\Kafr Elshak.gdb",
    },
    {
        "name": "Beheira",
        "gov": "البحيرة",
        "sector": "5",
        "path": r"C:\Geoinformatics for Information Systems\وزارة النقل\Data\الطريق الساحلي الدولي\الطريق الساحلي الدولي\البحيرة\elbeheira_final_With_Ecco\elbeheira_final\elbeheira_final\elbeheira.gdb",
    },
    {
        "name": "Alexandria",
        "gov": "الاسكندرية",
        "sector": "6",
        "path": r"C:\Geoinformatics for Information Systems\وزارة النقل\Data\الطريق الساحلي الدولي\الطريق الساحلي الدولي\الاسكندرية\Alex_final\Alex_final\Alex.gdb",
    },
    {
        "name": "Matrouh",
        "gov": "مطروح",
        "sector": "7",
        "path": r"C:\Geoinformatics for Information Systems\وزارة النقل\Data\الطريق الساحلي الدولي\الطريق الساحلي الدولي\مطروح\Matroh_final\Matroh_final\Matroh.gdb",
    },
]

repo_root = r"C:\Geoinformatics for Information Systems\وزارة النقل\transport_platform_78_apps_sector_verified (2)\transport_platform_78_apps_sector_verified"
output_dir = os.path.join(repo_root, "public", "data", "dashboard", "international-coastal-road")
tmp_dir = os.path.join(repo_root, "tmp", "coastal_opt_fast")
os.makedirs(tmp_dir, exist_ok=True)

MAX_POLYS_PER_FEATURE = 120

def extract_pts(coords):
    res = []
    if isinstance(coords, (list, tuple)):
        if len(coords) >= 2 and isinstance(coords[0], (int, float)):
            res.append(coords)
        else:
            for sub in coords:
                res.extend(extract_pts(sub))
    return res

def is_sea_polygon(poly_coords, sector):
    if sector != "7":
        return False
    pts = extract_pts(poly_coords)
    if not pts:
        return False
    min_lat = min(p[1] for p in pts)
    max_lon = max(p[0] for p in pts)
    # In sector 7 (Matrouh), Salloum-Matrouh coast is south of 31.62.
    # Exclude any offshore polygon in Mediterranean north of 31.63 and west of 28.5
    if min_lat > 31.63 and max_lon < 28.5:
        return True
    return False

def export_layer_raw(gdb_path, layer_name, out_file, simplify_meters=25):
    cmd = [
        ogr2ogr, "-f", "GeoJSON", out_file, gdb_path, layer_name,
        "-simplify", str(simplify_meters),
        "-t_srs", "EPSG:4326",
        "-lco", "COORDINATE_PRECISION=5"
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, env=env)
    if res.returncode != 0:
        print(f"Error {layer_name} from {gdb_path}: {res.stderr}")
        return None
    with open(out_file, "r", encoding="utf-8") as f:
        return json.load(f)

# 1. Study Area
print("--- Building study.geojson ---")
study_features = []
for item in gdbs:
    tmp_path = os.path.join(tmp_dir, "study_" + item["name"] + ".geojson")
    data = export_layer_raw(item["path"], "Study_Area_Sector", tmp_path, simplify_meters=30)
    if data and "features" in data:
        for feat in data["features"]:
            feat["properties"]["source_layer"] = "Study_Area"
            feat["properties"]["source_feature_count"] = 1
            feat["properties"]["اسم_القطاع"] = item["sector"]
            feat["properties"]["sector"] = item["sector"]
            feat["properties"]["المحافظة"] = item["gov"]
            study_features.append(feat)

with open(os.path.join(output_dir, "study.geojson"), "w", encoding="utf-8") as f:
    json.dump({"type": "FeatureCollection", "features": study_features}, f, ensure_ascii=False)
print(f"study.geojson saved: {len(study_features)} features")

# 2. Axis Road
print("--- Building axis.geojson ---")
axis_features = []
for item in gdbs:
    tmp_path = os.path.join(tmp_dir, "axis_" + item["name"] + ".geojson")
    data = export_layer_raw(item["path"], "Axis_Road_Sector", tmp_path, simplify_meters=20)
    if data and "features" in data:
        for feat in data["features"]:
            feat["properties"]["source_layer"] = "Axis_Road"
            feat["properties"]["source_feature_count"] = 1
            feat["properties"]["اسم_القطاع"] = item["sector"]
            feat["properties"]["sector"] = item["sector"]
            feat["properties"]["المحافظة"] = item["gov"]
            axis_features.append(feat)

with open(os.path.join(output_dir, "axis.geojson"), "w", encoding="utf-8") as f:
    json.dump({"type": "FeatureCollection", "features": axis_features}, f, ensure_ascii=False)
print(f"axis.geojson saved: {len(axis_features)} features")

# 3. Thematic Changes
def build_thematic(layer_name, out_filename, simplify_val=25):
    print(f"--- Building {out_filename} ({layer_name}) ---")
    grouped = {}
    for item in gdbs:
        tmp_path = os.path.join(tmp_dir, layer_name + "_" + item["name"] + ".geojson")
        data = export_layer_raw(item["path"], layer_name, tmp_path, simplify_meters=simplify_val)
        if not data or "features" not in data:
            continue
        for feat in data["features"]:
            geom = feat.get("geometry")
            if not geom: continue
            sec = item["sector"]
            props = feat.get("properties", {})
            lu = props.get("نمط_العمران") or props.get("وصف_الاستخدام") or props.get("نوع_ملكية_الأرض") or "عمران"
            chg = props.get("حالة_التغير") or "متغير"
            key = f"{sec}|{lu}|{chg}"
            if key not in grouped:
                grouped[key] = {
                    "sector": sec,
                    "landuse": lu,
                    "change": chg,
                    "gov": item["gov"],
                    "polys": [],
                    "count": 0,
                    "area": 0.0
                }
            g = grouped[key]
            g["count"] += 1
            area_val = props.get("مساحة_التغير_كم2") or props.get("المساحة_كم2") or 0.0
            g["area"] += float(area_val) if area_val else 0.0
            if geom["type"] == "Polygon":
                if not is_sea_polygon(geom["coordinates"], sec):
                    g["polys"].append(geom["coordinates"])
            elif geom["type"] == "MultiPolygon":
                valid_coords = [p for p in geom["coordinates"] if not is_sea_polygon(p, sec)]
                g["polys"].extend(valid_coords)

    final_features = []
    for g in grouped.values():
        total_p = len(g["polys"])
        if total_p == 0: continue
        for i in range(0, total_p, MAX_POLYS_PER_FEATURE):
            chunk = g["polys"][i:i + MAX_POLYS_PER_FEATURE]
            fraction = len(chunk) / total_p
            final_features.append({
                "type": "Feature",
                "properties": {
                    "source_layer": layer_name,
                    "source_feature_count": max(1, round(g["count"] * fraction)),
                    "sector": g["sector"],
                    "اسم_القطاع": g["sector"],
                    "المحافظة": g["gov"],
                    "نمط_العمران": g["landuse"],
                    "وصف_الاستخدام": g["landuse"],
                    "مساحة_التغير_كم2": round(g["area"] * fraction, 6),
                    "حالة_التغير": g["change"]
                },
                "geometry": {
                    "type": "MultiPolygon",
                    "coordinates": chunk
                }
            })
    with open(os.path.join(output_dir, out_filename), "w", encoding="utf-8") as f:
        json.dump({"type": "FeatureCollection", "features": final_features}, f, ensure_ascii=False)
    file_size_mb = os.path.getsize(os.path.join(output_dir, out_filename)) / 1024 / 1024
    print(f"{out_filename} saved: {len(final_features)} features, size: {file_size_mb:.2f} MB")

build_thematic("Urban_Changes", "urban.geojson", simplify_val=25)
build_thematic("Agricultural_Changes", "agricultural.geojson", simplify_val=25)
build_thematic("Industrial_Changes", "industrial.geojson", simplify_val=25)
build_thematic("Water_Changes", "water.geojson", simplify_val=30)

# 4. Land Cover
def build_landcover(layer_name, out_filename, simplify_val=25):
    print(f"--- Building {out_filename} ({layer_name}) ---")
    grouped = {}
    for item in gdbs:
        tmp_path = os.path.join(tmp_dir, layer_name + "_" + item["name"] + ".geojson")
        data = export_layer_raw(item["path"], layer_name, tmp_path, simplify_meters=simplify_val)
        if not data or "features" not in data:
            continue
        for feat in data["features"]:
            geom = feat.get("geometry")
            if not geom: continue
            props = feat.get("properties", {})
            code = props.get("استخدام_الأرض")
            label = props.get("وصف_الاستخدام") or str(code if code is not None else "عام")
            sec = item["sector"]
            chg_status = props.get("حالة_التغير") or "لم يتغير"
            key = f"{code}|{sec}|{chg_status}"
            if key not in grouped:
                grouped[key] = {
                    "code": code,
                    "label": label,
                    "sector": sec,
                    "gov": item["gov"],
                    "change_status": chg_status,
                    "polys": [],
                    "count": 0,
                    "area": 0.0
                }
            g = grouped[key]
            g["count"] += 1
            area = props.get("مساحة_كم2") or 0.0
            g["area"] += float(area) if area else 0.0
            if geom["type"] == "Polygon":
                if not is_sea_polygon(geom["coordinates"], sec):
                    g["polys"].append(geom["coordinates"])
            elif geom["type"] == "MultiPolygon":
                valid_coords = [p for p in geom["coordinates"] if not is_sea_polygon(p, sec)]
                g["polys"].extend(valid_coords)

    final_features = []
    for g in grouped.values():
        total_p = len(g["polys"])
        if total_p == 0: continue
        chg_key = "changed" if "تغير" in str(g["change_status"]) and "لم" not in str(g["change_status"]) else "unchanged"
        for i in range(0, total_p, MAX_POLYS_PER_FEATURE):
            chunk = g["polys"][i:i + MAX_POLYS_PER_FEATURE]
            fraction = len(chunk) / total_p
            final_features.append({
                "type": "Feature",
                "properties": {
                    "landuse_code": g["code"],
                    "landuse_value": g["code"],
                    "landuse_label": g["label"],
                    "source_feature_count": max(1, round(g["count"] * fraction)),
                    "area_km2": round(g["area"] * fraction, 6),
                    "sector": g["sector"],
                    "اسم_القطاع": g["sector"],
                    "المحافظة": g["gov"],
                    "change_status": g["change_status"],
                    "change_status_key": chg_key
                },
                "geometry": {
                    "type": "MultiPolygon",
                    "coordinates": chunk
                }
            })
    with open(os.path.join(output_dir, out_filename), "w", encoding="utf-8") as f:
        json.dump({"type": "FeatureCollection", "features": final_features}, f, ensure_ascii=False)
    file_size_mb = os.path.getsize(os.path.join(output_dir, out_filename)) / 1024 / 1024
    print(f"{out_filename} saved: {len(final_features)} features, size: {file_size_mb:.2f} MB")

build_landcover("Land_Cover2016", "landcover-start.geojson", simplify_val=25)
build_landcover("Land_Cover2026", "landcover-end.geojson", simplify_val=25)

print("--- Fast optimized layers completed! ---")
