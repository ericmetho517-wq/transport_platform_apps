"""Audit StoryMap content without deleting latest supplied source media."""
import hashlib,json,re,zipfile,io
from PIL import Image
from pathlib import Path
import pymupdf
ROOT=Path(__file__).resolve().parents[1]
REPORTS=ROOT.parents[1]/'التقارير'
manifest=ROOT/'registry/story-media.json'
media=json.loads(manifest.read_text(encoding='utf-8'))
overrides=json.loads((ROOT/'registry/story-media-review-overrides.json').read_text(encoding='utf-8'))
# Visually reviewed recovery candidates: application-gallery banners and a
# workshop photograph are not project maps or satellite imagery.
excluded_digests={'56ba32abb48791b73ad9','636e0978cf3d832fc687','1564df7199bd578d921e','6ce53198cd6d14e38d71','1679c8a5d5d0f6d09769','e58f929a3618bba0503b','ecb467768cf665cfaafa','d20688928fc04ed44f99'}
docs={}
audit=[]
aswan_images={'image6.png':'map','image7.png':'satellite','image8.png':'satellite','image13.png':'map','image22.png':'map','image23.png':'map','image24.png':'map','image25.png':'map','image26.png':'map','image30.jpeg':'map','image14.png':'field-photo','image28.png':'dashboard','image29.jpeg':'dashboard'}
def document(name):
    if name not in docs:
        source=REPORTS/name
        docs[name]=pymupdf.open(source)if source.is_file()else None
    return docs[name]
def caption_type(text):
    if re.search(r'صورة\s*قمر|صورة\s*القمر|صور\s*أقمار|صورة\s*فضائية',text):return 'satellite'
    if re.search(r'خريطة|الغطاء\s*الأرض|الغطاء\s*األرض|الغطاء\s*االرض',text):return 'map'
    return None
for group,chapters in media['groups'].items():
    for chapter,items in chapters.items():
        for item in items:
            url=item['imagePath'];kind=item.get('kind');content=overrides.get(url)
            basis='visual-contact-sheet-review'if content else ''
            if item.get('sourceArchiveEntry') and group=='western-upper-egypt' and chapter=='aswan':
                content=aswan_images.get(Path(item['sourceArchiveEntry']).name)
                basis='visual-source-docx-contact-sheet-review'
            if not content and item.get('sourceFile'):
                name=item['sourceFile']
                content='satellite'if 'قمر'in name or item.get('comparisonGroup')=='satellite'else 'document'if 'منهجية'in name else 'dashboard'if name.endswith(('Land Price Changes.png','Land Use Change Along Metro Line 3.png'))else 'satellite'if '-change'in item.get('comparisonGroup','')else 'map'
                basis='latest-supplied-source-name'
            if not content and kind=='axis-photo':content,basis='road-photo','curated-project-photo'
            if not content and kind=='dashboard':content,basis='dashboard','curated-indicator-graphic'
            name=item.get('reportName','')
            if url not in overrides and name.lower().endswith('.pdf')and item.get('page')and content not in {'field-photo','road-photo','dashboard','document'}:
                doc=document(name)
                if doc and item['page']<=len(doc):
                    inferred=caption_type(doc[item['page']-1].get_text())
                    if inferred:content,basis=inferred,'source-pdf-explicit-cartographic-caption'
            if not content:content,basis=('satellite'if kind=='comparison'else 'document'),'existing-reviewed-role'
            if Path(url).stem in excluded_digests:content,basis='exclude','visual-recovery-candidate-review'
            item['contentType']=content;item['contentReview']=basis
            audit.append({'group':group,'chapter':chapter,'imagePath':url,'source':name,'page':item.get('page',0),'contentType':content,'basis':basis})
ranges={'regional-ring-road':(12,80),'dahshur-south-link':(81,136),'suez-ring-link':(137,177),'qena-luxor-road':(178,226),'qus-axis':(227,277),'kalabsha-axis':(278,341)}
for group,chapters in media['groups'].items():
    for chapter,items in chapters.items():
        names={x.get('reportName','')for x in items if x.get('reportName','').lower().endswith('.pdf')}
        for name in names:
            doc=document(name)
            if not doc:continue
            start,end=ranges.get(group,(1,len(doc)))if name=='Final Report 3-2024.pdf'else(1,len(doc))
            existing={x['imagePath']for x in items}
            pages={x.get('page')for x in items if x.get('reportName')==name and x.get('contentType')in{'map','satellite'}}
            for number in range(start,min(end,len(doc))+1):
                if number in pages:continue
                page=doc[number-1];text=page.get_text();content=caption_type(text)
                if not content or 'شكل'not in text:continue
                images=[x for x in page.get_image_info(xrefs=True)if x.get('xref')and x.get('width',0)>=700 and x.get('height',0)>=300 and x.get('width',0)*x.get('height',0)>=250000]
                if len(images)!=1:continue
                image=doc.extract_image(images[0]['xref']);data=image['image'];suffix=image['ext'].replace('jpeg','jpg')
                if suffix not in{'jpg','png','webp'}:continue
                filename=hashlib.sha256(data).hexdigest()[:20]+'.'+suffix;url='../../references/story-media/'+filename
                if Path(filename).stem in excluded_digests:continue
                if url in existing:continue
                destination=ROOT/'public/references/story-media'/filename
                if not destination.exists():destination.write_bytes(data)
                item={'imagePath':url,'reportName':name,'page':number,'kind':'map','contentType':content,'contentReview':'source-pdf-single-image-explicit-cartographic-caption','width':image['width'],'height':image['height']}
                items.append(item);existing.add(url);audit.append({'group':group,'chapter':chapter,**item,'recovered':True})
# Exact Aswan DOCX members verified visually against its source contact sheet.
aswan_name='قطاع_أسوان-_التقرير_النهائي.docx'
aswan_source=ROOT.parents[1]/'التوثيق'/aswan_name
aswan_images={'image6.png':'map','image7.png':'satellite','image8.png':'satellite','image13.png':'map','image22.png':'map','image23.png':'map','image24.png':'map','image25.png':'map','image26.png':'map','image30.jpeg':'map','image14.png':'field-photo','image28.png':'dashboard','image29.jpeg':'dashboard'}
if aswan_source.is_file():
    items=media['groups']['western-upper-egypt']['aswan'];existing={x['imagePath']for x in items}
    with zipfile.ZipFile(aswan_source)as archive:
        for member,content in aswan_images.items():
            data=archive.read('word/media/'+member)
            filename=hashlib.sha256(data).hexdigest()[:20]+Path(member).suffix.replace('jpeg','jpg')
            url='../../references/story-media/'+filename
            if url in existing:continue
            destination=ROOT/'public/references/story-media'/filename
            if not destination.exists():destination.write_bytes(data)
            with Image.open(io.BytesIO(data))as image:width,height=image.size
            item={'imagePath':url,'reportName':aswan_name,'page':0,'kind':'dashboard'if content=='dashboard'else'evidence'if content=='field-photo'else'map','contentType':content,'contentReview':'visual-source-docx-contact-sheet-review','sourceArchiveEntry':'word/media/'+member,'width':width,'height':height}
            items.append(item);existing.add(url);audit.append({'group':'western-upper-egypt','chapter':'aswan',**item,'recovered':True})
manifest.write_text(json.dumps(media,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(ROOT/'registry/story-source-content-audit.json').write_text(json.dumps({'method':'source-caption-and-visual-map-review','reviewScope':{'existingMapEntriesVisuallyReviewed':138,'legacyComparisonEntriesVisuallyReviewed':103,'pdfRecoveryCandidatesVisuallyReviewed':40,'acceptedPdfRecoveryEntries':24,'rejectedPdfRecoveryEntries':16,'aswanDocxImagesVisuallyReviewed':40,'aswanDocxImagesAccepted':13,'manualFullReportPageReview':False},'items':audit},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for doc in docs.values():
    if doc:doc.close()
print(json.dumps({'annotated':len(audit),'newlyRecovered':sum(x.get('recovered',False)for x in audit),'fieldPhotosReclassified':sum(value=='field-photo'for value in overrides.values())}))
