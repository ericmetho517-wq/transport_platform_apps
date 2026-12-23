import fs from 'node:fs';
import path from 'node:path';
const apps = JSON.parse(fs.readFileSync('registry/apps.json', 'utf8'));
for (const app of apps.filter(app => app.slug.includes('international-coastal-road'))) {
  for (const file of ['src/app.config.json', 'config/app.json']) {
    const destination = path.join('projects', app.slug, file);
    const config = JSON.parse(fs.readFileSync(destination, 'utf8'));
    config.reportReferences = app.reportReferences || [];
    fs.writeFileSync(destination, JSON.stringify(config, null, 2) + '\n');
  }
  fs.writeFileSync(path.join('projects', app.slug, 'data/report-references.json'), JSON.stringify(app.reportReferences || [], null, 2) + '\n');
}
