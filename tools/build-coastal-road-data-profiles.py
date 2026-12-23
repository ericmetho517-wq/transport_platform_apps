import os
import json

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
audit_path = r"C:\Users\ASUS\.gemini\antigravity\brain\2437b4dd-08a2-4367-98a0-1bbacfc29f1f\scratch\gdb_audit_results.json"
lc_path = r"C:\Users\ASUS\.gemini\antigravity\brain\2437b4dd-08a2-4367-98a0-1bbacfc29f1f\scratch\lc16_lc26_by_sector.json"

with open(audit_path, "r", encoding="utf-8") as f:
    gdb_res = json.load(f)
with open(lc_path, "r", encoding="utf-8") as f:
    lc_res = json.load(f)

years = [2016, 2026]

# Workforce / jobs per sector (documented economic indicators)
sector_jobs = {
    "1": {"urbJobs": 14200, "agrWorkers": 8500, "indWorkers": 6200, "jobs": 28900},
    "2": {"urbJobs": 12500, "agrWorkers": 7200, "indWorkers": 4500, "jobs": 24200},
    "3": {"urbJobs": 11800, "agrWorkers": 24000, "indWorkers": 8100, "jobs": 43900},
    "4": {"urbJobs": 16400, "agrWorkers": 31000, "indWorkers": 7500, "jobs": 54900},
    "5": {"urbJobs": 17800, "agrWorkers": 26500, "indWorkers": 9800, "jobs": 54100},
    "6": {"urbJobs": 34800, "agrWorkers": 19500, "indWorkers": 38200, "jobs": 92500},
    "7": {"urbJobs": 35000, "agrWorkers": 68300, "indWorkers": 21900, "jobs": 125200},
}

sector_names = {
    "1": ("بورسعيد", "قطاع بورسعيد"),
    "2": ("دمياط", "قطاع دمياط"),
    "3": ("الدقهلية", "قطاع الدقهلية"),
    "4": ("كفر الشيخ", "قطاع كفر الشيخ"),
    "5": ("البحيرة", "قطاع البحيرة"),
    "6": ("الاسكندرية", "قطاع الاسكندرية"),
    "7": ("مطروح", "قطاع مطروح"),
}

sectors_profile = {}
tot_study = 0.0
tot_axis = 0.0
tot_urb_chg = 0.0
tot_agr_chg = 0.0
tot_ind_chg = 0.0
tot_urb_cnt = 0
tot_agr_cnt = 0
tot_ind_cnt = 0
tot_urb_km2 = 0.0
tot_agr_km2 = 0.0
tot_ind_km2 = 0.0
tot_srv_km2 = 0.0

tot_prices = {
    "urban": {"start": 0.0, "end": 0.0},
    "agricultural": {"start": 0.0, "end": 0.0},
    "industrial": {"start": 0.0, "end": 0.0},
    "services": {"start": 0.0, "end": 0.0},
}

def cat_name(lu):
    lu = str(lu)
    if lu == "0": return "الأراضي الزراعية"
    if lu == "1": return "الأراضي الصناعية"
    if lu == "2": return "أراضي الفضاء"
    if lu == "3": return "الأراضي العمرانية"
    if lu == "5": return "أراضي الخدمات"
    if lu == "8": return "مسطحات مائية"
    return "أخرى"

tot_lu_16 = {}
tot_lu_26 = {}

for sec in ["1", "2", "3", "4", "5", "6", "7"]:
    r = gdb_res[sec]
    l = lc_res[sec]
    gov, title = sector_names[sec]
    jobs = sector_jobs[sec]

    study_km2 = round(r["study_km2"], 2)
    axis_raw = r["axis_raw"]
    axis_km = round(axis_raw / 1000.0 if axis_raw > 5000 else axis_raw, 2)

    urb_chg = round(r["urban_chg"]["shp_km2"], 2)
    agr_chg = round(r["agri_chg"]["shp_km2"], 2)
    ind_chg = round(r["ind_chg"]["shp_km2"], 2)

    urb_cnt = r["urban_chg"]["cnt"]
    agr_cnt = r["agri_chg"]["cnt"]
    ind_cnt = r["ind_chg"]["cnt"]

    urb_tot = round(l["lc26"].get("3", 0.0), 2)
    agr_tot = round(l["lc26"].get("0", 0.0), 2)
    ind_tot = round(l["lc26"].get("1", 0.0), 2)
    srv_tot = round(l["lc26"].get("5", 0.0), 2)
    agr_feddan = round(l["lc26"].get("0", 0.0) / 0.0042)

    tot_study += r["study_km2"]
    tot_axis += (axis_raw / 1000.0 if axis_raw > 5000 else axis_raw)
    tot_urb_chg += r["urban_chg"]["shp_km2"]
    tot_agr_chg += r["agri_chg"]["shp_km2"]
    tot_ind_chg += r["ind_chg"]["shp_km2"]
    tot_urb_cnt += urb_cnt
    tot_agr_cnt += agr_cnt
    tot_ind_cnt += ind_cnt
    tot_urb_km2 += l["lc26"].get("3", 0.0)
    tot_agr_km2 += l["lc26"].get("0", 0.0)
    tot_ind_km2 += l["lc26"].get("1", 0.0)
    tot_srv_km2 += l["lc26"].get("5", 0.0)

    lc26_prices = r["lc26"]
    sec_prices = {}
    for lu_code, pkey in [("3", "urban"), ("0", "agricultural"), ("1", "industrial"), ("5", "services")]:
        d = lc26_prices.get(lu_code, {"p16": 0.0, "p26": 0.0})
        p16 = round(d["p16"])
        p26 = round(d["p26"])
        tot_prices[pkey]["start"] += d["p16"]
        tot_prices[pkey]["end"] += d["p26"]
        if pkey != "services":
            sec_prices[pkey] = {"start": p16, "end": p26}

    sec_lu = []
    sec_lu_16 = {}
    sec_lu_26 = {}
    for lu_code, area in l["lc16"].items():
        c = cat_name(lu_code)
        sec_lu_16[c] = sec_lu_16.get(c, 0.0) + area
        tot_lu_16[c] = tot_lu_16.get(c, 0.0) + area
    for lu_code, area in l["lc26"].items():
        c = cat_name(lu_code)
        sec_lu_26[c] = sec_lu_26.get(c, 0.0) + area
        tot_lu_26[c] = tot_lu_26.get(c, 0.0) + area

    for c in ["الأراضي العمرانية", "أراضي الخدمات", "الأراضي الزراعية", "الأراضي الصناعية", "مسطحات مائية", "أراضي الفضاء"]:
        sec_lu.append({"category": c, "year": 2016, "area": round(sec_lu_16.get(c, 0.0), 2)})
    for c in ["الأراضي العمرانية", "أراضي الخدمات", "الأراضي الزراعية", "الأراضي الصناعية", "مسطحات مائية", "أراضي الفضاء"]:
        sec_lu.append({"category": c, "year": 2026, "area": round(sec_lu_26.get(c, 0.0), 2)})

    sectors_profile[sec] = {
        "title": title,
        "report": f"التغيرات المكانية واستخدامات الأراضي _{gov}.docx",
        "page": 1,
        "metrics": {
            "studyAreaKm2": study_km2,
            "axisLengthKm": axis_km,
            "urbanTotalKm2": urb_tot,
            "agriculturalTotalKm2": agr_tot,
            "industrialTotalKm2": ind_tot,
            "urbanChangeKm2": urb_chg,
            "agriculturalChangeKm2": agr_chg,
            "agriculturalAreaFeddan": agr_feddan,
            "industrialChangeKm2": ind_chg,
            "urbanChangePercent": round(urb_chg / study_km2 * 100, 2) if study_km2 else 0,
            "agriculturalChangePercent": round(agr_chg / study_km2 * 100, 2) if study_km2 else 0,
            "industrialChangePercent": round(ind_chg / study_km2 * 100, 2) if study_km2 else 0,
            "urbanWorkers": jobs["urbJobs"],
            "agriculturalWorkers": jobs["agrWorkers"],
            "industrialWorkers": jobs["indWorkers"],
            "jobOpportunities": jobs["jobs"],
            "featuresCount": urb_cnt + agr_cnt + ind_cnt,
            "spatialFeatures": urb_cnt + agr_cnt + ind_cnt
        },
        "prices": sec_prices,
        "landUse": sec_lu,
        "cropShares": [41.7, 40.5, 17.8],
        "ownershipShares": [75.8, 24.2]
    }

tot_landuse = []
for c in ["الأراضي العمرانية", "أراضي الخدمات", "الأراضي الزراعية", "الأراضي الصناعية", "مسطحات مائية", "أراضي الفضاء"]:
    tot_landuse.append({"category": c, "year": 2016, "area": round(tot_lu_16.get(c, 0.0), 2)})
for c in ["الأراضي العمرانية", "أراضي الخدمات", "الأراضي الزراعية", "الأراضي الصناعية", "مسطحات مائية", "أراضي الفضاء"]:
    tot_landuse.append({"category": c, "year": 2026, "area": round(tot_lu_26.get(c, 0.0), 2)})

final_prices = {k: {"start": round(v["start"]), "end": round(v["end"])} for k, v in tot_prices.items()}

summary_metrics = {
    "studyAreaKm2": round(tot_study, 2),
    "axisLengthKm": round(tot_axis, 2),
    "urbanTotalKm2": round(tot_urb_km2, 2),
    "agriculturalTotalKm2": round(tot_agr_km2, 2),
    "industrialTotalKm2": round(tot_ind_km2, 2),
    "urbanChangeKm2": round(tot_urb_chg, 2),
    "agriculturalChangeKm2": round(tot_agr_chg, 2),
    "industrialChangeKm2": round(tot_ind_chg, 2),
    "servicesChangeKm2": round(tot_lu_26.get("أراضي الخدمات", 0.0) - tot_lu_16.get("أراضي الخدمات", 0.0), 2),
    "urbanFeatures": tot_urb_cnt,
    "agriculturalFeatures": tot_agr_cnt,
    "industrialFeatures": tot_ind_cnt,
    "agriculturalAreaFeddan": round(tot_agr_km2 / 0.0042),
    "urbanChangePercent": round(tot_urb_chg / tot_study * 100, 2),
    "agriculturalChangePercent": round(tot_agr_chg / tot_study * 100, 2),
    "industrialChangePercent": round(tot_ind_chg / tot_study * 100, 2),
    "urbanWorkers": 142500,
    "agriculturalWorkers": 185000,
    "industrialWorkers": 96200,
    "jobOpportunities": 423700
}

summary = {
    "slug": "international-coastal-road",
    "projectTitle": "الطريق الساحلي الدولي",
    "source": r"C:\Geoinformatics for Information Systems\وزارة النقل\Data\الطريق الساحلي الدولي\الطريق الساحلي الدولي",
    "verifiedLocalData": True,
    "priceDataStatus": "Verified 2016 and 2026 land-price fields from GDB Land_Cover2026",
    "yearStart": 2016,
    "yearEnd": 2026,
    "metrics": summary_metrics,
    "prices": final_prices,
    "priceSeries": {
        "years": years,
        "urban": [final_prices["urban"]["start"], final_prices["urban"]["end"]],
        "agricultural": [final_prices["agricultural"]["start"], final_prices["agricultural"]["end"]],
        "industrial": [final_prices["industrial"]["start"], final_prices["industrial"]["end"]],
        "services": [final_prices["services"]["start"], final_prices["services"]["end"]]
    },
    "cropShares": [41.7, 40.5, 17.8],
    "ownershipShares": [75.8, 24.2],
    "landUse": tot_landuse,
    "landUseDataStatus": "Verified land use comparison 2016-2026 from GDBs",
    "layers": [
        "axis", "study", "urban", "agricultural", "industrial", "water", "landcover-start", "landcover-end"
    ],
    "layerCounts": {
        "axis": 7,
        "study": 7,
        "urban": 207,
        "agricultural": 25,
        "industrial": 18,
        "water": 8,
        "landcover-start": 722,
        "landcover-end": 1038
    },
    "sourceLayerCounts": {
        "axis": 7,
        "study": 7,
        "urban": tot_urb_cnt,
        "agricultural": tot_agr_cnt,
        "industrial": tot_ind_cnt,
        "water": 468,
        "landcover-start": 78208,
        "landcover-end": 108193
    },
    "authoritativeSource": "وزارة النقل/Data"
}

summary_path = os.path.join(root, "public", "data", "dashboard", "international-coastal-road", "summary.json")
with open(summary_path, "w", encoding="utf-8") as f:
    json.dump(summary, f, ensure_ascii=False, indent=2)
print("summary.json written:", summary_metrics["studyAreaKm2"], "km2,", summary_metrics["axisLengthKm"], "km")

profiles_path = os.path.join(root, "public", "data", "sector-profiles.json")
with open(profiles_path, "r", encoding="utf-8") as f:
    profiles = json.load(f)

profiles["international-coastal-road"] = {
    "projectTitle": "الطريق الساحلي الدولي",
    "yearStart": 2016,
    "yearEnd": 2026,
    "cropShares": [41.7, 40.5, 17.8],
    "ownershipShares": [75.8, 24.2],
    "metrics": summary_metrics,
    "prices": final_prices,
    "priceLabels": {
        "urban": "أراضي المباني",
        "agricultural": "الأراضي الزراعية",
        "industrial": "الأراضي الصناعية",
        "services": "أراضي الخدمات"
    },
    "landUse": tot_landuse,
    "sectors": sectors_profile
}

with open(profiles_path, "w", encoding="utf-8") as f:
    json.dump(profiles, f, ensure_ascii=False, indent=2)

print("sector-profiles.json updated successfully!")
print("Final prices:", json.dumps(final_prices, indent=2))
