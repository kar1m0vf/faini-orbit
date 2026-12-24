"""Faini Orbit 0.7: optical small figures, fraction setting and super/subscripts.
All outlines derive from Orbit's own figures. No external font sources.
"""
from shapely.affinity import scale, translate
from shapely.ops import unary_union
from shapely.geometry import Polygon

SUP = '⁰¹²³⁴⁵⁶⁷⁸⁹'
SUB = '₀₁₂₃₄₅₆₇₈₉'
FRACS = {'¼':(1,4),'½':(1,2),'¾':(3,4),'⅐':(1,7),'⅑':(1,9),'⅒':(1,10),
         '⅓':(1,3),'⅔':(2,3),'⅕':(1,5),'⅖':(2,5),'⅗':(3,5),'⅘':(4,5),
         '⅙':(1,6),'⅚':(5,6),'⅛':(1,8),'⅜':(3,8),'⅝':(5,8),'⅞':(7,8),
         '↉':(0,3)}
TAGS = ('sups','subs','numr','dnom')
DIGITS = '0123456789'
ADV = 329
SLASH_ADV = 102
SLASH = 'uni2044'
def un(ch):return 'uni%04X'%ord(ch)
def name(tag,d):
    if tag=='sups':return un(SUP[d])
    if tag=='subs':return un(SUB[d])
    return un(DIGITS[d])+'.'+tag

def numeric_names():
    return {name(t,d) for t in TAGS for d in range(10)}|{'zero.open.'+t for t in TAGS}|{un(c) for c in FRACS}|{SLASH}
NUMERIC_NAMES=frozenset(numeric_names())

def small_outline(g):
    # Reduced figures keep the source stroke endings/chamfers and their
    # characteristic counters. X scaling is deliberately more generous than Y;
    # 6.25-unit edge compensation restores small-size stem colour.
    g=scale(g,xfact=.505,yfact=.464,origin=(0,0))
    g=g.buffer(6.25,join_style=2,mitre_limit=2)
    return translate(g,xoff=ADV/2-(g.bounds[0]+g.bounds[2])/2,yoff=-g.bounds[1])

def add_numerics(ns):
    get,put,add,G=ns['get'],ns['put'],ns['add'],ns['G']
    bases=[small_outline(get(c)) for c in DIGITS]+[small_outline(G['zero.open'])]
    for tag,y in [('sups',374),('subs',-137),('numr',374),('dnom',0)]:
        for d,g in enumerate(bases):
            q=translate(g,yoff=y)
            if d==10:put('zero.open.'+tag,q,ADV)
            elif tag=='sups':add(SUP[d],q,ADV)
            elif tag=='subs':add(SUB[d],q,ADV)
            else:put(name(tag,d),q,ADV)
    # Overhang is deliberate. The centre of the narrow advance is exactly the
    # centre of the slash. At both ends this diagonal occupies *unused* ink
    # space above/below the adjacent figures; the default ASCII slash is intact.
    slash=Polygon([(-100,2),(-48,2),(202,718),(150,718)])
    add('⁄',slash,SLASH_ADV)
    for ch,(num,den) in FRACS.items():
        seq=[name('numr',int(d)) for d in str(num)]+[SLASH]+[name('dnom',int(d)) for d in str(den)]
        x=0;pieces=[]
        for n in seq:
            pieces.append(translate(G[n],xoff=x))
            x+=SLASH_ADV if n==SLASH else ADV
        add(ch,unary_union(pieces),x)

def numeric_weight_geometry(g,adv,delta,n,base_func):
    # Route only NUMERIC_NAMES here. Lower strength than text masters preserves
    # clearance in the 8 and slashed 0; fixed small widths at all weights.
    # Base_func delegates through a non-numeric sentinel, never recurses here.
    # Keep the designed centre, notably the negative bearing in U+2044.
    import math
    d=round(delta*.50)
    q,_=base_func(g,0,d,'fainiNumericCorrection')
    if q is not g and not q.is_empty:
        q=translate(q,xoff=(g.bounds[0]+g.bounds[2]-q.bounds[0]-q.bounds[2])/2)
    return q,adv

def numeric_features(ns=None):
    ls=[]
    # Input sets unique; outputs can repeat (proportional and monospaced full
    # figures converge intentionally to tabular small numerals).
    digs=[un(c) for c in DIGITS]; props=[n+'.prop' for n in digs]
    sources=digs+props+['zero.open','zero.open.prop']
    def decl(n,v):ls.append('@'+n+' = ['+' '.join(v)+'];')
    decl('FOInputDigits',sources)
    for tag in TAGS:
        result=[name(tag,d) for d in range(10)]
        decl('FOOut'+tag,result+result+['zero.open.'+tag,'zero.open.'+tag])
        decl('FOSet'+tag,result+['zero.open.'+tag])
        ls.extend(['feature '+tag+' {','sub @FOInputDigits by @FOOut'+tag+';','} '+tag+';'])
    # Ordinary slash is contextual, and only touched under 'frac'. Explicit
    # U+2044 also works with shaping engines that auto-enable fraction features.
    ls+=['lookup FOFracSlash {',"sub @FOInputDigits uni002F' @FOInputDigits by uni2044;",'} FOFracSlash;',
         'lookup FOFracNum {',"rsub @FOInputDigits' uni2044 by @FOOutnumr;",
         "rsub @FOInputDigits' @FOSetnumr by @FOOutnumr;",'} FOFracNum;',
         'lookup FOFracDen {',"sub uni2044 @FOInputDigits' by @FOOutdnom;",
         "sub @FOSetdnom @FOInputDigits' by @FOOutdnom;",'} FOFracDen;',
         'feature frac { lookup FOFracSlash; lookup FOFracNum; lookup FOFracDen; } frac;']
    return '\n'.join(ls)
