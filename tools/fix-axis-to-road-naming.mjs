// Renames every user-facing occurrence of "محور" to "طريق" in application
// titles, categories and axis labels (and the matching English "Axis" labels),
// while leaving narrative report captions that quote the study documents alone.
import { readFileSync, writeFileSync, readdirSync } from "node:fs";
import { join } from "node:path";

const projectTitleFiles = [];
for (const entry of readdirSync("projects")) {
  for (const candidate of [`projects/${entry}/src/app.config.json`, `projects/${entry}/config/app.json`]) {
    try { readFileSync(candidate); projectTitleFiles.push({ file: candidate, mode: "title-fields" }); } catch { /* file does not exist */ }
  }
}

const targets = [
  ...projectTitleFiles,
  { file: "public/data/dashboard/ismailia/summary.json", mode: "title-fields" },
  { file: "registry/apps.json", mode: "title-fields" },
  {
    file: "src/main.ts", mode: "replacements", replacements: [
      ["محور القاهرة–الإسماعيلية", "طريق القاهرة–الإسماعيلية"],
      ["محور الصعيد الغربي", "طريق الصعيد الغربي"],
      ["محور كلابشة", "طريق كلابشة"],
      ["محور قوص", "طريق قوص"],
      ["محور الضبعة", "طريق الضبعة"],
      ['"Cairo–Ismailia Axis"', '"Cairo–Ismailia Road"'],
      ['"Western Upper Egypt"', '"Western Upper Egypt Road"'],
      ['"Kalabsha Axis"', '"Kalabsha Road"'],
      ['"Qus Axis"', '"Qus Road"'],
      ['"El Dabaa Axis"', '"El Dabaa Road"'],
    ]
  },
  {
    file: "shared/app-titles.ts", mode: "replacements", replacements: [
      ['"Dabaa axis": "محور الضبعة"', '"Dabaa axis": "طريق الضبعة"],
      ["\"Development of the lands surrounding the Dabaa axis\": \"تطور الأراضي المحيطة بمحور الضبعة\"", "\"Development of the lands surrounding the Dabaa axis\": \"تطور الأراضي المحيطة بطريق الضبعة\"],
      ["\"Land Price Indicators Dashboard – El Dabaa Axis\": \"لوحة مؤشرات أسعار الأراضي – محور الضبعة\"", "\"Land Price Indicators Dashboard – El Dabaa Axis\": \"لوحة مؤشرات أسعار الأراضي – طريق الضبعة\"],
      ["\"Agricultural and Urban Land Indicators – El Dabaa Axis\": \"لوحة مؤشرات الأراضي الزراعية والعمرانية – محور الضبعة\"", "\"Agricultural and Urban Land Indicators – El Dabaa Axis\": \"لوحة مؤشرات الأراضي الزراعية والعمرانية – طريق الضبعة\"],
      ["\"محور الصعيد الغربي (الجيزة / ابوسمبل)\": \"Western Upper Egypt Axis (Giza / Abu Simbel)\"", "\"طريق الصعيد الغربي (الجيزة / ابوسمبل)\": \"Western Upper Egypt Road (Giza / Abu Simbel)\""],
      ["\"تطور الاراضي المحيطة بمحور كلابشة\": \"Land Development Around Kalabsha Axis\"", "\"تطور الاراضي المحيطة بطريق كلابشة\": \"Land Development Around Kalabsha Road\"],
      ["\"منطقة دراسة محور كلابشة\": \"Kalabsha Axis Study Area\"", "\"منطقة دراسة طريق كلابشة\": \"Kalabsha Road Study Area\"],
      ["\"منطقة الدراسة محور قنا\": \"Qena Axis Study Area\"", "\"منطقة الدراسة طريق قنا\": \"Qena Road Study Area\"],
      ["\"تطور الاراضي المحيطة بمحور قوص\": \"Land Development Around Qus Axis\"", "\"تطور الاراضي المحيطة بطريق قوص\": \"Land Development Around Qus Road\"],
      ["\"تطبيق منطقة الدراسة محور قوص\": \"Qus Axis Study Area Application\"", "\"تطبيق منطقة الدراسة طريق قوص\": \"Qus Road Study Area Application\"],
      ['"محور قوص": "Qus Axis"', '"طريق قوص": "Qus Road"],
      ['"لوحة مؤشرات الأراضي العمرانية – الإسماعيلية"', '"لوحة مؤشرات الأراضي العمرانية – الإسماعيلية"'],
      ["\"القصة المكانية التفاعلية – محور القاهرة–الإسماعيلية\": \"Interactive Geographic Story – Cairo–Ismailia Axis\"", "\"القصة المكانية التفاعلية – طريق القاهرة–الإسماعيلية\": \"Interactive Geographic Story – Cairo–Ismailia Road\"],
      ["/[A-Za-z]/.test(app.category) ? \"تطبيقات محور الضبعة\"", "/[A-Za-z]/.test(app.category) ? \"تطبيقات طريق الضبعة\"],
      ] },
  {
    file: "shared/localization.ts", mode: "replacements", replacements: [
      ["محور كلابشة", "طريق كلابشة"],
      ["محور قنا", "طريق قنا"],
      ["محور قوص", "طريق قوص"],
      ["محور الضبعة", "طريق الضبعة"],
      ["محور الصعيد الغربي", "طريق الصعيد الغربي"],
      ["محور القاهرة", "طريق القاهرة"],
      ["محور الطريق", "مسار الطريق"],
      ["[\"محور الطريق\", \"Road alignment\"]", "[\"مسار الطريق\", \"Road alignment\"]"],
      ["\"Western Upper Egypt Axis applications\"", "\"Western Upper Egypt Road applications\"],
      ["\"المحاور\", \"Axes\"", "\"المحاور\", \"Axes\"],
      ["\"المحور\", \"Axis\"", "\"المحور\", \"Axis\"],
      ] },
  {
    file: "shared/interactive-dashboard.ts", mode: "replacements", replacements: [
      ["طول محور الدراسة (كم)", "طول الطريق (كم)"],
      ["طول محور الدراسة", "طول الطريق"],
    ]
  },
  {
    file: "shared/project-runtime.ts", mode: "replacements", replacements: [
      ["طول محور الدراسة (كم)", "طول الطريق (كم)"],
      ["طول محور الدراسة", "طول الطريق"],
    ]
  },
  { file: "public/data/sector-profiles.json", mode: "title-fields" },
  {
    file: "shared/sector-runtime.ts", mode: "replacements", replacements: [
      ['"نظرة شاملة على المحور"', '"نظرة شاملة على الطريق"'],
      ['"Axis Overview"', '"Road Overview"'],
      ["طول محور الدراسة (كم)", "طول الطريق (كم)"],
      ["طول محور الدراسة", "طول الطريق"],
      ["قطاعات محور الصعيد الغربي", "قطاعات طريق الصعيد الغربي"],
      ["تطور الأراضي المحيطة بطريق الصعيد الصحراوي", "تطور الأراضي المحيطة بطريق الصعيد الصحراوي"],
      ['"تطور الأراضي المحيطة بالمحور"', '"تطور الأراضي المحيطة بالطريق"'],
      ["صور ومراحل المحور", "صور ومراحل الطريق"],
      ["طول المحور", "طول الطريق"],
      ["مسار المحور", "مسار الطريق"],
      ["محور الطريق", "مسار الطريق"],
      ['"Axis photos"', '"Road photos"'],
      ['"صور المحور"', '"صور الطريق"'],
      ["أمثلة ونماذج من الدراسات", "أمثلة ونماذج من الدراسات"],
      ['{ "axis-photo": "Axis photos"', '{ "axis-photo": "Road photos"'],
      ["طول محور الدراسة", "طول محور الدراسة"],
    ]
  },
];

function applyReplacements(text, replacements) {
  let result = text;
  let changed = 0;
  for (const [from, to] of replacements) {
    if (from === to) continue;
    if (!result.includes(from)) continue;
    result = result.split(from).join(to);
    changed += 1;
  }
  return { result, changed };
}

// Restricts the rename to name-bearing fields so that long report captions keep
// the original wording of the source documents.
function renameTitleFields(text) {
  let changed = 0;
  const lines = text.split("\n").map((line) => {
    if (!/"(title|category|label|axisLabel|name)"\s*:/.test(line)) return line;
    if (!line.includes("محور")) return line;
    const next = line
      .replace(/محور القاهرة\s*[-–]\s*الإسماعيلية/g, "طريق القاهرة–الإسماعيلية")
      .replace(/محور القاهرة–الإسماعيلية/g, "طريق القاهرة–الإسماعيلية")
      .replace(/محور الصعيد الصحراوي الغربي/g, "طريق الصعيد الصحراوي الغربي")
      .replace(/محور الصعيد الغربي/g, "طريق الصعيد الغربي")
      .replace(/محور التبين\/? ?الضبعة/g, "طريق الضبعة")
      .replace(/محور الضبعة/g, "طريق الضبعة")
      .replace(/محور كلابشة/g, "طريق كلابشة")
      .replace(/محور قوص/g, "طريق قوص")
      .replace(/محور قنا/g, "طريق قنا")
      .replace(/محور الصعيد الغربي/g, "طريق الصعيد الغربي")
      .replace(/Upper Egypt Western Desert Axis/g, "Upper Egypt Western Desert Road");
    if (next !== line) changed += 1;
    return next;
  });
  return { result: lines.join("\n"), changed };
}

for (const target of targets) {
  const before = readFileSync(target.file, "utf8");
  const outcome = target.mode === "title-fields"
    ? renameTitleFields(before)
    : applyReplacements(before, target.replacements);
  if (outcome.changed === 0) {
    console.log(`-- ${target.file}: no change`);
    continue;
  }
  writeFileSync(target.file, outcome.result, "utf8");
  console.log(`OK ${target.file}: ${outcome.changed} replacement group(s)`);
}
