"""Create diagnostic contact sheets of existing map classifications."""
import json
from pathlib import Path
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parents[1]
out = root / 'tmp' / 'story-map-review'
out.mkdir(parents=True, exist_ok=True)
manifest = json.loads((root / 'registry/story-media.json').read_text(encoding='utf-8'))
items = []
for group, chapters in manifest['groups'].items():
    for chapter, media in chapters.items():
        for item in media:
            if item['kind'] == 'map':
                items.append(dict(group=group, chapter=chapter, **item))
for start in range(0, len(items), 36):
    sheet = Image.new('RGB', (1440, 1440), '#eeeeee')
    draw = ImageDraw.Draw(sheet)
    for offset, item in enumerate(items[start:start+36]):
        source = root / 'public' / item['imagePath'].removeprefix('../../')
        with Image.open(source) as image:
            thumb = image.convert('RGB')
            thumb.thumbnail((232, 202))
            x, y = (offset % 6)*240, (offset//6)*240
            sheet.paste(thumb, (x, y))
            draw.text((x+3, y+205), f'{start+offset} {item["group"][:19]}', fill='black')
            draw.text((x+3, y+221), f'{item["chapter"]} p{item["page"]}', fill='black')
    sheet.save(out / f'maps-{start//36}.jpg')
(out / 'index.json').write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding='utf-8')
print(len(items), 'map entries')
