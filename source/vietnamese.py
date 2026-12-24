"""Modern Vietnamese for the original Orbit outlines; geometry in font units.
Hooks in build.py: after add_georgian(add): add_vietnamese(globals());
after the original A_ALT loop: add_vietnamese_alternates(globals()); before
closing the ccmp feature insert vietnamese_ccmp(globals()) for raw glyph input.
"""
from unicodedata import normalize
from shapely.geometry import LineString
from shapely.affinity import scale, translate
from shapely.ops import unary_union

TONES='\u0300\u0301\u0309\u0303\u0323'
MODIFIERS='\u0302\u0306\u031b'
VOWELS='AĂÂEÊIOÔƠUƯY'
MODERN=set('Đđ')|{normalize('NFC',v+t) for v in VOWELS+VOWELS.lower() for t in ['']+list(TONES)}

def _center(g, x, bottom):
    x0,y0,x1,y1=g.bounds
    return translate(g,xoff=x-(x0+x1)/2,yoff=bottom-y0)

def add_vietnamese(ns):
    get,add,width,marks,gn=map(ns.__getitem__,('get','add','width','MARKS','gn'))
    known=set(ns['cmap']); ns['_VI_ADDED']=set()
    hook=ns['shape']('0,88 0,111 35,145 117,145 152,111 152,76 124,49 91,27 91,0 39,0 39,43 64,67 97,88 97,103 85,114 62,114 45,94 45,88')
    marks['\u0309']=hook
    add('\u0309',ns['centered'](hook,0),0)
    # Horn is a side-attaching modifier rather than a bottom mark (CCC 216).
    # Its valid O/U combinations are composed by ccmp; do not classify as @BOTTOM.
    horn=ns['shape']('-19,-18 17,-41 67,-18 109,24 109,99 48,99 48,47 20,21 -19,10')
    add('\u031b',horn,0)
    for ch in 'OUou':
        g=get(ch); adv=width(ch); h=g.bounds[3]; y=h-(94 if ch.isupper() else 66)
        # Take the actual rightmost stroke at the attachment height (O is
        # chamfered, U has a straight stem). Deliberately overlap the body.
        edge=g.intersection(LineString([(-500,y),(2000,y)])).bounds[2]
        root=edge-16; k=1 if ch.isupper() else .89
        ear=translate(scale(horn,k,k,origin=(0,0)),xoff=root,yoff=y+15)
        c=normalize('NFC',ch+'\u031b'); q=unary_union([g,ear]); add(c,q,max(adv,round(q.bounds[2]+34)))
        ns['base_pairs'][c]=(ch,'\u031b'); ns['_VI_ADDED'].add(c)
    for v in VOWELS+VOWELS.lower():
        plain=normalize('NFD',v)[0]; modifier=normalize('NFD',v)[1:]
        for t in TONES:
            c=normalize('NFC',v+t)
            if ord(c) in known:continue
            g=get('ı' if v=='i' and t!='\u0323' else v); plainbody=get('ı' if plain=='i' and t!='\u0323' else plain)
            adv=width(v); x=width(plain)/2
            z=marks[t]
            if t=='\u0323':
                # The lowercase y descender curves left. Nest the dot in its
                # open lower-right pocket rather than sending it to -328.
                tone=(_center(z,width('y')*.70,-173) if v=='y' else
                      _center(z,x,plainbody.bounds[1]-133))
            elif modifier in ('\u0302','\u0306'):
                # Two above: lower accent remains the 0.5 master's, upper tone
                # is slightly compacted. More separation than the Bold growth
                # at this typeface's master widths. Slight rightward stress.
                kx,ky=(.79,.68) if t=='\u0303' else (.76,.61 if t=='\u0309' else .66)
                z=scale(z,kx,ky,origin=(0,0)); off=0 if t=='\u0303' else (26 if t=='\u0300' else 42)
                tone=_center(z,x+off,g.bounds[3]+41)
            else:
                if z.bounds[2]-z.bounds[0]>width(plain)-38:
                    z=scale(z,(width(plain)-38)/(z.bounds[2]-z.bounds[0]),1,origin=(0,0))
                tone=_center(z,x,plainbody.bounds[3]+67)
            add(c,unary_union([g,tone]),adv); ns['base_pairs'][c]=(v,t); ns['_VI_ADDED'].add(c)
    # U+20AB is a real dong sign, not just U+0111 at the same glyph ID.
    if 0x20ab not in known:
        from shapely.geometry import box
        g=get('đ'); left,low,right,_=g.bounds; add('₫',unary_union([g,box(left,low-112,right,low-62)]),width('đ'))

def add_vietnamese_alternates(ns):
    get,put,gn=map(ns.__getitem__,('get','put','gn'))
    for c in sorted(ns['_VI_ADDED']):
        if normalize('NFD',c)[0]!='a':continue
        # Alternate is the original alternate a (not a transformed upright).
        # Reuse only the independently drawn accent layer and align to 560.
        a_alt=ns['a_alt']; extra=get(c).difference(get('a'))
        extra=translate(extra,xoff=(560-ns['width']('a'))/2)
        name=gn(c)+'.alt'; put(name,unary_union([a_alt,extra]),560);ns['A_ALT'][gn(c)]=name

def vietnamese_ccmp(ns):
    gn=ns['gn']; rules=set()
    for c in sorted(MODERN):
        nfd=normalize('NFD',c)
        if len(nfd)!=3:continue
        rules.add((nfd,c))
        # Common intermediate when a keyboard applies dot/horn before/after
        # composing a shape. Include alternate sequences only if canonically
        # equivalent; do not reorder equal-class accents (e.g. acute/circumflex).
        for i,j in [(1,2),(2,1)]:
            mid=normalize('NFC',nfd[0]+nfd[i]); seq=mid+nfd[j]
            if len(mid)==1 and normalize('NFC',seq)==c and (mid,nfd[j])!=ns['base_pairs'].get(c): rules.add((seq,c))
    return ['sub '+' '.join(gn(ch) for ch in seq)+' by '+gn(c)+';' for seq,c in sorted(rules,key=lambda item:(-len(item[0]),item[0]))]
