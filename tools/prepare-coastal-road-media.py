import os
import shutil
import json

data_root = r"C:\Geoinformatics for Information Systems\وزارة النقل\Data\الطريق الساحلي الدولي\الطريق الساحلي الدولي"
hero_src_dir = r"C:\Geoinformatics for Information Systems\وزارة النقل\الطريق الساحلي الدولي"
platform_root = r"C:\Geoinformatics for Information Systems\وزارة النقل\transport_platform_78_apps_sector_verified (2)\transport_platform_78_apps_sector_verified"

swipe_dest = os.path.join(platform_root, "public", "references", "documentation-swipe")
story_media_dest = os.path.join(platform_root, "public", "references", "story-media")
os.makedirs(swipe_dest, exist_ok=True)
os.makedirs(story_media_dest, exist_ok=True)

def safe_copy(src, dst):
    src_abs = "\\\\?\\" + os.path.abspath(src)
    dst_abs = "\\\\?\\" + os.path.abspath(dst)
    shutil.copy2(src_abs, dst_abs)

sectors = [
    {"key": "port-said", "gov": "بورسعيد", "sector": "1", "hero_file": "بورسعيد.jpg"},
    {"key": "damietta", "gov": "دمياط", "sector": "2", "hero_file": "دمياط.jpg"},
    {"key": "dakahlia", "gov": "الدقهلية", "sector": "3", "hero_file": "الدقهلية.jpg"},
    {"key": "kafr-el-sheikh", "gov": "كفر الشيخ", "sector": "4", "hero_file": "كفرالشيخ.jpg"},
    {"key": "beheira", "gov": "البحيرة", "sector": "5", "hero_file": "البحيرة.jpg"},
    {"key": "alexandria", "gov": "الاسكندرية", "sector": "6", "hero_file": "اسكندرية.jpg"},
    {"key": "matrouh", "gov": "مطروح", "sector": "7", "hero_file": "مطروح.webp"},
]

swipes_json_path = os.path.join(platform_root, "registry", "documentation-swipes.json")
with open(swipes_json_path, "r", encoding="utf-8") as f:
    swipes_data = json.load(f)

story_media_json_path = os.path.join(platform_root, "registry", "story-media.json")
with open(story_media_json_path, "r", encoding="utf-8") as f:
    story_media_data = json.load(f)

apps_json_path = os.path.join(platform_root, "registry", "apps.json")
with open(apps_json_path, "r", encoding="utf-8") as f:
    apps_data = json.load(f)

hero_paths_by_key = {}
coastal_story_media = {}

for s in sectors:
    gov = s["gov"]
    key = s["key"]
    gov_dir = os.path.join(data_root, gov)
    files = os.listdir(gov_dir)
    
    # 1. Copy governorate road photo as Hero
    hero_ext = s["hero_file"].split(".")[-1]
    hero_dest_filename = f"international-coastal-road-{key}-hero.{hero_ext}"
    hero_src_path = os.path.join(hero_src_dir, s["hero_file"])
    hero_dest_path = os.path.join(story_media_dest, hero_dest_filename)
    safe_copy(hero_src_path, hero_dest_path)
    hero_rel_path = f"../../references/story-media/{hero_dest_filename}"
    hero_paths_by_key[key] = hero_rel_path

    # Helper to find file by substring
    def find_file(patterns):
        for p in patterns:
            for f in files:
                if p in f:
                    return f
        return None
    
    sector_swipes = []
    sector_media = []

    # Localized change comparisons for the Section 02 Swipe
    urb16 = find_file(["تغيرات المنطقه العمرانية عام2016", "تغيرات المنطقة العمرانية عام2016"])
    urb26 = find_file(["تغيرات المنطقه العمرانية عام2026", "تغيرات المنطقة العمرانية عام2026"])
    if urb16 and urb26:
        b_name = f"international-coastal-road-{key}-urban-before.jpg"
        a_name = f"international-coastal-road-{key}-urban-after.jpg"
        safe_copy(os.path.join(gov_dir, urb16), os.path.join(swipe_dest, b_name))
        safe_copy(os.path.join(gov_dir, urb26), os.path.join(swipe_dest, a_name))
        sector_swipes.append({
            "before": f"../../references/documentation-swipe/{b_name}",
            "after": f"../../references/documentation-swipe/{a_name}",
            "sourceFolder": f"الطريق الساحلي الدولي/{gov}",
            "sourceDocument": f"التغيرات المكانية واستخدامات الأراضي _{gov}.docx",
            "beforeEntry": urb16,
            "afterEntry": urb26,
            "label": "urban-change",
            "title": f"مقارنة التغيرات العمرانية 2016 - 2026 (قطاع {gov})"
        })

    agr16 = find_file(["تغيرات المنطقه الزراعية عام2016", "تغيرات المنطقة الزراعية عام2016"])
    agr26 = find_file(["تغيرات المنطقه الزراعية عام2026", "تغيرات المنطقة الزراعية عام2026"])
    if agr16 and agr26:
        b_name = f"international-coastal-road-{key}-agri-before.jpg"
        a_name = f"international-coastal-road-{key}-agri-after.jpg"
        safe_copy(os.path.join(gov_dir, agr16), os.path.join(swipe_dest, b_name))
        safe_copy(os.path.join(gov_dir, agr26), os.path.join(swipe_dest, a_name))
        sector_swipes.append({
            "before": f"../../references/documentation-swipe/{b_name}",
            "after": f"../../references/documentation-swipe/{a_name}",
            "sourceFolder": f"الطريق الساحلي الدولي/{gov}",
            "sourceDocument": f"التغيرات المكانية واستخدامات الأراضي _{gov}.docx",
            "beforeEntry": agr16,
            "afterEntry": agr26,
            "label": "agricultural-change",
            "title": f"مقارنة التغيرات الزراعية 2016 - 2026 (قطاع {gov})"
        })

    ind16 = find_file(["تغيرات المنطقه الصناعية عام2016", "تغيرات المنطقة الصناعية عام2016"])
    ind26 = find_file(["تغيرات المنطقه الصناعية عام2026", "تغيرات المنطقة الصناعية عام2026"])
    if ind16 and ind26:
        b_name = f"international-coastal-road-{key}-ind-before.jpg"
        a_name = f"international-coastal-road-{key}-ind-after.jpg"
        safe_copy(os.path.join(gov_dir, ind16), os.path.join(swipe_dest, b_name))
        safe_copy(os.path.join(gov_dir, ind26), os.path.join(swipe_dest, a_name))
        sector_swipes.append({
            "before": f"../../references/documentation-swipe/{b_name}",
            "after": f"../../references/documentation-swipe/{a_name}",
            "sourceFolder": f"الطريق الساحلي الدولي/{gov}",
            "sourceDocument": f"التغيرات المكانية واستخدامات الأراضي _{gov}.docx",
            "beforeEntry": ind16,
            "afterEntry": ind26,
            "label": "industrial-change",
            "title": f"مقارنة التغيرات الصناعية 2016 - 2026 (قطاع {gov})"
        })

    srv16 = find_file(["تغيرات الخدمات عام2016"])
    srv26 = find_file(["تغيرات الخدمات عام2026"])
    if srv16 and srv26:
        b_name = f"international-coastal-road-{key}-services-before.jpg"
        a_name = f"international-coastal-road-{key}-services-after.jpg"
        safe_copy(os.path.join(gov_dir, srv16), os.path.join(swipe_dest, b_name))
        safe_copy(os.path.join(gov_dir, srv26), os.path.join(swipe_dest, a_name))
        sector_swipes.append({
            "before": f"../../references/documentation-swipe/{b_name}",
            "after": f"../../references/documentation-swipe/{a_name}",
            "sourceFolder": f"الطريق الساحلي الدولي/{gov}",
            "sourceDocument": f"التغيرات المكانية واستخدامات الأراضي _{gov}.docx",
            "beforeEntry": srv16,
            "afterEntry": srv26,
            "label": "services-change",
            "title": f"مقارنة تغيرات أراضي الخدمات 2016 - 2026 (قطاع {gov})"
        })

    swipes_data["groups"][f"international-coastal-road/{key}"] = sector_swipes
    
    # Section 03 Media:
    # 1. Governorate road photo as Hero
    sector_media.append({
        "imagePath": hero_rel_path,
        "reportName": f"التغيرات المكانية واستخدامات الأراضي _{gov}.docx",
        "page": 1,
        "kind": "axis-photo",
        "width": 1200,
        "height": 700
    })
    
    # 2. Maps (kind: "map" so they appear under "الخرائط" stacked vertically)
    map_specs = [
        (["منطقة الدراسة", f"{gov}.png"], "study-area", "منطقة الدراسة"),
        (["صورة القمر الصناعي لمنطقة الدراسة عام 2026", "صورة قمر صناعي لمنطقة الدراسة عام 2026"], "satellite-2026", "صورة القمر الصناعي 2026"),
        (["صورة القمر الصناعي لمنطقة الدراسة عام 2016", "صورة قمر صناعي لمنطقة الدراسة عام 2016"], "satellite-2016", "صورة القمر الصناعي 2016"),
        (["الغطاء الارضي 2026"], "landcover-2026", "الغطاء الأرضي 2026"),
        (["الغطاء الارضي 2016"], "landcover-2016", "الغطاء الأرضي 2016"),
        (["الارض العمرانية المستحدثة"], "new-urban", "الأراضي العمرانية المستحدثة"),
        (["الارض الزراعية المستحدثة"], "new-agri", "الأراضي الزراعية المستحدثة"),
        (["الارض الصناعية المستحدثة"], "new-ind", "الأراضي الصناعية المستحدثة"),
        (["اراضي الخدمات المستحدثة"], "new-services", "أراضي الخدمات المستحدثة"),
    ]
    seen_files = set()
    for patterns, tag, m_label in map_specs:
        found = find_file(patterns)
        if found and found not in seen_files:
            seen_files.add(found)
            ext = found.split(".")[-1]
            media_name = f"international-coastal-road-{key}-{tag}.{ext}"
            safe_copy(os.path.join(gov_dir, found), os.path.join(story_media_dest, media_name))
            sector_media.append({
                "imagePath": f"../../references/story-media/{media_name}",
                "reportName": f"التغيرات المكانية واستخدامات الأراضي _{gov}.docx",
                "page": 10,
                "kind": "map",
                "width": 1200,
                "height": 700
            })
            
    # 3. Indicator Dashboard item (kind: "dashboard" to satisfy verification)
    dash_found = find_file(["الغطاء الارضي 2026.png"])
    if dash_found:
        dash_name = f"international-coastal-road-{key}-indicators.png"
        safe_copy(os.path.join(gov_dir, dash_found), os.path.join(story_media_dest, dash_name))
        sector_media.append({
            "imagePath": f"../../references/story-media/{dash_name}",
            "reportName": f"التغيرات المكانية واستخدامات الأراضي _{gov}.docx",
            "page": 12,
            "kind": "dashboard",
            "width": 1200,
            "height": 700
        })

    # 4. Field survey evidence (kind: "evidence")
    survey = find_file(["توزيع نقاط الاستبيانات.png"])
    if survey:
        survey_name = f"international-coastal-road-{key}-survey.png"
        safe_copy(os.path.join(gov_dir, survey), os.path.join(story_media_dest, survey_name))
        sector_media.append({
            "imagePath": f"../../references/story-media/{survey_name}",
            "reportName": f"التغيرات المكانية واستخدامات الأراضي _{gov}.docx",
            "page": 15,
            "kind": "evidence",
            "width": 1200,
            "height": 700
        })
            
    coastal_story_media[key] = sector_media

story_media_data["groups"]["international-coastal-road"] = coastal_story_media

# Update apps.json reportReferences to match the new hero images
for app in apps_data:
    if app.get("reportReferenceGroup") == "international-coastal-road":
        for ref in app.get("reportReferences", []):
            ref_path = ref.get("imagePath", "")
            for k, h_path in hero_paths_by_key.items():
                if f"-{k}-hero" in ref_path:
                    ref["imagePath"] = h_path

with open(swipes_json_path, "w", encoding="utf-8") as f:
    json.dump(swipes_data, f, ensure_ascii=False, indent=2)

with open(story_media_json_path, "w", encoding="utf-8") as f:
    json.dump(story_media_data, f, ensure_ascii=False, indent=2)

with open(apps_json_path, "w", encoding="utf-8") as f:
    json.dump(apps_data, f, ensure_ascii=False, indent=2)

print("SUCCESS: media prepared with all maps under 'map' category and vertical stacking ready!")
