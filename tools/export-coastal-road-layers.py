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

output_dir = r"C:\Geoinformatics for Information Systems\وزارة النقل\transport_platform_78_apps_sector_verified (2)\transport_platform_78_apps_sector_verified\public\data\dashboard\international-coastal-road"
os.makedirs(output_dir, exist_ok=True)
tmp_dir = r"C:\Geoinformatics for Information Systems\وزارة النقل\transport_platform_78_apps_sector_verified (2)\transport_platform_78_apps_sector_verified\tmp\coastal_export"
os.makedirs(tmp_dir, exist_ok=True)

def export_layer(gdb_path, layer_name, out_file, simplify=None):
    cmd = [ogr2ogr, "-f", "GeoJSON", out_file, gdb_path, layer_name, "-t_srs", "EPSG:4326", "-lco", "COORDINATE_PRECISION=6"]
    if simplify:
        cmd.extend(["-simplify", str(simplify)])
    res = subprocess.run(cmd, capture_output=True, text=True, env=env)
    if res.returncode != 0:
        print(f"Error exporting {layer_name} from {gdb_path}: {res.stderr}")
        return None
    with open(out_file, "r", encoding="utf-8") as f:
        return json.load(f)

# 1. Study Area (Study_Area_Sector)
print("--- Exporting study.geojson ---")
study_features = []
for item in gdbs:
    tmp_path = os.path.join(tmp_dir, f"study_{item['name']}.geojson")
    data = export_layer(item["path"], "Study_Area_Sector", tmp_path, simplify=0.0001)
    if data and "features" in data:
        for feat in data["features"]:
            feat["properties"]["source_layer"] = "Study_Area"
            feat["properties"]["source_feature_count"] = 1
            feat["properties"]["اسم_القطاع"] = item["sector"]
            feat["properties"]["sector"] = item["sector"]
            feat["properties"]["المحافظة"] = item["gov"]
            study_features.append(feat)

study_collection = {"type": "FeatureCollection", "features": study_features}
with open(os.path.join(output_dir, "study.geojson"), "w", encoding="utf-8") as f:
    json.dump(study_collection, f, ensure_ascii=False)
print(f"study.geojson saved: {len(study_features)} features")

# 2. Axis Road (Axis_Road_Sector)
print("--- Exporting axis.geojson ---")
axis_features = []
for item in gdbs:
    tmp_path = os.path.join(tmp_dir, f"axis_{item['name']}.geojson")
    data = export_layer(item["path"], "Axis_Road_Sector", tmp_path, simplify=0.0001)
    if data and "features" in data:
        for feat in data["features"]:
            feat["properties"]["source_layer"] = "Axis_Road"
            feat["properties"]["source_feature_count"] = 1
            feat["properties"]["اسم_القطاع"] = item["sector"]
            feat["properties"]["sector"] = item["sector"]
            feat["properties"]["المحافظة"] = item["gov"]
            axis_features.append(feat)

axis_collection = {"type": "FeatureCollection", "features": axis_features}
with open(os.path.join(output_dir, "axis.geojson"), "w", encoding="utf-8") as f:
    json.dump(axis_collection, f, ensure_ascii=False)
print(f"axis.geojson saved: {len(axis_features)} features")

# Helper for thematic layers: Urban, Agricultural, Industrial, Water
def process_thematic(layer_name, out_filename, simplify_val=0.0002):
    print(f"--- Exporting {out_filename} ({layer_name}) ---")
    all_features = []
    for item in gdbs:
        tmp_path = os.path.join(tmp_dir, f"{layer_name}_{item['name']}.geojson")
        data = export_layer(item["path"], layer_name, tmp_path, simplify=simplify_val)
        if data and "features" in data:
            for feat in data["features"]:
                feat["properties"]["source_layer"] = layer_name
                feat["properties"]["source_feature_count"] = 1
                feat["properties"]["اسم_القطاع"] = item["sector"]
                feat["properties"]["sector"] = item["sector"]
                feat["properties"]["المحافظة"] = item["gov"]
                all_features.append(feat)
    
    # If features are very numerous (like > 2000), group polygons by sector & landuse to keep map fast
    if len(all_features) > 1500:
        print(f"  Grouping {len(all_features)} features for performance...")
        grouped = {}
        for feat in all_features:
            geom = feat.get("geometry")
            if not geom: continue
            sec = feat["properties"].get("sector", "1")
            lu = feat["properties"].get("نمط_العمران") or feat["properties"].get("وصف_الاستخدام") or feat["properties"].get("نوع_ملكية_الأرض") or "عمران"
            chg = feat["properties"].get("حالة_التغير", "متغير")
            key = f"{sec}|{lu}|{chg}"
            if key not in grouped:
                grouped[key] = {
                    "sector": sec,
                    "landuse": lu,
                    "change": chg,
                    "polys": [],
                    "count": 0,
                    "area": 0.0,
                    "gov": feat["properties"].get("المحافظة")
                }
            g = grouped[key]
            g["count"] += 1
            area_val = feat["properties"].get("مساحة_التغير_كم2") or feat["properties"].get("المساحة_كم2") or 0.0
            g["area"] += float(area_val) if area_val else 0.0
            if geom["type"] == "Polygon":
                g["polys"].append(geom["coordinates"])
            elif geom["type"] == "MultiPolygon":
                g["polys"].extend(geom["coordinates"])
        
        final_features = []
        for g in grouped.values():
            final_features.append({
                "type": "Feature",
                "properties": {
                    "source_layer": layer_name,
                    "source_feature_count": g["count"],
                    "sector": g["sector"],
                    "اسم_القطاع": g["sector"],
                    "المحافظة": g["gov"],
                    "نمط_العمران": g["landuse"],
                    "وصف_الاستخدام": g["landuse"],
                    "مساحة_التغير_كم2": round(g["area"], 6),
                    "حالة_التغير": g["change"]
                },
                "geometry": {
                    "type": "MultiPolygon",
                    "coordinates": g["polys"]
                }
            })
        collection = {"type": "FeatureCollection", "features": final_features}
        print(f"  Aggregated into {len(final_features)} grouped features")
    else:
        collection = {"type": "FeatureCollection", "features": all_features}
        print(f"  Retained {len(all_features)} individual features")
        
    with open(os.path.join(output_dir, out_filename), "w", encoding="utf-8") as f:
        json.dump(collection, f, ensure_ascii=False)
    print(f"{out_filename} saved successfully.")

process_thematic("Urban_Changes", "urban.geojson", simplify_val=0.0002)
process_thematic("Agricultural_Changes", "agricultural.geojson", simplify_val=0.0002)
process_thematic("Industrial_Changes", "industrial.geojson", simplify_val=0.0002)
process_thematic("Water_Changes", "water.geojson", simplify_val=0.0002)

# Helper for Land Cover Start (2016) and End (2026)
def process_landcover(layer_name, out_filename):
    print(f"--- Exporting {out_filename} ({layer_name}) ---")
    all_features = []
    for item in gdbs:
        tmp_path = os.path.join(tmp_dir, f"{layer_name}_{item['name']}.geojson")
        data = export_layer(item["path"], layer_name, tmp_path, simplify=0.00025)
        if data and "features" in data:
            for feat in data["features"]:
                feat["properties"]["sector"] = item["sector"]
                feat["properties"]["اسم_القطاع"] = item["sector"]
                feat["properties"]["المحافظة"] = item["gov"]
                all_features.append(feat)
    
    print(f"  Raw features count: {len(all_features)}. Grouping for symbology and map performance...")
    # Group by (landuse_code, landuse_label, sector, change_status)
    grouped = {}
    for feat in all_features:
        geom = feat.get("geometry")
        if not geom: continue
        props = feat.get("properties", {})
        code = props.get("استخدام_الأرض")
        label = props.get("وصف_الاستخدام") or str(code or "عام")
        sec = props.get("sector", "1")
        chg_status = props.get("حالة_التغير") or "لم يتغير"
        key = f"{code}|{label}|{sec}|{chg_status}"
        if key not in grouped:
            grouped[key] = {
                "code": code,
                "label": label,
                "sector": sec,
                "gov": props.get("المحافظة"),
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
            g["polys"].append(geom["coordinates"])
        elif geom["type"] == "MultiPolygon":
            g["polys"].extend(geom["coordinates"])
            
    final_features = []
    for g in grouped.values():
        chg_key = "changed" if "تغير" in str(g["change_status"]) and "لم" not in str(g["change_status"]) else "unchanged"
        final_features.append({
            "type": "Feature",
            "properties": {
                "landuse_code": g["code"],
                "landuse_value": g["code"],
                "landuse_label": g["label"],
                "source_feature_count": g["count"],
                "area_km2": round(g["area"], 6),
                "sector": g["sector"],
                "اسم_القطاع": g["sector"],
                "المحافظة": g["gov"],
                "change_status": g["change_status"],
                "change_status_key": chg_key
            },
            "geometry": {
                "type": "MultiPolygon",
                "coordinates": g["polys"]
            }
        })
    print(f"  Aggregated into {len(final_features)} classified map features.")
    collection = {"type": "FeatureCollection", "features": final_features}
    with open(os.path.join(output_dir, out_filename), "w", encoding="utf-8") as f:
        json.dump(collection, f, ensure_ascii=False)
    print(f"{out_filename} saved successfully.")

process_landcover("Land_Cover2016", "landcover-start.geojson")
process_landcover("Land_Cover2026", "landcover-end.geojson")

print("ALL LAYERS SUCCESSFULLY EXPORTED!")
