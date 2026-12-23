import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const root = process.cwd();
const registryPath = join(root, "registry", "apps.json");
const apps = JSON.parse(readFileSync(registryPath, "utf8"));

const coastalApps = [
  {
    id: "coastal-road-urban-dashboard",
    slug: "dashboard-international-coastal-road-urban",
    title: "لوحة مؤشرات الأراضي العمرانية – الطريق الساحلي الدولي",
    alternateTitles: ["Urban Land Indicators Dashboard – International Coastal Road"],
    category: "تطبيقات الطريق الساحلي الدولي",
    type: "Dashboard",
    language: "ar",
    direction: "rtl",
    sourceUrl: "",
    status: "standardized-executive-dashboard",
    reportReferenceGroup: "international-coastal-road",
    reportReferences: [
      {
        imagePath: "../../references/story-media/international-coastal-road-alexandria-hero.png",
        reportName: "التغيرات المكانية واستخدامات الأراضي _الاسكندرية.docx",
        page: 1,
        sourceUrls: [],
        sourceItemIds: [],
        projectGroup: "international-coastal-road",
        referenceKind: "landuse-dashboard",
        caption: "دراسة تطور استخدامات الأراضي العمرانية المحيطة بالطريق الساحلي الدولي 2016-2026",
        matchType: "project-and-application-type"
      }
    ]
  },
  {
    id: "coastal-road-agri-ind-dashboard",
    slug: "dashboard-international-coastal-road-agriculture-industry",
    title: "لوحة مؤشرات الأراضي الزراعية والصناعية – الطريق الساحلي الدولي",
    alternateTitles: ["Agricultural and Industrial Land Indicators Dashboard – International Coastal Road"],
    category: "تطبيقات الطريق الساحلي الدولي",
    type: "Dashboard",
    language: "ar",
    direction: "rtl",
    sourceUrl: "",
    status: "standardized-executive-dashboard",
    reportReferenceGroup: "international-coastal-road",
    reportReferences: [
      {
        imagePath: "../../references/story-media/international-coastal-road-beheira-hero.jpg",
        reportName: "التغيرات المكانية واستخدامات الأراضي _البحيرة.docx",
        page: 1,
        sourceUrls: [],
        sourceItemIds: [],
        projectGroup: "international-coastal-road",
        referenceKind: "landuse-dashboard",
        caption: "دراسة تطور الأراضي الزراعية والصناعية المحيطة بالطريق الساحلي الدولي 2016-2026",
        matchType: "project-and-application-type"
      }
    ]
  },
  {
    id: "coastal-road-prices-dashboard",
    slug: "dashboard-international-coastal-road-prices",
    title: "لوحة مؤشرات أسعار الأراضي – الطريق الساحلي الدولي",
    alternateTitles: ["Land Price Indicators Dashboard – International Coastal Road"],
    category: "تطبيقات الطريق الساحلي الدولي",
    type: "Dashboard",
    language: "ar",
    direction: "rtl",
    sourceUrl: "",
    status: "standardized-executive-dashboard",
    reportReferenceGroup: "international-coastal-road",
    reportReferences: [
      {
        imagePath: "../../references/story-media/international-coastal-road-damietta-hero.png",
        reportName: "التغيرات المكانية واستخدامات الأراضي _دمياط.docx",
        page: 1,
        sourceUrls: [],
        sourceItemIds: [],
        projectGroup: "international-coastal-road",
        referenceKind: "price-dashboard",
        caption: "تطور أسعار الأراضي والقيمة السوقية للنطاق المحيط بالطريق الساحلي الدولي 2016-2026",
        matchType: "project-and-application-type"
      }
    ]
  },
  {
    id: "dashboard-international-coastal-road-development-impact",
    slug: "dashboard-international-coastal-road-development-impact",
    title: "لوحة الأثر الاقتصادي والتنموي – الطريق الساحلي الدولي",
    alternateTitles: ["Economic and Development Impact Dashboard – International Coastal Road"],
    category: "تطبيقات الطريق الساحلي الدولي",
    type: "Dashboard",
    language: "ar",
    direction: "rtl",
    sourceUrl: "",
    status: "audited-executive-impact",
    reportReferenceGroup: "international-coastal-road",
    reportReferences: [
      {
        imagePath: "../../references/story-media/international-coastal-road-port-said-hero.png",
        reportName: "التغيرات المكانية واستخدامات الأراضي _بورسعيد.docx",
        page: 1,
        sourceUrls: [],
        sourceItemIds: [],
        projectGroup: "international-coastal-road",
        referenceKind: "impact-dashboard",
        caption: "دراسة الأثر الاقتصادي والتنموي الشامل لتطوير الطريق الساحلي الدولي 2016-2026",
        matchType: "project-and-application-type"
      }
    ]
  },
  {
    id: "storymap-international-coastal-road",
    slug: "storymap-international-coastal-road",
    title: "الطريق الساحلي الدولي",
    alternateTitles: ["International Coastal Road StoryMap"],
    category: "التطبيقات الطريق الساحلي الدولي باللغة العربية",
    type: "StoryMap",
    language: "ar",
    direction: "rtl",
    sourceUrl: "",
    status: "verified-storymap",
    reportReferenceGroup: "international-coastal-road",
    reportReferences: [
      {
        imagePath: "../../references/story-media/international-coastal-road-matrouh-hero.png",
        reportName: "التغيرات المكانية واستخدامات الأراضي _مطروح.docx",
        page: 1,
        sourceUrls: [],
        sourceItemIds: [],
        projectGroup: "international-coastal-road",
        referenceKind: "story-hero",
        caption: "القصة المكانية التفاعلية لرصد تطور استخدامات الأراضي على مسار الطريق الساحلي الدولي",
        matchType: "project-and-application-type"
      }
    ]
  },
  {
    id: "instant-filter-gallery-international-coastal-road",
    slug: "instant-filter-gallery-international-coastal-road",
    title: "مركز البيانات والتطبيقات - الطريق الساحلي الدولي",
    alternateTitles: ["Data and Application Hub – International Coastal Road"],
    category: "تطبيقات الطريق الساحلي الدولي",
    type: "Instant Filter Gallery",
    language: "ar",
    direction: "rtl",
    sourceUrl: "",
    status: "standardized-gallery-runtime",
    reportReferenceGroup: "international-coastal-road",
    reportReferences: [
      {
        imagePath: "../../references/story-media/international-coastal-road-kafr-el-sheikh-hero.png",
        reportName: "التغيرات المكانية واستخدامات الأراضي _كفر الشيخ.docx",
        page: 1,
        sourceUrls: [],
        sourceItemIds: [],
        projectGroup: "international-coastal-road",
        referenceKind: "gallery",
        caption: "بوابة وتطبيقات وخرائط مؤشرات الطريق الساحلي الدولي",
        matchType: "project-and-application-type"
      }
    ]
  },
  {
    id: "web-viewer-international-coastal-road",
    slug: "web-viewer-international-coastal-road",
    title: "تطبيق استعراض منطقة الدراسة - الطريق الساحلي الدولي",
    alternateTitles: ["Study Area Web Viewer – International Coastal Road"],
    category: "تطبيقات الطريق الساحلي الدولي",
    type: "Web AppViewer",
    language: "ar",
    direction: "rtl",
    sourceUrl: "",
    status: "standardized-viewer-runtime",
    reportReferenceGroup: "international-coastal-road",
    reportReferences: [
      {
        imagePath: "../../references/story-media/international-coastal-road-dakahlia-hero.png",
        reportName: "التغيرات المكانية واستخدامات الأراضي _الدقهلية.docx",
        page: 1,
        sourceUrls: [],
        sourceItemIds: [],
        projectGroup: "international-coastal-road",
        referenceKind: "webviewer",
        caption: "المستعرض الجغرافي التفاعلي لمنطقة دراسة الطريق الساحلي الدولي",
        matchType: "project-and-application-type"
      }
    ]
  }
];

// 1. Create project directories
for (const app of coastalApps) {
  const projectDir = join(root, "projects", app.slug);
  const srcDir = join(projectDir, "src");
  const configDir = join(projectDir, "config");
  const dataDir = join(projectDir, "data");

  mkdirSync(srcDir, { recursive: true });
  mkdirSync(configDir, { recursive: true });
  mkdirSync(dataDir, { recursive: true });

  const indexHtml = `<!doctype html>
<html lang="ar" dir="rtl">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <meta name="theme-color" content="#0b3d2e" />
    <title>${app.title}</title>
    <link rel="stylesheet" href="../../shared/styles.css" />
    <link rel="stylesheet" href="../../shared/reference.css" />
    <link rel="stylesheet" href="../../shared/interactive-dashboard.css" />
    <link rel="stylesheet" href="../../shared/sector-runtime.css" />
  </head>
  <body>
    <div id="app"></div>
    <script type="module" src="./src/main.ts"></script>
  </body>
</html>
`;
  writeFileSync(join(projectDir, "index.html"), indexHtml, "utf8");

  const appTs = `import type { TransportApp } from "../../../shared/project-runtime";
import { renderProject } from "../../../shared/project-runtime";

export function App(config: TransportApp): void {
  renderProject(config);
}
`;
  writeFileSync(join(srcDir, "App.ts"), appTs, "utf8");

  const mainTs = `import config from "./app.config.json";
import { App } from "./App";

App(config);
`;
  writeFileSync(join(srcDir, "main.ts"), mainTs, "utf8");

  writeFileSync(join(srcDir, "app.config.json"), JSON.stringify(app, null, 2) + "\n", "utf8");
  writeFileSync(join(configDir, "app.json"), JSON.stringify(app, null, 2) + "\n", "utf8");

  writeFileSync(join(dataDir, "sources.json"), JSON.stringify({
    source: "C:\\Geoinformatics for Information Systems\\وزارة النقل\\Data\\الطريق الساحلي الدولي\\الطريق الساحلي الدولي",
    project: "international-coastal-road"
  }, null, 2) + "\n", "utf8");

  writeFileSync(join(dataDir, "report-references.json"), JSON.stringify(app.reportReferences || [], null, 2) + "\n", "utf8");

  const detailsMd = `# ${app.title}

- Application ID: \`${app.id}\`
- Type: \`${app.type}\`
- Category: \`${app.category}\`
- Language: \`ar\`
- Status: \`${app.status}\`
- Report reference group: \`${app.reportReferenceGroup}\`

## Included implementation

This folder is a runnable TypeScript application. Its UI is selected by application type and rendered by the shared open-source runtime. It contains no ArcGIS JavaScript SDK dependencies.
`;
  writeFileSync(join(projectDir, "PROJECT_DETAILS.md"), detailsMd, "utf8");
  console.log(`Created project: ${app.slug}`);
}

// 2. Register in apps.json (only if not already registered)
const existingSlugs = new Set(apps.map((a) => a.slug));
let addedCount = 0;
for (const app of coastalApps) {
  if (!existingSlugs.has(app.slug)) {
    apps.push(app);
    addedCount++;
  } else {
    // Update existing record
    const idx = apps.findIndex((a) => a.slug === app.slug);
    apps[idx] = app;
  }
}

writeFileSync(registryPath, JSON.stringify(apps, null, 2) + "\n", "utf8");
console.log(`Updated registry/apps.json with ${addedCount} new apps (Total: ${apps.length})`);
