"""Optically restore air to tight diaeresis and upper tone stacks.
Operate on compatible 0.8 static source masters, before varLib.
Do not change advance widths or maximum glyph heights. Only mark outline points
move, preserving ring topology, correspondence and true font metrics.
"""
import re, unicodedata as ud
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from shapely.geometry import Polygon
from math import tan,radians
def semantic(n):
    m=re.match(r'^uni([0-9A-Fa-f]{4,6})(?:\.(?:sc|alt))?$',n)
    if not m:return ''
    return ud.normalize('NFD',chr(int(m[1],16)))[1:]
def kind(n):
    s=semantic(n)
    if n.endswith('.sc') and '\u0309' in s: return None
    if s=='\u0308' or n=='uni0308':return 'dots'
    if s=='\u0303':return 'tilde'
    if len(s)==2 and s[0] in ('\u0302','\u0306') and s[1] in ('\u0300','\u0301','\u0303','\u0309'):
        return 'stack'
    return None

def apply_optical_09(f,italic):
    shear=tan(radians(12)) if italic else 0
    gtbl=f['glyf'];changed=[]
    for n in f.getGlyphOrder():
        k=kind(n)
        if not k: continue
        g=gtbl[n]
        if g.isComposite(): continue # a .ui reference inherits the corrected outline
        g.expand(gtbl)
        if g.numberOfContours<=0: continue
        pts=[(x-shear*y,y) for x,y in g.coordinates]
        rings=[];start=0
        for stop in g.endPtsOfContours:
            p=Polygon(pts[start:stop+1]);rings.append((range(start,stop+1),p));start=stop+1
        outer=[(i,p) for i,(_,p) in enumerate(rings) if not p.exterior.is_ccw]
        if k=='dots':
            if len(outer)<(2 if n=='uni0308' else 3): continue
            marks=sorted(outer,key=lambda v:v[1].centroid.y)[-2:]
            marks.sort(key=lambda v:v[1].centroid.x);a,b=(p for i,p in marks)
            if abs(a.centroid.y-b.centroid.y)>8: continue
            low=0
            if n!='uni0308':
                body=[p for i,p in outer if i not in [j for j,p in marks]]
                if not body: continue
                low=max(0,max(p.bounds[3] for p in body)+34-min(a.bounds[1],b.bounds[1]))
            # Preserve both centers, so the diaeresis remains centered without
            # introducing overhangs, optimize dot width only when necessary.
            gap=b.bounds[0]-a.bounds[2]
            fx=max(.58,1-max(0,42-gap)/((a.bounds[2]-a.bounds[0]+b.bounds[2]-b.bounds[0])/2))
            for i,p in marks:
                cx=(p.bounds[0]+p.bounds[2])/2;top=p.bounds[3];h=top-p.bounds[1]
                fy=max(.65,1-low/h)
                for j in rings[i][0]:
                    x,y=pts[j];pts[j]=(cx+(x-cx)*fx,top+(y-top)*fy)
        else:
            if len(outer)<(3 if k=='stack' else 2):continue
            i,p=max(outer,key=lambda v:v[1].centroid.y)
            body=max((q for j,q in outer if j!=i),key=lambda q:q.centroid.y)
            # A visible air gap, retaining highest point and avoiding any
            # increase in font-wide ascent. Tilde and circumflex may overlap
            # horizontally; measured vertical clearance is intentionally
            # stricter than nearest geometric distance.
            current=p.bounds[1]-body.bounds[3];low=max(0,34-current)
            if not low:continue
            top=p.bounds[3];h=top-p.bounds[1]
            fy=max(.68,1-low/h)
            # Hole contour(s) in a closed-hook mark transform with parent.
            indices=[i]+[j for j,(_,q) in enumerate(rings) if j!=i and p.covers(q)]
            for jj in indices:
                for j in rings[jj][0]:
                    x,y=pts[j];pts[j]=(x,top+(y-top)*fy)
        new=GlyphCoordinates([(round(x+shear*y),round(y)) for x,y in pts])
        if new==g.coordinates:continue
        # Ensure no accidental collapsed consecutive points and leave all real
        # winding/order relationships intact. Assertions permit deterministic QA.
        before=g.coordinates
        ns=[]
        for rr,p in rings:
            after=Polygon([new[j] for j in rr])
            if not after.is_valid or after.exterior.is_ccw!=p.exterior.is_ccw:
                raise ValueError((n,'point topology',italic))
            ns.append(after)
        g.coordinates=new;g.recalcBounds(gtbl)
        # Existing LSB changed only if outer ink starts at a narrow accent.
        f['hmtx'][n]=(f['hmtx'][n][0],g.xMin);changed.append(n)
    return changed
