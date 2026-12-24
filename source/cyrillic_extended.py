"""FAINI Orbit: original Cyrillic extension. Invoke before small-cap derivation.

Design coordinates are in the native Orbit 1000-unit grid. Shared bowls, cuts,
and stems come from this typeface, not from third-party outline data.
"""
def add_extended_cyrillic(ns):
    from shapely.geometry import box, Polygon
    from shapely.affinity import scale
    from shapely.ops import unary_union
    import unicodedata as ud
    add,get,width = (ns[x] for x in ('add','get','width'))
    shift,poly,composed = (ns[x] for x in ('shifted','poly','composed'))
    old=set(ns['cmap'])
    def piece(pts): return Polygon(pts)
    def both(c,b): return ((c,b),(c.lower(),b.lower()))
    def alias(c,b): add(c,get(b),width(b))
    # Serbian Dje and Tshe: capital tee; lowercase ascender with a short
    # cross-stroke. Dje descends in both cases and returns toward the left.
    for c,tail in [('Ђ',True),('Ћ',False),('ђ',True),('ћ',False)]:
        lo=c.islower()
        if lo:
            stem=piece([(91,0),(148,0),(194,46),(194,720),(91,720)])
            cross=box(20,560,330,635)
            shoulder=piece([(160,343),(257,440),(411,440),(512,338),(512,0),
                            (410,0),(410,293),(365,337),(286,337),(194,245),(160,245)])
            x1,x2,adv=410,512,554
        else:
            stem=piece([(237,0),(294,0),(342,48),(342,690),(237,690)])
            cross=piece([(40,720),(556,720),(556,665),(507,616),(40,616)])
            shoulder=piece([(300,415),(394,504),(536,504),(640,400),(640,0),
                         (534,0),(534,355),(489,401),(424,401),(342,319),(300,319)])
            x1,x2,adv=534,640,682
        g=unary_union([stem,cross,shoulder])
        if tail:
            g=g.union(piece([(x1,50),(x2,50),(x2,-64),(x2-105,-163),
                          (x1-123,-163),(x1-123,-67),(x1-49,-67),(x1,-21)]))
        add(c,g,adv)
    # Lje/Nje have a common right-hand bowl, not two separate letters. The
    # hinge of Nje's bowl shares its left crossbar: readable at display size.
    for c,b in [('Љ','Л'),('љ','л'),('Њ','Н'),('њ','н')]:
        base=get(b); lo=c.islower(); rx=base.bounds[2]
        # Compress just the open run of the left component, keeping stems.
        inset=60 if lo else 74
        if b in 'Нн':
            # Use the same inner horizontal reference as En.
            y=307 if lo else 420
        else: y=311 if lo else 427
        cut=340 if not lo else 284
        a=base.intersection(box(-500,-400,cut,1250))
        z=shift(base.intersection(box(cut+inset,-400,1800,1250)),-inset)
        base=unary_union([a,z]); rx-=inset
        out=276 if lo else 316; th=90 if lo else 103
        bowl=piece([(rx-75,0),(rx+out-85,0),(rx+out,82),(rx+out,y-86),
                   (rx+out-89,y),(rx-75,y)])
        hole=piece([(rx,th),(rx+out-128,th),(rx+out-th,th+38),
                   (rx+out-th,y-th-36),(rx+out-128,y-th),(rx,y-th)])
        # Subtract the counter from the bowl prior to union with the stem.
        add(c,unary_union([base,bowl.difference(hole)]),round(rx+out+42))
    # Dzhe: an upward-open U with a central projecting stem (not a T).
    for c,lo in [('Џ',False),('џ',True)]:
        H=515 if lo else 720; R=541 if lo else 604; S=102 if lo else 106
        mid=(42+R)//2
        add(c,unary_union([box(42,0,42+S,H),box(42,0,R,S),box(R-S,0,R,H),
                 piece([(mid-49,46),(mid+49,46),(mid+49,-94),
                        (mid+5,-140),(mid-49,-140)])]),R+42)
    # Standard right-hand extensions: preserve the base letter's diagonal and
    # put the step outside it, as in the existing native Ц.
    for cap,base in [('Қ','К'),('Ң','Н'),('Ҳ','Х'),('Ҷ','Ч'),('Җ','Ж')]:
        for c,b in both(cap,base):
            g=get(b); x=round(g.bounds[2]);lo=c.islower()
            top=80 if lo else 102; dep=126 if lo else 153; ext=58 if lo else 66
            # enough overlap to join an ascending diagonal at the baseline
            tail=piece([(x-80,top),(x+ext,top),(x+ext,-dep+40),
                     (x+ext-40,-dep),(x+ext-96,-dep),(x+ext-96,0),(x-80,0)])
            add(c,unary_union([g,tail]),x+ext+42)
    # Ghe with stroke: crossbar protrudes to the left, requiring a fresh LSB.
    for c,b in both('Ғ','Г'):
        g=shift(get(b),63); lo=c.islower(); y=247 if lo else 345
        g=g.union(box(26,y,343 if lo else 391,y+(80 if lo else 90)))
        add(c,g,width(b)+63)
    # Straight U/Y and its crossed form. Lowercase has an actual descender,
    # quite unlike the hooked, leftward tail of Cyrillic у.
    for c in 'ҮҰүұ':
        if c.islower():
            g=piece([(26,515),(142,515),(271,169),(398,515),(513,515),
                     (322,45),(322,-161),(289,-195),(220,-195),(220,45)])
            if c=='ұ':g=g.union(box(109,-112,430,-32))
            add(c,g,540)
        else:
            g=piece([(34,720),(158,720),(337,410),(515,720),(639,720),
                     (390,303),(390,48),(341,0),(284,0),(284,303)])
            if c=='Ұ':g=g.union(box(170,147,505,237))
            add(c,g,673)
    # Barred Cyrillic O is a bowl with a horizontal stroke, not zero.
    for c,b in both('Ө','О'):
        g=get(b); lo=c.islower(); y=214 if lo else 313
        add(c,g.union(box(95,y,width(b)-95,y+(91 if lo else 101))),width(b))
    # Shha's capital shoulder sits low on a cap-height stem; lowercase is a
    # Latin h-shaped ascender, not a miniature capital.
    poly('Һ',657,'42,720 149,720 149,404 474,404 615,274 615,0 509,0 509,230 435,301 149,301 149,48 100,0 42,0')
    alias('һ','h')
    # Bashkir Ze/Es have cedilla-shaped terminals, not the right-hand square
    # descenders used by Ka/En. Their curled returns must remain visible.
    for cap,base in [('Ҙ','З'),('Ҫ','С')]:
        for c,b in both(cap,base):
            g=get(b); x=round(width(b)*.53); lo=c.islower(); k=.9 if lo else 1
            pts=[(-45,43),(45,43),(45,-33),(91,-67),(91,-142),(45,-185),
                 (-80,-185),(-80,-119),(10,-119),(21,-108),(21,-95),(-45,-48)]
            add(c,g.union(piece([(round(x+p*k),round(q*k)) for p,q in pts])),width(b))
    # Bashkir Ka has an upper spur projecting left, not a stroke through Ka.
    for c,b in both('Ҡ','К'):
        lo=c.islower(); dx=76 if lo else 91;g=shift(get(b),dx); h=515 if lo else 720
        add(c,g.union(box(35,h-(88 if lo else 102),dx+128,h)),width(b)+dx)
    # Azerbaijani Cyrillic Ka with vertical stroke; Che with a mid-stem mark.
    for c,b in both('Ҝ','К'):
        lo=c.islower();x,y=(224,72) if lo else (263,110);w=70 if lo else 82
        add(c,get(b).union(box(x,y,x+w,y+(360 if lo else 480))),width(b))
    for c,b in both('Ҹ','Ч'):
        lo=c.islower();x,y=(264,81) if lo else (285,129);w=71 if lo else 80
        add(c,get(b).union(box(x,y,x+w,y+(297 if lo else 362))),width(b))
    # En-ghe is a true connected ligature with a projecting upper arm;
    # ghe with middle hook descends independently of the letter's left stem.
    for c,b in both('Ҥ','Н'):
        g=get(b);x=g.bounds[2];lo=c.islower();h=515 if lo else 720
        arm=piece([(x-96,h),(x+190,h),(x+190,h-48),(x+143,h-96),(x-96,h-96)])
        add(c,g.union(arm),int(x)+232)
    for c,b in both('Ҕ','Г'):
        lo=c.islower();y=310 if lo else 420;x=387 if lo else 455
        hook=piece([(108,y),(x-77,y),(x+29,y-100),(x+29,-72),
                    (x-72,-173),(x-183,-173),(x-183,-79),(x-117,-79),
                    (x-73,-35),(x-73,y-140),(x-117,y-98),(108,y-98)])
        add(c,get(b).union(hook),width(b))
    for c,b in [('Ӕ','Æ'),('ӕ','æ')]:alias(c,b)
    # Ukrainian's modifier apostrophe is a letter in its primary CLDR
    # exemplar. The existing smart apostrophe supplies the matching shape.
    if 0x02bc not in ns['cmap']:alias('ʼ','’')
    # Palochka, encoded independently of Latin I/l or Cyrillic І. Clean cut
    # on a narrow monoline shaft, both cases use ascender-height proportions.
    poly('Ӏ',247,'70,0 122,0 177,55 177,720 70,720')
    poly('ӏ',230,'63,0 115,0 166,51 166,696 63,696')
    # Canonical diacritics, including Tajik long vowels and Chuvash, Mari,
    # Udmurt letters whose x-height placement follows the same family system.
    for cap in 'ӢӮӐӖӲӜӞӦӴӤӒӰӸӁӬӚӪ':
        for c in (cap,cap.lower()):
            if ord(c) in ns['cmap']: continue
            seq=ud.normalize('NFD',c)
            if len(seq)>1 and ord(seq[0]) in ns['cmap'] and all(m in ns['MARKS'] for m in seq[1:]):
                composed(c,seq[0],seq[1:])
    return ''.join(chr(cp) for cp in sorted(set(ns['cmap'])-old))
