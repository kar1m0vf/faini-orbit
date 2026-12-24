"""Apply the final exact-shaping-derived clearance to four Georgian pairs.
The same correction is in optical_kern.py for full source rebuilds.
Run only once on the pre-touch-up 0.4 build, not on an already rebuilt version.
"""
from pathlib import Path
from fontTools.ttLib import TTFont
ROOT=Path(__file__).resolve().parents[1]
def adjust(f):
 cmap=f.getBestCmap(); seen=set()
 for pair in ['.უ','!Კ','ჟ?','ყ?']:
  a,b=[cmap[ord(ch)] for ch in pair];got=0
  for i,l in enumerate(f['GPOS'].table.LookupList.Lookup):
   if l.LookupType not in [2,9]:continue
   for j,st in enumerate(l.SubTable):
    if l.LookupType==9:
     if st.ExtensionLookupType!=2:continue
     st=st.ExtSubTable
    if st.Format!=2 or a not in st.Coverage.glyphs or b not in st.ClassDef2.classDefs:continue
    c1=st.ClassDef1.classDefs.get(a,0);c2=st.ClassDef2.classDefs[b];key=(i,j,c1,c2)
    if key in seen:continue
    rec=st.Class1Record[c1].Class2Record[c2].Value1
    assert rec is not None and hasattr(rec,'XAdvance'),(pair,key)
    rec.XAdvance+=32;seen.add(key);got+=1
   # the left class belongs to exactly one split lookup
  assert got==1,pair
for p in [ROOT/'dist/FainiOrbit-VF.ttf',*sorted((ROOT/'masters').glob('RivenDisplayLab-*-*.ttf'))]:
 f=TTFont(p);adjust(f);f.recalcTimestamp=False;f.save(p)
f=TTFont(ROOT/'dist/FainiOrbit-VF.ttf');f.flavor='woff2';f.recalcTimestamp=False;f.save(ROOT/'dist/FainiOrbit-VF.woff2')
print('four spacing classes corrected')
