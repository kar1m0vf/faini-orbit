from pathlib import Path
from fontTools.ttLib import TTFont
import json,hashlib,sys
prev=Path(sys.argv[1]);dst=Path(__file__).resolve().parents[1]/'dist';out={}
for p in sorted(dst.rglob('*')):
 if p.suffix not in ('.ttf','.woff2'):continue
 rel=p.relative_to(dst);old=TTFont(prev/rel,lazy=True);new=TTFont(p,lazy=True)
 assert set(old.reader.keys())==set(new.reader.keys()),rel
 changed=[k for k in old.reader.keys() if old.reader[k]!=new.reader[k]]
 print(rel,changed)
 assert set(changed)<=set(('head','name','OS/2')),(rel,changed)
 for k,start,end in (('head',4,12),('OS/2',8,10)):
  a,b=old.reader[k],new.reader[k]
  assert a[:start]+a[end:]==b[:start]+b[end:],(rel,k)
 assert new['head'].fontRevision==1 and new['name'].getDebugName(5)=='Version 1.000' and new['OS/2'].fsType==0
 assert new['name'].getDebugName(14)=='https://openfontlicense.org' and 'SIL Open Font License' in new['name'].getDebugName(13)
 for i in (1,2,4,6,16,17,25):assert old['name'].getDebugName(i)==new['name'].getDebugName(i),(rel,i)
 out[str(rel)]={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'old_sha256':hashlib.sha256((prev/rel).read_bytes()).hexdigest(),'changed_tables':changed,'unchanged_tables':len(old.reader.keys())-len(changed),'glyphs':len(new.getGlyphOrder()),'codepoints':len(new.getBestCmap())}
(dst.parent/'qa/metadata-parity-10.json').write_text(json.dumps(out,indent=2)+'\n')
print('PASS',len(out),'files')
