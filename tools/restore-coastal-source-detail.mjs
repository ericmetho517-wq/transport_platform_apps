import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';

const sourceRoot = path.resolve('../..', 'New folder', 'الطريق الساحلي الدولي');
const ogr = 'C:/Program Files/QGIS 4.0.3/bin/ogr2ogr.exe';
const dest = 'public/data/dashboard/international-coastal-road/landcover-end.geojson';
const temp = fs.mkdtempSync(path.join(process.env.TEMP || '.', 'coastal-detail-'));
const old = JSON.parse(fs.readFileSync(dest, 'utf8'));
const audit = [];
const sectors = [
  { sector: '2', gov: 'دمياط', gdb: 'دمياط/domiatte_22-7/domiatte_22-7/domiatte.gdb' },
  { sector: '4', gov: 'كفر الشيخ', gdb: 'كفر الشيخ/Kafr Elshak_final/Kafr Elshak.gdb' },
];
const replacements = [];
const vertexCount = value => Array.isArray(value) ? (typeof value[0] === 'number' ? 1 : value.reduce((n, child) => n + vertexCount(child), 0)) : 0;
for (const item of sectors) {
  const output = path.join(temp, `sector-${item.sector}.geojson`);
  const args = ['-f', 'GeoJSON', output, path.join(sourceRoot, item.gdb), 'Land_Cover2026', '-t_srs', 'EPSG:4326', '-lco', 'COORDINATE_PRECISION=6'];
  const result = spawnSync(ogr, args, { encoding: 'utf8', env: { ...process.env, PROJ_LIB: 'C:/Program Files/QGIS 4.0.3/share/proj', PROJ_DATA: 'C:/Program Files/QGIS 4.0.3/share/proj' }, maxBuffer: 20 * 1024 * 1024 });
  if (result.status !== 0) throw new Error(result.stderr);
  const source = JSON.parse(fs.readFileSync(output, 'utf8'));
  const sourceVertices = source.features.reduce((n, feature) => n + vertexCount(feature.geometry?.coordinates), 0);
  const oldFeatures = old.features.filter(feature => String(feature.properties.sector) === item.sector);
  const oldVertices = oldFeatures.reduce((n, feature) => n + vertexCount(feature.geometry?.coordinates), 0);
  let area = 0;
  const features = source.features.filter(feature => feature.geometry).map(feature => {
    const properties = feature.properties || {};
    const sourceArea = Number(properties['مساحة_كم2'] || 0);
    area += sourceArea;
    const status = String(properties['حالة_التغير'] || 'لم يتغير');
    return { ...feature, properties: { ...properties, landuse_code: properties['استخدام_الأرض'], landuse_value: properties['استخدام_الأرض'], landuse_label: properties['وصف_الاستخدام'] || String(properties['استخدام_الأرض'] ?? 'عام'), source_feature_count: 1, area_km2: sourceArea, sector: item.sector, 'اسم_القطاع': item.sector, 'المحافظة': item.gov, change_status: status, change_status_key: status.includes('تغير') && !status.includes('لم') ? 'changed' : 'unchanged' } };
  });
  replacements.push(...features);
  audit.push({ sector: item.sector, source: item.gdb, sourceFeatureCount: source.features.length, outputFeatureCount: features.length, oldVertices, sourceVertices, areaKm2: area, simplified: false, coordinatePrecision: 6 });
  console.log(JSON.stringify(audit.at(-1)));
}
const replaced = new Set(sectors.map(item => item.sector));
const merged = { type: 'FeatureCollection', features: [...old.features.filter(feature => !replaced.has(String(feature.properties.sector))), ...replacements] };
const json = JSON.stringify(merged);
const bytes = Buffer.byteLength(json);
if (bytes > 90 * 1024 * 1024) throw new Error(`Detailed file exceeds limit: ${bytes} bytes. Original unchanged.`);
const candidate = path.join(temp, 'landcover-end.geojson');
fs.writeFileSync(candidate, json);
const parsed = JSON.parse(fs.readFileSync(candidate, 'utf8'));
if (parsed.features.length !== merged.features.length) throw new Error('Candidate integrity mismatch');
fs.copyFileSync(candidate, dest);
console.log(JSON.stringify({ bytes, megabytes: bytes / 1024 / 1024, preservedOtherSectorFeatures: old.features.filter(feature => !replaced.has(String(feature.properties.sector))).length, temp }));
