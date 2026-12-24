"""Construct compatible masters from Riven's project-owned polygon contours.
Corner correspondence is aligned by sequence matching; intermediate points are
inserted on existing edges, not approximated with an unrelated outline.
"""
from pathlib import Path
from copy import deepcopy
from collections import Counter
import math, json, sys
import numpy as np
from scipy.optimize import linear_sum_assignment
from shapely.geometry import Polygon, MultiPolygon
from shapely.geometry.polygon import orient
from shapely import set_precision
from shapely.ops import unary_union
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.designspaceLib import DesignSpaceDocument, AxisDescriptor, SourceDescriptor, InstanceDescriptor
from fontTools.varLib import build
from fontTools.otlLib.builder import buildStatTable
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.varLib.instancer import instantiateVariableFont
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build as design
ROOT=Path(__file__).resolve().parents[1]
OLD=ROOT/'input'
FAMILY='Faini Orbit'
STYLES=[('Light',300,-13),('Regular',400,0),('Bold',700,28)]
# Small legal marks need their own optical construction so the ring and
# letter remain separated even at the axis extremes.
from shapely.affinity import scale as geo_scale, translate as geo_translate
for c,inner in [('©','C'),('®','R')]:
 outer=design.shape('42,130 142,30 596,30 696,130 696,590 596,690 142,690 42,590',
                    '126,170 126,550 182,606 556,606 612,550 612,170 556,114 182,114')
 letter=design.get(inner)
 q=geo_scale(letter,xfact=.43,yfact=.43,origin=(0,0))
 q=geo_translate(q,xoff=369-(q.bounds[0]+q.bounds[2])/2,yoff=360-(q.bounds[1]+q.bounds[3])/2)
 design.add(c,unary_union([outer,q]),738)
ORDER=TTFont(OLD/'RivenDisplayPreview-Regular.ttf').getGlyphOrder()
OUT=ROOT/'dist'; OUT.mkdir(exist_ok=True)
MASTER=ROOT/'masters'; MASTER.mkdir(exist_ok=True)

def polys(g):
 return [orient(p,sign=-1) for p in design.iter_polys(g)]
def topo(g):return sorted(len(p.interiors) for p in polys(g))
def norm_pts(pts):
 a=np.asarray(pts,float); mn=a.min(axis=0); span=np.maximum(a.max(axis=0)-mn,1)
 return (a-mn)/span
def arc(pts):
 a=np.asarray(pts,float); seg=np.linalg.norm(np.roll(a,-1,axis=0)-a,axis=1)
 return np.r_[0,np.cumsum(seg)]/sum(seg)
def ring_pts(ring):
 pts=list(ring.coords)[:-1];out=[]
 for p in pts:
  p=(float(p[0]),float(p[1]))
  if not out or p!=out[-1]:out.append(p)
 # remove exactly collinear forward vertices. Preserve actual corners.
 changed=True
 while changed and len(out)>3:
  changed=False;result=[]
  for i,p in enumerate(out):
   a=np.array(out[i-1]);b=np.array(p);c=np.array(out[(i+1)%len(out)])
   u=b-a;v=c-b
   if abs(u[0]*v[1]-u[1]*v[0])<1e-7 and np.dot(u,v)>0:
    changed=True;continue
   result.append(p)
  out=result
 return out
def rotate(pts,i):return pts[i:]+pts[:i]
def samples(pts,t):
 a=np.asarray(pts,float); u=arc(pts); close=np.vstack([a,a[0]])
 return np.column_stack([np.interp(t,u,close[:,0]),np.interp(t,u,close[:,1])])
def align_start(ref,tar):
 # Match phase globally; using only the nearest corner fails on chamfered
 # and symmetric outlines. Compare normalized sampled footprints.
 t=np.linspace(0,1,52,endpoint=False)
 ref_s=samples(norm_pts(ref).tolist(),t)
 best=0;sc=1e9
 for i in range(len(tar)):
  p=rotate(tar,i)
  d=np.mean(np.sum((ref_s-samples(norm_pts(p).tolist(),t))**2,axis=1))
  if d<sc:sc=d;best=i
 return rotate(tar,best)
def match_vertices(ref,tar):
 # Monotone alignment of real corners in normalized bounding space.
 r=norm_pts(ref);a=norm_pts(tar);n=len(r);m=len(a)
 gap=.13
 dp=np.full((n,m),np.inf);back={};dp[0,0]=0
 def upd(i,j,v,prev):
  if i<n and j<m and v<dp[i,j]:dp[i,j]=v;back[(i,j)]=prev
 def angle(v,i):
  p=v[i]-v[i-1];q=v[(i+1)%len(v)]-v[i]
  return math.atan2(p[0]*q[1]-p[1]*q[0],np.dot(p,q))
 for i in range(n):
  for j in range(m):
   cost=dp[i,j]
   if not np.isfinite(cost):continue
   if i+1<n and j+1<m:
    aa=angle(r,i+1);bb=angle(a,j+1);diff=abs(math.atan2(math.sin(aa-bb),math.cos(aa-bb)))
    val=np.linalg.norm(r[i+1]-a[j+1])+0.04*diff
    upd(i+1,j+1,cost+val,(i,j,'m'))
   if i+1<n:upd(i+1,j,cost+gap,(i,j,'r'))
   if j+1<m:upd(i,j+1,cost+gap,(i,j,'t'))
 i=n-1;j=m-1;matches=[]
 while (i,j)!=(0,0):
  x,y,which=back[(i,j)]
  if which=='m':matches.append((i,j))
  i,j=x,y
 return [(0,0)]+list(reversed(matches))+[(n,m)]
def compatible_ring(ref,others):
 # canonical reference phase is its upper-left-most existing vertex
 ref=rotate(ref,min(range(len(ref)),key=lambda i:(-ref[i][1],ref[i][0])))
 rr=arc(ref); allrings=[ref]; transforms=[(rr,rr)]
 all_knots=list(rr[:-1])
 for tar in others:
  tar=align_start(ref,tar); tt=arc(tar);matches=match_vertices(ref,tar)
  rpar=np.array([rr[i] for i,j in matches]);tpar=np.array([tt[j] for i,j in matches])
  inv=np.interp(tt[:-1],tpar,rpar)
  all_knots.extend(inv.tolist());allrings.append(tar);transforms.append((rpar,tpar))
 # Very close aligned knots are coincident corners, not additional strokes.
 # Keep all useful breakpoints but skip rounding-identical coordinates.
 knots=sorted(set(round(k,8) for k in all_knots if k<1-1e-8))
 arrays=[]
 for pts,(rp,tp) in zip(allrings,transforms):
  arrays.append(np.rint(samples(pts,np.interp(knots,rp,tp))).astype(int))
 # Remove a knot only when a pair collapses in any master AND all masters
 # remain exactly collinear or geometrically very close to the skipped point.
 keep=list(range(len(knots)))
 def dist(a,b,c):
  v=c-a; denom=np.dot(v,v)
  if denom==0:return float(np.linalg.norm(b-a))
  return float(np.linalg.norm(b-(a+np.clip(np.dot(b-a,v)/denom,0,1)*v)))
 changed=True
 while changed and len(keep)>3:
  changed=False
  for p,i in enumerate(keep):
   if p==0:continue
   j=keep[p-1];k=keep[(p+1)%len(keep)]
   if any(np.linalg.norm(arr[i]-arr[j])<=4.1 for arr in arrays):
    if max(dist(arr[j],arr[i],arr[k]) for arr in arrays)<=10.0:
     keep.pop(p);changed=True;break
 return [[tuple(map(int,arr[i])) for i in keep] for arr in arrays]
def assign(ref,tar):
 # match disjoint components by centroid, area, and hole count.
 cost=np.array([[a.centroid.distance(b.centroid)+60*abs(math.log(max(b.area,1)/max(a.area,1)))+(0 if len(a.interiors)==len(b.interiors) else 100000) for b in tar] for a in ref])
 r,c=linear_sum_assignment(cost)
 return [tar[j] for i,j in sorted(zip(r,c))]
def assign_holes(ref,tar):
 if not ref:return []
 a=[Polygon(x) for x in ref];b=[Polygon(x) for x in tar]
 cost=np.array([[p.centroid.distance(q.centroid)+40*abs(math.log(max(q.area,1)/max(p.area,1))) for q in b] for p in a]);r,c=linear_sum_assignment(cost)
 return [tar[j] for i,j in sorted(zip(r,c))]
def contours(geom_list):
 ref=polys(geom_list[1])
 if not ref:return [[],[],[]]
 other=[assign(ref,polys(geom_list[i])) for i in [0,2]]
 result=[[],[],[]]
 for j,p in enumerate(ref):
  pp=[other[0][j],other[1][j]]
  rings=[(p.exterior,[x.exterior for x in pp])]
  rh=list(p.interiors);matched=[assign_holes(rh,list(x.interiors)) for x in pp]
  for idx,ring in enumerate(rh):rings.append((ring,[matched[0][idx],matched[1][idx]]))
  for r,rs in rings:
   comp=compatible_ring(ring_pts(r),[ring_pts(x) for x in rs])
   for pos,idx in enumerate([1,0,2]):result[idx].append(comp[pos])
 return result
def glyph_from_contours(cont,keep_closing=False):
 p=TTGlyphPen(None,outputImpliedClosingLine=keep_closing)
 for pts in cont:
  if len(pts)<3:continue
  p.moveTo(pts[0])
  for q in pts[1:]:p.lineTo(q)
  p.closePath()
 return p.glyph()
def geom_from_contours(cont):
 # Nested rings (e.g. © and ®) require even-odd filling. Reject overlap
 # or self-intersection before combining, rather than subtracting a hole
 # from the union of all outers and losing interior components.
 rings=[]
 for r in cont:
  a=sum(x*yy-xx*y for (x,y),(xx,yy) in zip(r,r[1:]+r[:1]))
  if len(set(map(tuple,r)))<3 or abs(a)<1:return None
  p=Polygon(r)
  if not p.is_valid:return None
  rings.append(p)
 for i,p in enumerate(rings):
  for q in rings[i+1:]:
   if p.boundary.crosses(q.boundary):return None
 g=Polygon()
 for p in rings:g=g.symmetric_difference(p)
 return g if g.is_valid else None
def interpolate(a,b,t):
 return [[(round(x*(1-t)+u*t),round(y*(1-t)+v*t)) for (x,y),(u,v) in zip(p,q)] for p,q in zip(a,b)]
def valid_morph(cont,base_signature):
 # Reject any intermediate topology change (self intersection, closed counter).
 for i in range(2):
  for t in [0,.125,.25,.375,.5,.625,.75,.875,1]:
   c=interpolate(cont[i],cont[i+1],t);g=geom_from_contours(c)
   if g is None or topo(g)!=base_signature:return False
 return True
def optical_weight_geometry(g,adv,d,n):
 if n!='uni016E.sc':return design.weight_geometry(g,adv,d,n)
 pp=sorted(polys(g),key=lambda p:p.centroid.y)
 if len(pp)!=2:return design.weight_geometry(g,adv,d,n)
 body,ring=pp
 q,aw=design.weight_geometry(body,adv,d,n)
 accent,_=design.weight_geometry(ring,0,round(d*.4),n)
 accent=geo_translate(accent,xoff=aw/2-(accent.bounds[0]+accent.bounds[2])/2)
 return unary_union([q,accent]),aw
def choose_geometry(n,g):
 base=set_precision(g,1,mode='valid_output');sig=topo(base)
 wanted=[-13,0,28]
 result=[];advs=[]
 for d in wanted:
  q,adv=optical_weight_geometry(g,design.A[n],d,n)
  q=set_precision(q,1,mode='valid_output') if not q.is_empty else q
  while topo(q)!=sig and d!=0:
   d+=1 if d<0 else -1
   q,adv=optical_weight_geometry(g,design.A[n],d,n)
   q=set_precision(q,1,mode='valid_output') if not q.is_empty else q
  result.append(q);advs.append(adv)
 return result,advs
def prepare(existing=None):
 shapes=[];fallbacks=[];point_count=0;frozen=[]
 for ix,n in enumerate(ORDER[1:]):
  if existing and n in existing:
   shapes.append(existing[n]);point_count+=sum(map(len,existing[n][1][1]));continue
  g=design.G[n]
  if g.is_empty:shapes.append((n,[[],[],[]],[design.A[n]]*3));continue
  gg,advs=choose_geometry(n,g);sig=topo(gg[1])
  cont=contours(gg)
  if not valid_morph(cont,sig):
   # Reduce the span, keeping the reference weight exact. Correct difficult
   # joins where stroke expansion would otherwise collapse a counter.
   found=False
   for factor in [.85,.70,.55,.40,.25,.10]:
    ng=[];na=[]
    for d in [-13,0,28]:
     q,adv=optical_weight_geometry(g,design.A[n],round(d*factor),n)
     ng.append(set_precision(q,1,mode='valid_output'));na.append(adv)
    if any(topo(q)!=sig for q in ng):continue
    cc=contours(ng)
    if valid_morph(cc,sig):
     cont,advs=cc,na;fallbacks.append([n,factor]);found=True;break
   if not found:
    # Last-resort exception: keep the exact default outline; records are
    # exposed so a type designer can resolve these manually before release.
    cont=contours([gg[1],gg[1],gg[1]]);advs=[advs[1]]*3;frozen.append(n)
  shapes.append((n,cont,advs));point_count+=sum(map(len,cont[1]))
  if ix%100==0:print('compatible',ix,'/',len(ORDER),flush=True)
 print('total points',point_count,'reduced range',len(fallbacks),'fixed shapes',len(frozen),flush=True)
 (ROOT/'qa/compatibility.json').write_text(json.dumps({'glyphs':len(ORDER),'point_count':point_count,'reduced_range':fallbacks,'fixed_shapes':frozen},indent=2))
 return shapes
def master_name(font,style):
 names={1:FAMILY if style in ['Regular','Bold'] else FAMILY+' '+style,2:style if style in ['Regular','Bold'] else 'Regular',3:f'FAINI:{FAMILY}:{style}:0.7',4:f'{FAMILY} {style}',5:'Version 0.700',6:f'FainiOrbit-{style}',16:FAMILY,17:style}
 for nid,val in names.items():
  font['name'].setName(val,nid,3,1,0x409)
 font['head'].fontRevision=.7
 font['name'].names=[n for n in font['name'].names if n.platformID!=1]
 font.recalcTimestamp=False
def width_outline(cont,factor,half_stem,correction=1.0):
 result=[]
 for ring in cont:
  p=np.asarray(ring,float);out=[]
  for i,(x,y) in enumerate(p):
   # Skip inserted zero-length edges when calculating the corner normal.
   prev=next((p[(i-j)%len(p)] for j in range(1,len(p)) if np.linalg.norm(p[i]-p[(i-j)%len(p)])>1e-6),p[i])
   nxt=next((p[(i+j)%len(p)] for j in range(1,len(p)) if np.linalg.norm(p[(i+j)%len(p)]-p[i])>1e-6),p[i])
   u=p[i]-prev;v=nxt-p[i];u=u/max(np.linalg.norm(u),1);v=v/max(np.linalg.norm(v),1)
   a=np.array([-u[1],u[0]]);b=np.array([-v[1],v[0]])
   denom=max(.35,1+float(np.dot(a,b)));nx=np.clip((a[0]+b[0])/denom,-1.5,1.5)
   out.append((round(x*factor+(1-factor)*half_stem*nx*correction),int(y)))
  result.append(out)
 return result
def width_masters(shapes):
 # A width axis changes both sidebearings and actual outlines; the normal
 # correction compensates horizontal stem thickness, avoiding simple CSS stretch.
 mappings={};limited=[];checks=0
 for n,cont,advs in shapes:
  if not cont[1]:
   mappings[n]={wd:([[],[],[]],[round(a*wd/100) for a in advs]) for wd in [85,100,115]};continue
  ref=geom_from_contours(cont[1]);sig=topo(ref)
  okay=False
  for span in [1,.85,.7,.5,.25,0]:
   for correction in ([0,.15,.4,.7,1] if n in (set(design.NUMERIC_NAMES)|design.CURRENCY_NEW|design.TECH_NEW|{'uni1EBA.sc','uni1EC8.sc','uni1ECE.sc','uni1EDE.sc','uni1EEC.sc','uni1EE6.sc','uni20B0','uni0E3F'}) else [1,.7,.4,.15,0]):
    done={}
    for wd in [85,100,115]:
     eff=1+(wd/100-1)*span
     if wd==100:cs=cont
     else:
      cs=[]
      for c,h,adv in zip(cont,[39,52,79],advs):
       cc=width_outline(c,eff,h,correction)
       shift=round((wd/100-eff)*adv/2)
       cs.append([[(x+shift,y) for x,y in r] for r in cc])
     done[wd]=(cs,[round(a*wd/100) for a in advs])
    okay=True
    for w0,w1 in [(85,100),(100,115)]:
     for wi in range(2):
      for t in [0,.5,1]:
       a=interpolate(done[w0][0][wi],done[w0][0][wi+1],t)
       b=interpolate(done[w1][0][wi],done[w1][0][wi+1],t)
       for q in [0,.5,1]:
        checks+=1
        g=geom_from_contours(interpolate(a,b,q))
        if g is None or topo(g)!=sig:okay=False;break
       if not okay:break
      if not okay:break
     if not okay:break
    if okay:break
   if okay:break
  if not okay:raise ValueError('width topology failure '+n)
  if correction<1 or span<1:limited.append([n,correction,span])
  mappings[n]=done
 (ROOT/'qa/width-compatibility.json').write_text(json.dumps({'glyphs':len(shapes),'geometry_checks':checks,'reduced_stem_compensation':limited},indent=2))
 print('width geometry checks',checks,'reduced compensation',len(limited),flush=True)
 return mappings
def width_layout(font,fac):
 # Scale horizontal positioning values (not vertical accent anchors).
 for l in font['GPOS'].table.LookupList.Lookup:
  if l.LookupType==2:
   for st in l.SubTable:
    if st.Format==2:
     for r in st.Class1Record:
      for c in r.Class2Record:
       for vr in [c.Value1,c.Value2]:
        if vr:
         for field in ['XAdvance','XPlacement']:
          if hasattr(vr,field):setattr(vr,field,round(getattr(vr,field)*fac))
  elif l.LookupType==4:
   for st in l.SubTable:
    for r in st.MarkArray.MarkRecord:
     if r.MarkAnchor:r.MarkAnchor.XCoordinate=round(r.MarkAnchor.XCoordinate*fac)
    for r in st.BaseArray.BaseRecord:
     for a in r.BaseAnchor:
      if a:a.XCoordinate=round(a.XCoordinate*fac)
def build_all(shapes):
 mappings=width_masters(shapes)
 ds=DesignSpaceDocument()
 ax=AxisDescriptor();ax.name='Weight';ax.tag='wght';ax.minimum=300;ax.default=400;ax.maximum=700;ds.addAxis(ax)
 ax=AxisDescriptor();ax.name='Width';ax.tag='wdth';ax.minimum=85;ax.default=100;ax.maximum=115;ds.addAxis(ax)
 for i,(style,w,d) in enumerate(STYLES):
  for wd in [85,100,115]:
   f=TTFont(OLD/f'RivenDisplayPreview-{style}.ttf',recalcTimestamp=False)
   master_name(f,style)
   fac=wd/100;f['OS/2'].usWidthClass={85:4,100:5,115:6}[wd]
   for n,_,_ in shapes:
    cont,adv=mappings[n][wd];g=glyph_from_contours(cont[i],keep_closing=n in ('uni1EB2.sc','uni1EB4.sc','uni25B2','uni25B3'));f['glyf'][n]=g;g.recalcBounds(f['glyf'])
    f['hmtx'][n]=(adv[i],getattr(g,'xMin',0))
   if wd!=100:
    from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
    g=f['glyf']['.notdef'];g.coordinates=GlyphCoordinates([(round(x*fac),y) for x,y in g.coordinates]);g.recalcBounds(f['glyf']);aw,_=f['hmtx']['.notdef'];f['hmtx']['.notdef']=(round(aw*fac),g.xMin)
    width_layout(f,fac)
   if w==700 and wd==85:
    # Old Yen glyph retained; a little extra advance protects it next to
    # full-height tabular digits at the heaviest condensed master.
    aw,lsb=f['hmtx']['uni00A5'];f['hmtx']['uni00A5']=(aw+12,lsb)
   from optical_marks_07 import apply_master
   apply_master(f,w,wd)
   path=MASTER/f'RivenDisplayLab-{style}-{wd}.ttf'
   if '--preserve-positioning' in sys.argv:
    prev=TTFont(path,recalcTimestamp=False)
    f['GPOS']=deepcopy(prev['GPOS'])
    base_gdef=deepcopy(prev['GDEF'])
    extra=getattr(f['GDEF'].table,'GlyphClassDef',None)
    if extra:
     for n,cls in extra.classDefs.items():
      if n not in base_gdef.table.GlyphClassDef.classDefs:base_gdef.table.GlyphClassDef.classDefs[n]=cls
    f['GDEF']=base_gdef
    # The four redesigned side carons have new ink extents and advance
    # widths. Recenter combining-mark anchors; other layout remains unchanged.
    polished={'uni013D','uni010F','uni013E','uni0165'}
    for lookup in f['GPOS'].table.LookupList.Lookup:
     for sub in lookup.SubTable:
      t=getattr(sub,'ExtSubTable',sub)
      if not getattr(t,'BaseCoverage',None):continue
      for n in polished.intersection(t.BaseCoverage.glyphs):
       rec=t.BaseArray.BaseRecord[t.BaseCoverage.glyphs.index(n)].BaseAnchor
       glyph=f['glyf'][n];glyph.recalcBounds(f['glyf'])
       for a,y in zip(rec,(glyph.yMax+67,glyph.yMin)):
        if a:a.XCoordinate=round(f['hmtx'][n][0]/2);a.YCoordinate=round(y)
    from layout_polish import polish
    polish(f)
   f.save(path)
   s=SourceDescriptor();s.path=str(path);s.name=style+str(wd);s.familyName=FAMILY;s.styleName=style;s.location={'Weight':w,'Width':wd}
   if w==400 and wd==100:s.copyInfo=True;s.copyLib=True;s.copyFeatures=True
   ds.addSource(s)
 for wd,widthname in [(85,'Condensed'),(100,''),(115,'Expanded')]:
  for style,w in [('Light',300),('Regular',400),('Medium',500),('SemiBold',600),('Bold',700)]:
   sn=' '.join(x for x in [widthname,style] if x)
   s=InstanceDescriptor();s.name=sn;s.familyName=FAMILY;s.styleName=sn;s.location={'Weight':w,'Width':wd};ds.addInstance(s)
 designspace=ROOT/'source/RivenDisplayLab.designspace';ds.write(designspace)
 vf,_,_=build(ds)
 buildStatTable(vf,[{'tag':'wght','name':'Weight','ordering':0,'values':[{'value':v,'name':n,'flags':2 if v==400 else 0} for n,v in [('Light',300),('Regular',400),('Medium',500),('SemiBold',600),('Bold',700)]]},
 {'tag':'wdth','name':'Width','ordering':1,'values':[{'value':v,'name':n,'flags':2 if v==100 else 0} for n,v in [('Condensed',85),('Normal',100),('Expanded',115)]]}])
 vf['name'].setName(FAMILY,1,3,1,0x409);vf['name'].setName('Regular',2,3,1,0x409)
 vf['name'].setName(FAMILY,4,3,1,0x409);vf['name'].setName('FainiOrbit-Regular',6,3,1,0x409)
 vf['name'].setName('FAINI:FainiOrbit:Variable:0.7',3,3,1,0x409)
 vf['name'].setName('Version 0.700',5,3,1,0x409);vf['name'].setName('FainiOrbit',25,3,1,0x409)
 vf['name'].names=[n for n in vf['name'].names if n.platformID!=1]
 vf['head'].fontRevision=.7;vf.recalcTimestamp=False
 from fontTools.ttLib import newTable
 avar=newTable('avar');avar.segments={a.axisTag:{-1.0:-1.0,0.0:0.0,1.0:1.0} for a in vf['fvar'].axes};vf['avar']=avar
 vf.save(OUT/'FainiOrbit-VF.ttf')
 vf.flavor='woff2';vf.save(OUT/'FainiOrbit-VF.woff2')
 print('variable tables',vf.keys(),'axes',[(a.axisTag,a.minValue,a.defaultValue,a.maxValue) for a in vf['fvar'].axes])
if __name__=='__main__':
 prepare_cache=ROOT/'qa/shapes.json'
 existing={n[0]:n for n in json.loads(prepare_cache.read_text())} if '--reuse' in sys.argv and prepare_cache.exists() else None
 if existing:
  changed=ROOT/'source'/'rebuild_glyphs_07.json'
  if changed.exists():
   for name in json.loads(changed.read_text()):existing.pop(name,None)
 shapes=prepare(existing);prepare_cache.write_text(json.dumps(shapes))
 build_all(shapes)
