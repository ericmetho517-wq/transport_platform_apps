import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';

const root = path.resolve('../..', 'New folder');
const manifestPath = 'registry/story-media.json';
const manifest = JSON.parse(fs.readFileSync(manifestPath, 'utf8'));
const swipes = JSON.parse(fs.readFileSync('registry/documentation-swipes.json', 'utf8'));
const targets = [
  ['ismailia', 'project', 'الاسماعيلية'],
  ['metro-third-line', 'project', 'المترو'],
  ['kafr-dawood-sadat', 'project', 'خط سكة حديد كفر داود السادات'],
  ...Object.entries({ 'port-said': 'بورسعيد', damietta: 'دمياط', dakahlia: 'الدقهلية', 'kafr-el-sheikh': 'كفر الشيخ', beheira: 'البحيرة', alexandria: 'الاسكندرية', matrouh: 'مطروح' }).map(([key, name]) => ['international-coastal-road', key, `الطريق الساحلي الدولي/${name}`]),
];
const audit = [];
for (const [group, key, folder] of targets) {
  const dir = path.join(root, folder);
  const files = fs.readdirSync(dir).filter(name => /\.(jpg|jpeg|png|webp)$/i.test(name) && !/فارغ|boundry/i.test(name));
  const entries = [];
  for (const name of files) {
    if (group === 'kafr-dawood-sadat' && name === 'Picture1.png') continue;
    const year = name.match(/2016|2026/)?.[0];
    let comparisonGroup;
    if (year) {
      if (/تغيرات/.test(name)) comparisonGroup = /عمران/.test(name) ? 'urban-change' : /زراعي/.test(name) ? 'agricultural-change' : /صناع/.test(name) ? 'industrial-change' : /خدمات/.test(name) ? 'services-change' : undefined;
      else if (/قمر/.test(name)) comparisonGroup = 'satellite';
      else if (/غطاء|الاسماعلية/.test(name)) comparisonGroup = 'land-cover';
    }
    const source = path.join(dir, name);
    const bytes = fs.readFileSync(source);
    const hash = crypto.createHash('sha256').update(bytes).digest('hex');
    const destName = `latest-${group}-${key}-${hash.slice(0, 16)}${path.extname(name).toLowerCase()}`;
    const dest = path.join('public/references/story-media', destName);
    fs.copyFileSync(source, dest);
    entries.push({ imagePath: `../../references/story-media/${destName}`, reportName: name, page: 0, kind: comparisonGroup ? 'comparison' : 'map', ...(comparisonGroup ? { comparisonGroup, comparisonYear: year } : {}), sourceFile: `${folder}/${name}`, sourceSha256: hash });
    audit.push({ group, key, source: `${folder}/${name}`, destination: dest, sha256: hash });
  }
  // Retain actual road photographs; replace the old report layouts with the supplied originals.
  const oldPhotos = (manifest.groups[group]?.[key] || []).filter(entry => entry.kind === 'axis-photo');
  manifest.groups[group] ??= {};
  manifest.groups[group][key] = [...oldPhotos, ...entries];
  const pairs = [];
  for (const label of new Set(entries.map(entry => entry.comparisonGroup).filter(Boolean))) {
    const before = entries.find(entry => entry.comparisonGroup === label && entry.comparisonYear === '2016');
    const after = entries.find(entry => entry.comparisonGroup === label && entry.comparisonYear === '2026');
    if (!before || !after) throw new Error(`Incomplete pair: ${group}/${key}/${label}`);
    pairs.push({ before: before.imagePath, after: after.imagePath, label, sourceFolder: folder, sourceDocument: 'Latest supplied layouts', beforeEntry: before.reportName, afterEntry: after.reportName });
  }
  swipes.groups[group === 'international-coastal-road' ? `${group}/${key}` : group] = pairs;
  console.log(`${group}/${key}: ${entries.length} layouts, ${pairs.length} pairs`);
}
manifest.source = 'وزارة النقل/New folder — latest supplied layouts';
fs.writeFileSync(manifestPath, JSON.stringify(manifest, null, 2) + '\n');
fs.writeFileSync('registry/documentation-swipes.json', JSON.stringify(swipes, null, 2) + '\n');
fs.writeFileSync('registry/latest-story-layouts-audit.json', JSON.stringify({ sourceRoot: root, files: audit }, null, 2) + '\n');
// Verify byte-for-byte copies and ensure every registered pair points at a real file.
for (const item of audit) {
  const hash = crypto.createHash('sha256').update(fs.readFileSync(item.destination)).digest('hex');
  if (hash !== item.sha256) throw new Error(`Copy mismatch: ${item.destination}`);
}
console.log(`Verified ${audit.length} original layouts.`);
