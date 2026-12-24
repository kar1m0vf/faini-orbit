"""Authored angular cursive forms for Faini Orbit 0.8. All geometry derives from
this project's own nine upright masters. Call once on a fresh master *before*
its global slant, kerning/anchor transformations, and LSB recalculation.
Advances are deliberately retained. No dependencies outside fontTools/stdlib.
"""
import unicodedata
from fontTools.pens.ttGlyphPen import TTGlyphPen

def _cont(g):
    p=0; result=[]
    for e in g.endPtsOfContours:
        result.append([tuple(x) for x in g.coordinates[p:e+1]]);p=e+1
    return result

def _make(cs):
    pen=TTGlyphPen(None)
    for c in cs:
        c=[(round(x),round(y)) for x,y in c]
        pen.moveTo(c[0])
        for pt in c[1:]: pen.lineTo(pt)
        pen.closePath()
    return pen.glyph()

def _bounds_X(cs):
    allx=[x for contour in cs for x,_ in contour]
    return min(allx),max(allx)

def _latin(c,cs,adv,ogonek=False,bar=False):
    p=cs[0]
    if c=='f':
        # A true descending f. The bottom bends back, rather than ending with
        # an upright stem trimmed to the baseline. Echo the hook at the top.
        right,left=p[8][0],p[11][0]
        thick=right-left; ceiling=p[0][1]
        x0=max(14,left-round(thick*.82)); pos=left-(right-left)*.21
        outer=p[:2]+[(p[2][0]-thick*.27,p[2][1])]+p[3:7]+[(p[7][0]-thick*.28,p[7][1])]+[p[8],
            (right,-67), (left+thick*.26,-159), (x0,-159),
            (x0+thick*.26,-159+thick*.63),(pos,-159+thick*.63),
            (left,-34)]+p[12:]
        return [outer]+cs[1:]
    if c=='a':
        # Lower right branch is a separate exit stroke: unlike the upright
        # form, the bowl's baseline no longer doubles as a chopped-off stem.
        # The Polish ogonek is an integral continuation of the baseline.
        r=p[4][0]; inner=p[6][0]
        w=max(40,r-p[3][0]); outer=p[:5]+[(r,88),
            (r+w*.23,55),(r+w*.35,55), (r+w*.09,3),
            (r-w*.35,3),(r-w*.62,36),(inner,0)]+p[7:]
        return [outer]+cs[1:]
    if c=='g':
        # Return stroke folded back on itself, open on top; no closed-loop
        # lower bowl that could be misread as 8 at display size.
        w=p[1][0]-p[8][0]; left=p[6][0]; bot=p[3][1]; top=p[7][1]
        end=left+w*.44; tip=min(top+w*.46,p[11][1]-16)
        outer=p[:4]+[(end+w*.74,bot),(end,bot+w*.55),
            (end,top+(tip-top)*.43),(end+w*.43,tip),
            (end+w*.43,top+(tip-top)*.25),(end+w*.63,top)]+p[7:]
        return [outer]+cs[1:]
    if c=='r':
        # Open the shoulder with a rising cut, making its exit a chisel,
        # rather than a rectangular amputated crossbar.
        w=p[1][0]-p[0][0]; end=p[4][0]; top=p[4][1]; bot=p[5][1]
        outer=p[:4]+[(end-w*.45,top),(end,top-w*.27),
            (end-w*.26,bot),(end-w*.51,bot+w*.13)]+p[6:]
        return [outer]+cs[1:]
    if c=='t':
        # The short ascending nib and returning raised foot share an angle.
        # tbar has four extra knots before the foot and four after the foot.
        k=4 if bar else 0; w=p[1][0]-p[0][0]; t=p[0][1]; end=p[8+k][0]
        outer=[(p[0][0],t-w*.40),(p[0][0]+w*.54,t),p[1]]+p[2:8+k]+[
            (end-w*.32,p[8+k][1]),(end,p[8+k][1]+w*.25),
            (end,p[9+k][1]+w*.52),(end-w*.48,p[9+k][1])]+p[10+k:]
        return [outer]+cs[1:]
    raise ValueError(c)

def _fit(cs,lo,hi):
    a,b=_bounds_X(cs); scale=(hi-lo)/(b-a)
    return [[(lo+(x-a)*scale,y) for x,y in c] for c in cs]

def _cyr(base,src,dst):
    lo,hi=_bounds_X(dst)
    cs=_fit(src,lo,hi);p=cs[0]
    if base in ('п','т'):
        # Rounded written starts are resolutely angular in this design.
        # Give the final downstroke a forward-facing nib of its own.
        i=6 if base=='п' else 9
        end=p[i][0]; inside=p[i+1][0]; w=end-inside
        p=p[:i]+[(end,0),(inside+w*.48,0),(inside,w*.38)]+p[i+2:]
        return [p]+cs[1:]
    if base=='и':
        w=p[1][0]-p[0][0]; end=p[9][0]
        p=p[:1]+[(p[1][0],p[1][1]-w*.42)]+p[2:9]+[
            (end,0),(end-w*.50,0),(end-w*.72,w*.25),(end-w,0)]+p[10:]
        return [p]+cs[1:]
    return cs

def apply_italic_forms(font,weight=None,width=None):
    """Replace primary lowercase forms and their encoded accent families;
    returns names altered directly. Composite derivatives resolve through their
    bases. Stylistic sets, uppercase and genuine small caps are untouched."""
    glyf=font['glyf']; cm=font.getBestCmap(); metrics=font['hmtx']
    src={c:_cont(glyf[cm[ord(c)]]) for c in 'agfrtnmuдптиа'}
    cyr={'д':_latin('g',src['g'],metrics[cm[ord('g')]][0]),
         'п':src['n'],'и':src['u'],'т':src['m']}
    changed=[]
    for cp,n in cm.items():
        s=chr(cp); b=unicodedata.normalize('NFD',s)[0]
        if s=='ŧ':b='t'
        if b not in 'afgrtадпти':continue
        if glyf[n].isComposite():continue
        cs=_cont(glyf[n]); adv=metrics[n][0]
        if b in cyr:
            k=len(src[b])
            contours=_cyr(b,cyr[b],cs[:k])+cs[k:]
        else:
            contours=_latin('a' if b=='а' else b,cs,adv,s=='ą',s=='ŧ')
        glyph=_make(contours)
        glyf[n]=glyph;glyph.recalcBounds(glyf)
        metrics[n]=(adv,glyph.xMin)
        changed.append(n)
    return changed
