"""Design an optical, axis-aware kerning system using the actual master outlines.
Conservative scanline envelopes include accented letters in every pair class.
Manual Riven pair values serve as seeds, not unverified blanket offsets.
"""
from pathlib import Path
from collections import defaultdict
import re, unicodedata as ud, math, json
import numpy as np
from fontTools.ttLib import TTFont
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.varLib import build
from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.otlLib.builder import buildStatTable
import build_variable as bv
ROOT=Path(__file__).resolve().parents[1]
MASTERS=[(style,w,wd,ROOT/'masters'/f'RivenDisplayLab-{style}-{wd}.ttf') for style,w,_ in bv.STYLES for wd in [85,100,115]]
base=TTFont(ROOT/'masters/RivenDisplayLab-Regular-100.ttf')
cmap=base.getBestCmap();order=base.getGlyphOrder()
PREVIOUS=set(json.loads((ROOT/'source/previous_glyphs.json').read_text()))
Y=np.arange(-220,1001,8.)
def rootchar(c):
 q=c
 for _ in range(3):
  if q in bv.design.base_pairs:q=bv.design.base_pairs[q][0];continue
  d=ud.normalize('NFD',q)
  if len(d)>1:q=d[0];continue
  break
 return q
# Keep separate lowercase, uppercase, true small-cap, and alternate-a classes.
groups=defaultdict(list)
for cp,n in cmap.items():
 c=chr(cp)
 if c.isalpha():
  root=rootchar(c)
  if n.endswith('.alt'):key='alt_a' if n in PREVIOUS else 'alt_a_new'
  else:key=('char_' if n in PREVIOUS else 'char_new_')+str(ord(root) if len(root)==1 else cp)
 elif c in ".,:;!?'\"«»‘’“”()[]":key='punct_'+str(cp)
 else:continue
 groups[key].append(n)
for n in order:
 if n.endswith('.sc'):
  stub=n[:-3]
  if stub.startswith('uni') and len(stub)==7:
   c=chr(int(stub[3:],16));root=rootchar(c)
   if len(root)==1:groups[('small_' if n in PREVIOUS else 'small_new_')+str(ord(root))].append(n)
 elif n.endswith('.alt'):groups['alt_a' if n in PREVIOUS else 'alt_a_new'].append(n)
# Distinct singleton groups for less common letters; omit special standalone
# symbols which are not intended to participate in proportional text kerning.
groups={k:list(dict.fromkeys(v)) for k,v in sorted(groups.items()) if v}
keys=list(groups)
# Determine normal representative (base letter, not accented form).
def rep(key,ls):
 if key=='alt_a':return 'uni0061.alt'
 if key=='alt_a_new':return ls[0]
 cp=int(key.split('_')[-1]);n='uni%04X'%cp
 if key.startswith('small'):n+='.sc'
 return n if n in ls else ls[0]
reps=[rep(k,groups[k]) for k in keys]
def group_info(k):
 if k.startswith('punct'):return 'punct','punct'
 if k in ('alt_a','alt_a_new'):return 'latn','lower'
 c=chr(int(k.split('_')[-1]));script='cyrl' if 'CYRILLIC' in ud.name(c,'') else 'geor' if 'GEORGIAN' in ud.name(c,'') else 'latn'
 return script,'small' if k.startswith('small') else 'upper' if c.isupper() else 'lower'
info=[group_info(k) for k in keys]
def relevant(i,j):
 a,ac=info[i];b,bc=info[j]
 if a=='punct' and b=='punct':return False
 if a!='punct' and b!='punct' and a!=b:return False
 if (ac=='small' and bc=='lower') or (ac=='lower' and bc=='small'):return False
 return True

n2class={n:i for i,k in enumerate(keys) for n in groups[k]}
# Parse original optical pair rules as a stable design seed.
origclasses={m.group(1):m.group(2).split() for m in re.finditer(r'(@k_\w+) = \[(.*?)\];',bv.design.FEA)}
seed={}
for m in re.finditer(r'pos (@k_\w+) (@k_\w+) (-?\d+);',bv.design.FEA):
 aa,bb,v=m.groups()
 for a in origclasses[aa]:
  for b in origclasses[bb]:
   if a in n2class and b in n2class:seed[(n2class[a],n2class[b])]=int(v)
def profile(f,n):
 g=f['glyf'][n];coords,ends,_=g.getCoordinates(f['glyf'])
 rows=[[],[]];start=0;edges=[]
 for end in ends:
  p=np.asarray(list(coords[start:end+1]),float);start=end+1
  if len(p)<3:continue
  q=np.roll(p,-1,axis=0)
  edges.extend(zip(p,q))
 left=np.full(len(Y),np.nan);right=np.copy(left)
 for a,b in edges:
  if a[1]==b[1]:continue
  valid=((Y>=min(a[1],b[1]))&(Y<max(a[1],b[1])))
  x=a[0]+(Y[valid]-a[1])*(b[0]-a[0])/(b[1]-a[1])
  left[valid]=np.fmin(left[valid],x);right[valid]=np.fmax(right[valid],x)
 return left,right
def geom(f,n):
 g=f['glyf'][n];coords,ends,_=g.getCoordinates(f['glyf']);c=[];start=0
 for i in ends:c.append([tuple(p) for p in coords[start:i+1]]);start=i+1
 return bv.geom_from_contours(c)
def calc_for_master(path,w,wd):
 f=TTFont(path);entries={n:profile(f,n) for ls in groups.values() for n in ls}
 # conservative class envelopes and representative text profiles
 left=[];right=[];rleft=[];rright=[]
 for i,k in enumerate(keys):
  ls=groups[k]
  L=np.stack([entries[n][0] for n in ls]);R=np.stack([entries[n][1]-f['hmtx'][n][0] for n in ls])
  left.append(np.min(np.where(np.isnan(L),np.inf,L),axis=0));right.append(np.max(np.where(np.isnan(R),-np.inf,R),axis=0))
  n=reps[i];rleft.append(entries[n][0]);rright.append(entries[n][1]-f['hmtx'][n][0])
 vals={};min_gaps={}
 # For condensed and heavy types, an optical sidebearing should not shrink
 # to the point where a letter pair becomes an accidental ligature.
 baselines=[]
 for a,b in [('H','H'),('H','N'),('n','n'),('n','h')]:
  i=n2class['uni%04X'%ord(a)];j=n2class['uni%04X'%ord(b)]
  r=rleft[j]-rright[i];r=r[np.isfinite(r)]
  if len(r):baselines.append(float(np.percentile(r,32)))
 target=float(np.median(baselines))+8;desired_min=round(30+12*(w-300)/400+max(0,100-wd)*.25)
 for i,ka in enumerate(keys):
  for j,kb in enumerate(keys):
   if not relevant(i,j) and (i,j) not in seed:continue
   gap=rleft[j]-rright[i];good=np.isfinite(gap)
   if good.sum()<4:continue
   pct=float(np.percentile(gap[good],32))
   # use a conservative optical delta; square pairs remain mostly unchanged
   if pct>target+28:v=-min(90,round((pct-target-16)*.62))
   elif pct<target-27:v=min(34,round((target-pct-17)*.40))
   else:v=0
   if (i,j) in seed:
    sv=round(seed[i,j]*wd/100);v=round((v+sv*2)/3)
   a=left[j]-right[i];valid=np.isfinite(a)
   if valid.any():
    mn=float(np.min(a[valid]));v=max(v,math.ceil(desired_min-mn))
    min_gaps[i,j]=mn+v
   if abs(v)<16 and (i,j) not in seed and min_gaps.get((i,j),100)>=desired_min+16:v=0
   vals[i,j]=max(-105,min(120,v))
 return vals,min_gaps
def write_masters():
 allvals=[];stats=[]
 clearance={}
 for phrase,delta in json.loads((ROOT/'source/spacing_corrections_06.json').read_text()).items():
  a,b=[cmap[ord(c)] for c in phrase]
  if a in n2class and b in n2class:
   ij=(n2class[a],n2class[b]);clearance[ij]=max(clearance.get(ij,0),delta)
 # Exact post-shaping review caught a small number of near pairs (one actual
 # intersection). Give the relevant classes another 22 units of clearance.
 correction_pairs=set()
 for phrase in [':З', ':Э', 'g?', 'q?', 'r?', 'rƏ', 'u?', 'v?', 'w?', 'x?', 'y?', 'z?', 'ı?', 'Ё:', 'Е:', 'г?', 'ж?', 'и?', 'к?', 'л?', 'м?', 'н?', 'п?', 'т?', 'у?', 'х?', 'ч?', 'ш?', 'ы?', 'я?']:
  a,b=[cmap[ord(c)] for c in phrase]
  if a in n2class and b in n2class:correction_pairs.add((n2class[a],n2class[b]))

 for style,w,wd,p in MASTERS:
  v,g=calc_for_master(p,w,wd)
  for ij in correction_pairs:v[ij]=v.get(ij,0)+24
  for phrase in ['v?','w?','x?','х?']:
   a,b=[cmap[ord(c)] for c in phrase]
   if a in n2class and b in n2class:
    ij=(n2class[a],n2class[b]);v[ij]=v.get(ij,0)+10
  for phrase in ['.უ','!Კ','ჟ?','ყ?']:
   a,b=[cmap[ord(c)] for c in phrase]
   if a in n2class and b in n2class:
    ij=(n2class[a],n2class[b]);v[ij]=v.get(ij,0)+32
  for ij,delta in clearance.items():v[ij]=v.get(ij,0)+delta
  allvals.append(v)
  stats.append({'master':f'{w}/{wd}','nonzero':sum(x!=0 for x in v.values()),'min_sample_ink_gap':round(min(g.values()),2)})
  print('optical',w,wd,stats[-1],flush=True)
 # identical pair skeleton across all masters so GPOS values can interpolate.
 pairs=sorted({ij for v in allvals for ij,n in v.items() if n!=0})
 print('groups',len(keys),'class pairs',len(pairs),flush=True)
 # Use the same original GSUB features, but replace GPOS kern feature and
 # anchor geometry. Split lookup by preceding class to avoid 16bit offset overflow.
 raw=bv.design.FEA
 raw=re.sub(r'feature kern \{.*?\} kern;', '',raw,flags=re.S)
 raw=re.sub(r'^@k_\w+\s*=.*?;\s*$', '',raw,flags=re.M)
 classes='\n'.join(f'@oc{i} = ['+' '.join(groups[k])+'];' for i,k in enumerate(keys))
 for (_,w,wd,p),vals in zip(MASTERS,allvals):
  f=TTFont(p,recalcTimestamp=False)
  lines=[classes,'feature kern {']
  for idx,start in enumerate(range(0,len(keys),25)):
   lines.append(f'lookup Optical{idx} {{')
   for i,j in pairs:
    if start<=i<start+25:lines.append(f'pos @oc{i} @oc{j} {vals.get((i,j),0)};')
   lines.append(f'}} Optical{idx};')
  lines.append('} kern;')
  # Recompute mark base x anchors for actual widths and y extrema in each master.
  def anchor(m):
   n=m.group(1);g=f['glyf'][n]
   return f'pos base {n} <anchor {round(f["hmtx"][n][0]/2)} {g.yMax+67}> mark @TOP <anchor {round(f["hmtx"][n][0]/2)} {g.yMin}> mark @BOTTOM;'
  text=re.sub(r'pos base (\S+) <anchor -?\d+ -?\d+> mark @TOP <anchor -?\d+ -?\d+> mark @BOTTOM;',anchor,raw)+'\n'+'\n'.join(lines)
  for tag in ['GSUB','GPOS','GDEF']:
   if tag in f:del f[tag]
  addOpenTypeFeaturesFromString(f,text)
  from layout_polish import polish
  polish(f)
  f['name'].names=[n for n in f['name'].names if n.platformID!=1]
  f.save(p)
  (ROOT/'masters'/f'kern-{w}-{wd}.fea').write_text(text)
 report={'classes':len(keys),'class_pairs':len(pairs),'masters':stats,'method':'Axis-specific sidebearing profiles every 8 font units; conservative accent envelopes; manual pairs as seeds. Interpolated GPOS pair adjustment.'}
 (ROOT/'qa/optical-kern.json').write_text(json.dumps(report,indent=2))
 ds=DesignSpaceDocument.fromfile(ROOT/'source/RivenDisplayLab.designspace')
 vf,_,_=build(ds)
 buildStatTable(vf,[{'tag':'wght','name':'Weight','ordering':0,'values':[{'value':v,'name':n,'flags':2 if v==400 else 0} for n,v in [('Light',300),('Regular',400),('Medium',500),('SemiBold',600),('Bold',700)]]},
 {'tag':'wdth','name':'Width','ordering':1,'values':[{'value':v,'name':n,'flags':2 if v==100 else 0} for n,v in [('Condensed',85),('Normal',100),('Expanded',115)]]}])
 for i,s in {1:bv.FAMILY,2:'Regular',3:'FAINI:FainiOrbit:Variable:0.4',4:bv.FAMILY,5:'Version 0.400',6:'FainiOrbit-Regular',16:bv.FAMILY,17:'Regular',25:'FainiOrbit'}.items():vf['name'].setName(s,i,3,1,0x409)
 vf['name'].names=[n for n in vf['name'].names if n.platformID!=1]
 vf['head'].fontRevision=.4;vf.recalcTimestamp=False
 from fontTools.ttLib import newTable
 avar=newTable('avar');avar.segments={a.axisTag:{-1.0:-1.0,0.0:0.0,1.0:1.0} for a in vf['fvar'].axes};vf['avar']=avar
 vf.save(ROOT/'dist/FainiOrbit-VF.ttf')
 vf.flavor='woff2';vf.save(ROOT/'dist/FainiOrbit-VF.woff2')
 print('GPOS built',len(vf['GPOS'].table.LookupList.Lookup),'lookups',flush=True)
if __name__=='__main__':write_masters()
