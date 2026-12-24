"""Faini Orbit: authored optical outlines for the nine weight × width masters.
Call apply_master(font, weight, width) after constructing a master's glyf
outlines and before saving it, compiling variable data or measuring kerning.
This code is idempotent and adds one unencoded, referenced contour component.
"""
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.recordingPen import DecomposingRecordingPen

SIDE = {'Ľ':'L','ď':'d','ľ':'l','ť':'t'}
# A hook above plain Y or above a circumflex; anchor is tuned in em units.
HOOKS = {'uni1EC2.sc': ('uni00CA.sc',32), 'uni1ED4.sc': ('uni00D4.sc',32),
         'uni1EF6.sc': ('uni0059.sc',0)}
SIDE_COMPONENT = 'caron.side'
def path(p, xy):
    p.moveTo(xy[0])
    for point in xy[1:]:
        p.lineTo(point)
    p.closePath()

def make(xy):
    p=TTGlyphPen(None)
    path(p,xy)
    return p.glyph()

def point_width(f, n, at):
    # Right hand ink edge of the vertical stem at the accent height (not
    # the bbox edge of an L foot or the neighbouring arm of lowercase t).
    g=f['glyf'][n]; cs, end, flags=g.getCoordinates(f['glyf']); hits=[]; start=0
    for stop in end:
        rr=cs[start:stop+1];start=stop+1
        for (x,y),(xx,yy) in zip(rr,rr[1:]+rr[:1]):
            if min(y,yy)<at<=max(y,yy) and y!=yy:
                hits.append(x+(at-y)*(xx-x)/(yy-y))
    if not hits: raise ValueError((n,at,'no stem edge'))
    return max(hits)

def setg(f,n,g,adv):
    f['glyf'][n]=g; g.recalcBounds(f['glyf'])
    f['hmtx'][n]=(round(adv),g.xMin)

def apply_master(f, w, wd):
    t={300:-1,400:0,700:1}[w]
    fac=wd/100
    order=f.getGlyphOrder()
    # Compact cut wedge; its top and terminal differ from the typeface's
    # comma and curved quotation mark. It thickens in Bold without expanding
    # sideways into the ascender. One consistent component in all four letters.
    xy=[(0,0),(36+5*t,0),(78+8*t,83),(78+8*t,143+4*t),
        (18-2*t,143+4*t),(18-2*t,79)]
    if SIDE_COMPONENT not in order: f.setGlyphOrder([*order,SIDE_COMPONENT])
    setg(f,SIDE_COMPONENT,make([(round(x*fac),y) for x,y in reversed(xy)]),0)
    cmap=f.getBestCmap(); glyf=f['glyf']
    for ch,bas in SIDE.items():
        n, b=cmap[ord(ch)],cmap[ord(bas)]
        yg=(727 if ch=='ť' else 720)-glyf[SIDE_COMPONENT].yMax
        right=point_width(f,b,610)
        gap=round((44 if ch=='ť' else 48)*fac)
        x=round(right+gap)
        p=TTGlyphPen(f.getGlyphSet())
        p.addComponent(b,(1,0,0,1,0,0))
        p.addComponent(SIDE_COMPONENT,(1,0,0,1,x,yg))
        adv=max(f['hmtx'][b][0],x+glyf[SIDE_COMPONENT].xMax+round(34*fac))
        setg(f,n,p.glyph(),adv)
    for n,(b,offset) in HOOKS.items():
        gb=glyf[b]; gb.recalcBounds(glyf); adv=f['hmtx'][b][0]
        # Draw the hook with an open throat. Avoid expanding a reduced copy
        # of a filled buffer, which closed the aperture in the earlier fonts.
        raised=(offset!=0)
        mark_w=(117 if raised else 131)*fac
        mark_h=95 if raised else 118
        left=(gb.xMin+gb.xMax)/2+offset*fac-mark_w/2
        # The base circumflex of a heavy small cap can sit only 2 units
        # above the letter. Match the other weights' optical clearance instead
        # of letting antialiasing weld it to the cap at screen sizes.
        gaplift=0
        source_rings=[]
        gcoords,ends,_=gb.getCoordinates(glyf); start=0
        for end in ends:
            source_rings.append(list(gcoords[start:end+1]));start=end+1
        if raised:
            mark_idx=max(range(len(source_rings)),key=lambda i:min(y for x,y in source_rings[i]))
            circum=source_rings[mark_idx]
            body_top=max(y for i,rr in enumerate(source_rings) if i!=mark_idx for x,y in rr)
            gaplift=max(0,34-(min(y for x,y in circum)-body_top))
            source_rings[mark_idx]=[(x,y+gaplift) for x,y in circum]
        bottom=gb.yMax+gaplift+(24 if raised else 31)
        # Each vertex is an intentional corner. Only the interior shoulder and
        # terminal change weight, so all weight/width masters share the same
        # phase while the mark gains ink across both the stack sizes.
        a=2*t if t<0 else 4*t
        hook=[(0,84),(17,100),(75,100),(100,79),(100,52),
              (63+a,25),(63+a,0),(37-a,0),(37-a,35),
              (74-a,63),(74-a,71-a),(67,78-a),(29+a,78-a),
              (21+a,70-a),(21+a,61),(0,61)]
        # Start on the top-left vertex with real incoming/outgoing edges.
        hook=hook[1:]+hook[:1]
        p=TTGlyphPen(None)
        for ring in source_rings: path(p,ring)
        path(p,[(round(left+x/100*mark_w),round(bottom+y/100*mark_h)) for x,y in hook])
        setg(f,n,p.glyph(),adv)
