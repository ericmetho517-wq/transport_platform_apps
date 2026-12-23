import fs from "node:fs";
import path from "node:path";

const root = process.cwd();
const registry = JSON.parse(fs.readFileSync(path.join(root, "registry", "apps.json"), "utf8"));
const profiles = JSON.parse(fs.readFileSync(path.join(root, "public", "data", "sector-profiles.json"), "utf8"));
const developmentImpact = JSON.parse(fs.readFileSync(path.join(root, "shared", "development-impact-data.json"), "utf8"));
const aliases = {
  dabaa: "dabaa-axis",
  dahshur: "dahshur-south-link",
  kalabsha: "kalabsha-axis",
  "qena-luxor": "qena-luxor-road",
  qus: "qus-axis",
  "regional-ring": "regional-ring-road",
  "suez-free": "cairo-suez-road",
  "suez-link": "suez-ring-link",
  "western-upper-egypt": "western-upper-egypt",
  "international-coastal-road": "international-coastal-road",
  "metro-third-line": "metro-third-line",
  "kafr-dawood-sadat": "kafr-dawood-sadat",
};
const failures = [];
const dashboards = registry.filter((app) => app.type === "Dashboard");
const priceDashboards = dashboards.filter((app) => /سعر|أسعار|اسعار|price/i.test(app.title));
const impactDashboards = dashboards.filter((app) => app.status !== "awaiting-source-data" && /الأثر التنموي|الأثر الاقتصادي|development impact/i.test(app.title));

for (const app of dashboards) {
  const group = aliases[app.reportReferenceGroup] || app.reportReferenceGroup;
  const summaryPath = path.join(root, "public", "data", "dashboard", group, "summary.json");
  if (!fs.existsSync(summaryPath)) failures.push(`${app.slug}: missing summary for ${group}`);
}

for (const app of priceDashboards) {
  const group = aliases[app.reportReferenceGroup] || app.reportReferenceGroup;
  const summary = JSON.parse(fs.readFileSync(path.join(root, "public", "data", "dashboard", group, "summary.json"), "utf8"));
  const prices = { ...summary.prices, ...(profiles[group]?.prices || {}) };
  const valid = Object.values(prices).filter((pair) => pair && (pair.start > 0 || pair.end > 0));
  if (!valid.length) failures.push(`${app.slug}: no documented price values for ${group}`);
  for (const pair of valid) {
    if (!Number.isFinite(pair.start) || !Number.isFinite(pair.end) || pair.start < 0 || pair.end < pair.start) failures.push(`${app.slug}: invalid price range for ${group}`);
  }
}

const impactSerialized = JSON.stringify(developmentImpact);
if (/2030|2053|30 سنة|30 years|future projections/i.test(impactSerialized)) failures.push("development impact: future-scenario content is forbidden in the audited dataset");
if (impactDashboards.length !== 7) failures.push(`development impact: expected 7 published dashboards, found ${impactDashboards.length}`);
for (const app of impactDashboards) {
  const group = aliases[app.reportReferenceGroup] || app.reportReferenceGroup;
  const profile = developmentImpact.profiles?.[group];
  if (!profile) failures.push(`${app.slug}: missing audited completed-period profile`);
  if (!profile?.period?.start || !profile?.period?.end || profile.period.end <= profile.period.start) failures.push(`${app.slug}: invalid audited period`);
  if (!profile?.sourceFile || !profile?.sourceLocator) failures.push(`${app.slug}: missing source citation`);
  for (const metric of profile?.metrics || []) {
    if (!Number.isFinite(metric.value) || !metric.unit?.ar || !metric.label?.ar) failures.push(`${app.slug}: invalid audited metric ${metric.key || "unknown"}`);
  }
}
const expectedObservedImpact = {
  "western-upper-egypt": { fuelSavingWithoutSubsidy: 13.3, fuelSavingWithSubsidy: 2.9, employment: 1.02, developedLandArea: 336, addedValue: 585, investments: 1.3, totalLandValue: 638 },
  "regional-ring-road": { fuelSavingWithoutSubsidy: 8.33, fuelSavingWithSubsidy: 1.88, employment: 22.3, developedLandArea: 112.3, investments: 970, addedValue: 35.4, totalLandValue: 498, environmentalSavings: 404.6 },
  "kalabsha-axis": { fuelSavingWithoutSubsidy: 683.938, fuelSavingWithSubsidy: 13.995, employment: 39, developedLandArea: 3.3, investments: 100, addedValue: 500, totalLandValue: 9.6, environmentalSavings: 35 },
  "qus-axis": { fuelSavingWithoutSubsidy: 2438, fuelSavingWithSubsidy: 394, developedLandArea: 8.7, investments: 5.7, addedValue: 2.08, totalLandValue: 77.4, environmentalSavings: 96.3 },
  "dabaa-axis": { fuelSavingWithoutSubsidy: 1.364, fuelSavingWithSubsidy: 322, employment: 381, developedLandArea: 600, investments: 5.376, addedValue: 1.811 },
};
for (const [group, expected] of Object.entries(expectedObservedImpact)) {
  const actual = Object.fromEntries((developmentImpact.profiles?.[group]?.metrics || []).map((metric) => [metric.key, metric.value]));
  for (const [key, value] of Object.entries(expected)) if (actual[key] !== value) failures.push(`${group}: ${key} must equal documented completed-period value ${value}`);
}
const expectedOriginalUnits = {
  "kalabsha-axis": { fuelSavingWithoutSubsidy: "مليون جنيه", fuelSavingWithSubsidy: "مليون جنيه", employment: "الف فرصة عمل", investments: "مليون جنيه", addedValue: "مليون جنيه" },
  "qus-axis": { fuelSavingWithoutSubsidy: "مليون جنيه", fuelSavingWithSubsidy: "مليون جنيه" },
  "dabaa-axis": { fuelSavingWithoutSubsidy: "مليار جنيه", fuelSavingWithSubsidy: "مليون جنيه", employment: "الف فرصة عمل" },
};
for (const [group, expected] of Object.entries(expectedOriginalUnits)) {
  const actual = Object.fromEntries((developmentImpact.profiles?.[group]?.metrics || []).map((metric) => [metric.key, metric.unit?.ar]));
  for (const [key, unit] of Object.entries(expected)) if (actual[key] !== unit) failures.push(`${group}: ${key} must retain source unit ${unit}`);
}

const western = profiles["western-upper-egypt"];
if (!western || western.yearEnd !== 2024) failures.push("western-upper-egypt: missing 2024 report profile");
const expectedWesternMetrics = {
  jobOpportunities: 17100,
  agriculturalAreaFeddan: 1512791,
  agriculturalWorkers: 900200,
  industrialWorkers: 105000,
  industrialChangeKm2: 67.4,
};
for (const [metric, expected] of Object.entries(expectedWesternMetrics)) {
  if (western?.metrics?.[metric] !== expected) failures.push(`western-upper-egypt: ${metric} must match the documented video value ${expected}`);
}
if (western?.cropShares?.reduce((sum, value) => sum + value, 0) !== 100) failures.push("western-upper-egypt: crop shares must be complete");
if (western?.ownershipShares?.reduce((sum, value) => sum + value, 0) !== 100) failures.push("western-upper-egypt: ownership shares must be complete");
const ismailiaCropTotal = profiles.ismailia?.cropShares?.reduce((sum, value) => sum + value, 0);
if (Math.abs((ismailiaCropTotal ?? 0) - 100) > 0.001 || profiles.ismailia?.cropShares?.length !== 3) failures.push("ismailia: crop shares must contain exactly three complete categories");
const ismailiaOwnershipTotal = profiles.ismailia?.ownershipShares?.reduce((sum, value) => sum + value, 0);
if (Math.abs((ismailiaOwnershipTotal ?? 0) - 100) > 0.001 || profiles.ismailia?.ownershipShares?.length !== 2) failures.push("ismailia: ownership shares must contain two complete categories");
if (![2014, 2024].every((year) => western?.landUse?.some((item) => item.year === year))) failures.push("western-upper-egypt: overall 2014/2024 land-use comparison is required");
const expectedWesternSectors = ["1", "2", "3", "4", "6", "7", "8", "9", "11", "12"];
const westernSectors = western?.sectors || {};
if (Object.keys(westernSectors).length !== expectedWesternSectors.length || expectedWesternSectors.some((sector) => !westernSectors[sector])) failures.push("western-upper-egypt: all 10 mapped sector profiles are required");
for (const [sector, profile] of Object.entries(western?.sectors || {})) {
  if (!Number.isFinite(profile.metrics?.jobOpportunities)) failures.push(`western-upper-egypt sector ${sector}: missing report job count`);
  if (!profile.statusShares || profile.statusShares.existing + profile.statusShares.underConstruction !== 100) failures.push(`western-upper-egypt sector ${sector}: invalid status shares`);
  if (!profile.changeBars?.length) failures.push(`western-upper-egypt sector ${sector}: missing urban pattern chart`);
  if (![2014, 2024].every((year) => profile.landUse?.some((item) => item.year === year))) failures.push(`western-upper-egypt sector ${sector}: missing 2014/2024 land-use comparison`);
  if (!["urban", "agricultural", "industrial"].every((kind) => profile.prices?.[kind]?.start >= 0 && profile.prices?.[kind]?.end > profile.prices?.[kind]?.start)) failures.push(`western-upper-egypt sector ${sector}: incomplete price indicators`);
}
for (const kind of ["urban", "agricultural", "industrial"]) {
  for (const edge of ["start", "end"]) {
    const sectorTotal = Object.values(westernSectors).reduce((sum, sector) => sum + sector.prices[kind][edge], 0);
    if (sectorTotal !== western.prices[kind][edge]) failures.push(`western-upper-egypt: ${kind} ${edge} sector values do not match report total`);
  }
}
const dabaa = profiles["dabaa-axis"];
const expectedDabaaMetrics = {
  studyAreaKm2: 4452,
  axisLengthKm: 150,
  urbanChangeKm2: 27.7,
  agriculturalAreaFeddan: 196887,
  urbanChangePercent: 10,
  agriculturalChangePercent: 48,
};
if (!dabaa || dabaa.yearEnd !== 2023) failures.push("dabaa-axis: missing authoritative 2023 presentation profile");
for (const [metric, expected] of Object.entries(expectedDabaaMetrics)) {
  if (dabaa?.metrics?.[metric] !== expected) failures.push(`dabaa-axis: ${metric} must match the presentation value ${expected}`);
}
if (![2014, 2023].every((year) => dabaa?.landUse?.some((item) => item.year === year))) failures.push("dabaa-axis: 2014/2023 land-use comparison is required");
if (!dashboards.filter((app) => app.reportReferenceGroup === "dabaa" && !/development-impact/.test(app.slug)).every((app) => app.reportReferences?.length)) failures.push("dabaa-axis: each land-use dashboard must be linked to its matching presentation slide");
const runtimeSource = fs.readFileSync(path.join(root, "shared", "interactive-dashboard.ts"), "utf8");
const localizationSource = fs.readFileSync(path.join(root, "shared", "localization.ts"), "utf8");
if (!runtimeSource.includes('mapMarkup("land-baseline"') || !runtimeSource.includes('mapMarkup("land-current"')) failures.push("urban dashboard: missing interactive baseline/current map pair");
if (!runtimeSource.includes('mapMarkup("price-baseline"') || !runtimeSource.includes('mapMarkup("price-current"')) failures.push("western price dashboard: missing report-matched map pair");
if (!runtimeSource.includes('"dashboard-map-sector"') || !runtimeSource.includes("fitSector")) failures.push("dashboard maps: sector auto-fit interaction is missing");
if (!runtimeSource.includes('"linked-map-view"') || !runtimeSource.includes("map-year-start")) failures.push("temporal maps: synchronized navigation and data-driven year labels are required");
if (!runtimeSource.includes("gauge-ticks") || !runtimeSource.includes("gauge-zone-low") || !runtimeSource.includes("comparison-axis")) failures.push("dashboard charts: report-matched SVG gauge and full-width comparison axis are required");
if (!runtimeSource.includes("deriveLandUseFromLocalLayers") || !runtimeSource.includes('if (!summary.landUse.length)')) failures.push("dashboard charts: local 2014/current land-use layers must populate an otherwise empty comparison");
if (runtimeSource.includes("open-reference") || runtimeSource.includes("reference-dialog")) failures.push("dashboard chrome: report-reference controls must not appear in the client-facing design");
if (!runtimeSource.includes("ismailia-agriculture-dashboard") || !runtimeSource.includes("ismailia-reference-layout")) failures.push("dashboard layouts: the standard agricultural and industrial template is missing");
if (!runtimeSource.includes("dabaaLandMarkup") || runtimeSource.includes("classdark-card")) failures.push("dashboard layouts: Dabaa must use the documented four-KPI dashboard without malformed card markup");
if (!runtimeSource.includes("normalizeChangeStatus") || !runtimeSource.includes("غير\\s*متغير") || runtimeSource.includes('mode === "unchanged" && status === "unknown"')) failures.push("dashboard change filter: changed, unchanged and unknown values are not classified safely");
if (!runtimeSource.includes('development-impact-data.json') || runtimeSource.includes('id="impact-year"') || runtimeSource.includes("2030") || runtimeSource.includes("2053")) failures.push("development impact: dashboards must render only the audited completed-period dataset");
if (!runtimeSource.includes("const palette = ismailiaLanduseSymbols") || !runtimeSource.includes("const landuseNames = ismailiaLanduseNames") || runtimeSource.includes("const defaultPalette")) failures.push("dashboard maps: renderer, popup and legend must use the same approved land-use symbology");
if (!runtimeSource.includes('hiddenPopupFields') || !runtimeSource.includes('rawArea / 1_000_000') || !runtimeSource.includes('normalizeChangeStatus(value)')) failures.push("dashboard maps: feature popup must normalize source codes, areas and change status");
for (const legendCode of ['[9, "حرم الطريق"]', '[12, "الأراضي التعليمية"]', '[15, "مساحات خضراء"]', '[99, "غير مصنف"]']) {
  if (!runtimeSource.includes(legendCode)) failures.push(`dashboard maps: legend is missing ${legendCode}`);
}
for (const phrase of ["إجمالي مساحة الأراضي الزراعية المتغيرة (فدان)", "نسبة مساحة التغير العمراني بمنطقة الدراسة لعام 2023", "نسبة مساحة التغير الزراعي بمنطقة الدراسة لعام 2023", "مقارنة مساحات استخدام الأراضي لعامي 2014 - 2023"]) {
  if (!localizationSource.includes(phrase)) failures.push(`English localization: missing Dabaa translation for ${phrase}`);
}
for (const phrase of ["نسبة مساحة الأراضي الزراعية من إجمالي مساحة الأراضي", "نسبة مساحة التغير الصناعي بمنطقة الدراسة", "نسبة الحالة العمرانية بمناطق التغير", "ألف عامل"]) {
  if (!localizationSource.includes(phrase)) failures.push(`English localization: missing report-layout translation for ${phrase}`);
}
for (const phrase of ["نطاق الدراسة", "سنوات العرض", "المناطق الصناعية", "أراضي القوات المسلحة", "مؤشرات الأسعار واستخدامات الأراضي", "خط القطار الكهربائي الخفيف", "الطريق الدائري حول القاهرة", "فتح الصورة بالحجم الأصلي"]) {
  if (!localizationSource.includes(phrase)) failures.push(`English localization: missing complete widget translation for ${phrase}`);
}
if (!localizationSource.includes("orderedReplacements") || !localizationSource.includes("right.length - left.length")) failures.push("English localization: complete phrases must be translated before individual words");
if (!localizationSource.includes("characterData: true") || !localizationSource.includes("attributes: true")) failures.push("English localization: dynamic widget text and attributes are not observed");
for (const layer of ["buildings", "parcels", "landmarks", "water", "field-survey", "transport", "governorates"]) {
  if (!runtimeSource.includes(`${layer}:`) && !runtimeSource.includes(`"${layer}":`)) failures.push(`map symbology: missing renderer label for ${layer}`);
}

if (dashboards.length !== 48) failures.push(`expected 48 dashboards, found ${dashboards.length}`);
const expectedDashboardsBySector = { "western-upper-egypt":4, dahshur:3, "regional-ring":4, kalabsha:4, "qena-luxor":3, "suez-link":3, "suez-free":3, qus:4, dabaa:4, ismailia:4, "metro-third-line":4, "kafr-dawood-sadat":4, "international-coastal-road":4 };
for (const group of Object.keys(expectedDashboardsBySector)) {
  const suite = dashboards.filter((app) => app.reportReferenceGroup === group);
  const expectedCount = expectedDashboardsBySector[group];
  if (suite.length !== expectedCount) failures.push(`${group}: executive dashboard suite must contain exactly ${expectedCount} dashboards`);
}
if (failures.length) {
  console.error(`Dashboard content audit failed (${failures.length})`);
  failures.forEach((failure) => console.error(`- ${failure}`));
  process.exit(1);
}

console.log(`Dashboard content audit passed: ${dashboards.length} dashboards, ${priceDashboards.length} price dashboards, ${Object.keys(profiles).length} report profiles.`);
