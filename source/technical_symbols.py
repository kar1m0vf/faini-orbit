"""Original technical symbols on Faini Orbit's 1000 UPM chamfered design grid.
The goal is mathematical/UI text coverage, not a full OpenType MATH engine.
All outlines are geometric constructions or derived from our own stems.
"""
from shapely.geometry import Polygon,box
from shapely.affinity import scale,translate,rotate
from shapely.ops import unary_union

# Numeric-width operators live in the same rhythmic cell as the tabular digits.
TECH_TABULAR=set('≈≃≅≡∝∧∨∀∃∈∉∅∩∪⊂⊃⊆⊇⊕⊖⊗⊙∴∵∥⊥∠□■○●△▲▽▼◇◆')
def add_technical_symbols(ns):
    add,get,width,shape,stroke,centered=map(ns.__getitem__,('add','get','width','shape','stroke','centered'))
    original=set(ns['cmap'])
    def p(s):return shape(s)
    def separate(s):return p(s)
    def poly(c,adv,*rings):
        if ord(c) not in original:add(c,shape(*rings),adv)
    def put(c,geom,adv=None):
        if ord(c) in original:return
        a=width('0') if adv is None else adv
        add(c,centered(geom,a),a)
    def mirror(g,x=0):return scale(g,xfact=-1,yfact=1,origin=(x,0))
    def move(g,x=0,y=0):return translate(g,xoff=x,yoff=y)
    def fit(g,w,h):
        x0,y0,x1,y1=g.bounds;k=min(w/(x1-x0),h/(y1-y0))
        return scale(g,xfact=k,yfact=k,origin=(0,0))
    def center_y(g,y):
        a,b,c,d=g.bounds
        return move(g,y=y-(b+d)/2)
    def octagon(w=520,h=520,cut=85):
        return p(f'{cut},0 {w-cut},0 {w},{cut} {w},{h-cut} {w-cut},{h} {cut},{h} 0,{h-cut} 0,{cut}')
    def dot(x,y,size=88):
        return move(octagon(size,size,18),x-size/2,y-size/2)
    # The tilde is angular like the family's existing diacritic, with
    # comfortable separation between double wavy strokes at bold sizes.
    wave=p('0,15 95,105 187,105 286,50 369,50 464,134 464,30 392,-39 273,-39 175,16 105,16 0,-72')
    put('≈',unary_union([move(wave,y=225),move(wave,y=433)]))
    put('≃',unary_union([move(wave,y=418),box(0,180,464,264)]))
    put('≅',unary_union([move(wave,y=510),box(0,320,464,396),box(0,130,464,206)]))
    put('≡',unary_union([box(0,115,500,199),box(0,318,500,402),box(0,521,500,605)]))
    # Long relation strokes are kept separate from the glyph's diagonal.
    put('∧',p('0,117 210,581 300,581 510,117 402,117 255,459 108,117'))
    put('∨',scale(get('∧'),xfact=1,yfact=-1,origin=(0,349)))
    # A and E from the family's own geometric concepts: universal and
    # existential quantifiers have their own cap-like vertical proportions.
    put('∀',scale(fit(get('A'),500,580),xfact=1,yfact=-1,origin=(0,290)))
    put('∃',center_y(mirror(fit(get('E'),500,580)),350))
    # Element and set inclusion, not simple E/C aliases: half-open bowl plus
    # central bar, versus a larger empty set bracket.
    element=p('120,90 488,90 488,182 154,182 92,244 92,314 411,314 411,402 92,402 92,472 154,534 488,534 488,626 120,626 0,506 0,210')
    put('∈',element)
    put('∉',unary_union([element,stroke([(110,44),(405,676)],75)]))
    cup=p('0,589 102,589 102,215 187,132 323,132 408,215 408,589 510,589 510,174 366,30 144,30 0,174')
    put('∪',cup);put('∩',scale(cup,xfact=1,yfact=-1,origin=(0,302)))
    subset=p('130,155 500,155 500,258 172,258 103,327 103,395 172,464 500,464 500,567 130,567 0,437 0,285')
    put('⊂',subset);put('⊃',mirror(subset))
    compressed=move(subset,y=55)
    under=box(0,46,500,128)
    put('⊆',unary_union([compressed,under]));put('⊇',mirror(unary_union([compressed,under])))
    ring=move(octagon(510,510,81),y=96).difference(move(octagon(332,332,54),89,185))
    put('∅',unary_union([ring,stroke([(80,58),(430,642)],75)]))
    # A contained sign is isolated from the ring at the heaviest master.
    bigring=move(octagon(538,538,86),y=91).difference(move(octagon(380,380,63),79,170))
    plus=unary_union([box(168,319,370,401),box(228,259,310,461)])
    put('⊕',unary_union([bigring,plus]))
    put('⊖',unary_union([bigring,box(165,319,373,401)]))
    put('⊗',unary_union([bigring,stroke([(181,272),(357,448)],72),stroke([(181,448),(357,272)],72)]))
    put('⊙',unary_union([bigring,dot(269,360,96)]))
    for c,pts in [('∴',[(127,170),(383,170),(255,465)]),('∵',[(127,465),(383,465),(255,170)])]:
        put(c,unary_union([dot(x,y,102) for x,y in pts]))
    put('∥',unary_union([box(115,100,206,620),box(304,100,395,620)]))
    put('⊥',unary_union([box(0,105,510,195),box(210,105,300,576)]))
    put('∠',unary_union([box(0,110,510,196),stroke([(31,152),(332,576)],90)]))
    # Proportionality: the left closed counter and two open branches.
    prop=stroke([(520,545),(423,545),(339,456),(248,355),(150,248),(85,248),(30,302),(30,419),(85,474),(150,474),(248,355),(339,254),(423,165),(520,165)],82)
    put('∝',prop)
    # Summation/product/integral are separate display operators, taller than
    # ordinary relation signs; all inside normal ascent/descent.
    poly('∑',668,'42,-15 626,-15 626,89 201,89 393,355 202,635 626,635 626,739 42,739 42,644 268,355 42,80')
    poly('∏',704,'42,-15 145,-15 145,635 559,635 559,-15 662,-15 662,739 42,739')
    poly('∫',438,'34,-148 125,-148 246,-27 246,563 297,614 404,614 404,718 251,718 142,610 142,19 81,-42 34,-42')
    poly('√',756,'24,350 108,397 236,132 358,720 732,720 732,630 431,630 296,0 196,0')
    # Partial derivative and nabla have intentionally recognizable silhouettes.
    poly('∂',566,'42,405 145,508 414,508 414,566 361,619 196,619 149,667 149,720 406,720 524,601 524,104 420,0 145,0 42,103',
        '145,149 192,104 370,104 420,151 420,354 370,405 192,405 145,357')
    poly('∇',632,'26,680 606,680 363,82 269,82','174,576 316,225 458,576')
    # A vertical double arrow and two diagonal axes are actual arrows,
    # not generic rotated glyph text. Preserve the head and shaft geometry.
    for c,angle in [('↗',45),('↖',135),('↙',225),('↘',315),('↕',90)]:
        src=get('↔' if c=='↕' else '→');g=rotate(src,angle,origin=(width('→')/2,360));g=center_y(fit(g,670,690),360)
        put(c,g,780)
    # Parallel shafts and one angular arrowhead. Counterspace stays wide.
    double=p('0,223 476,223 476,157 710,360 476,563 476,497 0,497 0,409 508,409 568,360 508,311 0,311')
    put('⇒',double,800);put('⇐',mirror(double),800)
    both=p('0,360 224,157 224,223 486,223 486,157 710,360 486,563 486,497 224,497 224,563')
    cut=p('144,360 255,261 255,311 455,311 455,261 566,360 455,459 455,409 255,409 255,459')
    put('⇔',both.difference(cut),800)
    # Filled and outlined UI shapes; the ring/outline is not borrowed.
    sq=box(0,0,506,506);circ=octagon(506,506,88)
    triangle=p('0,0 253,523 506,0')
    diamond=p('253,0 506,253 253,506 0,253')
    for full,empty,g in [('■','□',sq),('●','○',circ),('▲','△',triangle),('▼','▽',scale(triangle,xfact=1,yfact=-1,origin=(253,261.5))),('◆','◇',diamond)]:
        put(full,center_y(g,360))
        inner=g.buffer(-82,join_style=2,mitre_limit=2)
        put(empty,center_y(g.difference(inner),360))
    # Prime marks for coordinates, measurement and notation.
    prime=p('0,540 81,540 169,720 65,720')
    for c,n in [('′',1),('″',2),('‴',3)]:
        add(c,unary_union([move(prime,x=42+i*232) for i in range(n)]),253+(n-1)*232)
    # Percent relatives including per mille and per ten thousand. Scale
    # the original own percent ring proportion to fit the extra counters.
    small=octagon(186,186,39).difference(move(octagon(86,86,19),50,50))
    for c,n in [('‰',2),('‱',3)]:
        rings=[move(small,42,510)]+[move(small,340+i*218,8) for i in range(n)]
        put(c,unary_union(rings+[stroke([(202,0),(533,720)],78)]),380+n*218)
    # Additional formatting symbols, with cap-height alignment rather than
    # fallback glyphs. Distinct fraction slash is handled by numerics.py.
    for c,b in [('℃','C'),('℉','F')]:
        deg=get('°');letter=move(get(b),width('°')-12,0)
        add(c,unary_union([deg,letter]),width(b)+width('°')-12)
    return sorted(set(ns['cmap'])-original)
