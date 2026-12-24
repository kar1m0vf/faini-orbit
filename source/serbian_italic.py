"""Serbian localized italic forms for Faini Orbit.

The project owns every polygon. Form conventions follow typographic practice
documented by Microsoft Learn (OpenType locl, part 2) and the contemporary
Serbian designer's guide, https://nostalgicdolphin.com/blog-post-3/ §II.
No reference font outlines are imported. The following additions are only
active for OpenType script cyrl, language SRB, in italic faces.
"""
from copy import deepcopy
from fontTools.ttLib.tables import otTables as ot
from italic_forms import _cont,_make,_bounds_X,_fit
from readable_ui_08 import add_classes

def _bar(cs, stem, horizontal, inset=.22):
    lo,hi=_bounds_X(cs)
    y=610
    thick=round(42+horizontal*.25)
    lo+=round(stem*inset);hi-=round(stem*inset)
    # Long enough to identify the letter at display sizes and separated from
    # the 515-unit lowercase line by at least 95 units.
    return [(lo,y+thick),(hi,y+thick),(hi,y),(lo,y)]

def _serb_be(cs):
    p=cs[0];lo,hi=_bounds_X(cs);span=hi-lo
    # delta-like bowl + angular ascending branch joining through NE quadrant.
    # The bowl/prospective counter remain those of our own 'o'.
    stem=cs[1][1][0]-lo;h=round(max(60,min(96,stem*.72)))
    leftjoin=max(p[0][0]+2,lo+span*.35);rightjoin=min(p[1][0]-2,lo+span*.70)
    midlo=lo+span*.24;midhi=lo+span*.44;xright=hi-span*.10
    return [[p[0],(leftjoin,515),(midlo,619),(lo+span*.43,720),(xright,720),
            (xright-span*.035,720-h),(midhi+span*.045,720-h),
            (midhi,622-h*.26),(rightjoin,515),p[1]]+p[2:],cs[1]]

def _serb_ghe(lo,hi,stem):
    span=hi-lo
    # A dotted-i-like handwritten skeleton, without the dot. Broad chiseled
    # entrance and exit keep its identity separate from a simple struck stem.
    s=min(stem,span*.40)
    left=lo+span*.32;right=left+s
    bot=round(max(70,min(143,stem*.82)))
    return [[(lo,515),(right,515),(right,bot+30),(right+span*.08,bot),
             (hi,bot),(hi,bot*.43),(hi-span*.12,0),(left,0),
             (left,515-bot),(lo+span*.10,515-bot)]]

def _serb_te(cs):
    # 180-degree rotation of our m produces the traditional Cyrillic italic
    # sha-like construction (not a Latin w or pointed zigzag).
    lo,hi=_bounds_X(cs)
    return [[(lo+hi-x,515-y) for x,y in c] for c in cs]

def _add_locl(f,mapping):
    table=f['GSUB'].table
    fl=table.FeatureList.FeatureRecord
    if any(r.FeatureTag=='locl' for r in fl):raise ValueError('unexpected preexisting locl')
    ll=table.LookupList.Lookup
    # Prepend lookup, so locl precedes user features in engines using global
    # LookupList order. Existing contextual records also carry lookup indices.
    visited=set()
    def walk(v):
        if id(v) in visited:return
        visited.add(id(v))
        if isinstance(v,ot.SubstLookupRecord):v.LookupListIndex+=1;return
        if isinstance(v,dict):
            for x in v.values():walk(x)
        elif isinstance(v,(tuple,list)):
            for x in v:walk(x)
        elif hasattr(v,'__dict__'):
            for x in vars(v).values():walk(x)
    walk(ll)
    for fr in fl:fr.Feature.LookupListIndex=[v+1 for v in fr.Feature.LookupListIndex]
    lookup=ot.Lookup();lookup.LookupType=1;lookup.LookupFlag=0
    sub=ot.SingleSubst();sub.mapping=dict(mapping);lookup.SubTable=[sub];lookup.SubTableCount=1
    ll.insert(0,lookup);table.LookupList.LookupCount=len(ll)
    fr=ot.FeatureRecord();fr.FeatureTag='locl';ft=fr.Feature=ot.Feature()
    ft.FeatureParams=None;ft.LookupCount=1;ft.LookupListIndex=[0]
    pos=next((i for i,r in enumerate(fl) if r.FeatureTag>'locl'),len(fl))
    fl.insert(pos,fr);table.FeatureList.FeatureCount=len(fl)
    for sr in table.ScriptList.ScriptRecord:
        sc=sr.Script
        for lang in ([sc.DefaultLangSys] if sc.DefaultLangSys else [])+[r.LangSys for r in sc.LangSysRecord]:
            if lang.ReqFeatureIndex<65535 and lang.ReqFeatureIndex>=pos:lang.ReqFeatureIndex+=1
            lang.FeatureIndex=[i+(i>=pos) for i in lang.FeatureIndex]
        if sr.ScriptTag=='cyrl':
            rec=ot.LangSysRecord();rec.LangSysTag='SRB ';rec.LangSys=deepcopy(sc.DefaultLangSys)
            rec.LangSys.FeatureIndex=sorted([*rec.LangSys.FeatureIndex,pos])
            rec.LangSys.FeatureCount=len(rec.LangSys.FeatureIndex)
            sc.LangSysRecord.append(rec);sc.LangSysRecord.sort(key=lambda r:r.LangSysTag)
            sc.LangSysCount=len(sc.LangSysRecord)
    # Localized forms still represent the same letters, so capitalization and
    # small caps must resolve normally after locl. No ss04 mappings are actually
    # required (ss04 changes a/l families, neither of which is localized).
    for tag in ('ss01','smcp','ss04'):
        for fr in fl:
            if fr.FeatureTag!=tag:continue
            for i in fr.Feature.LookupListIndex:
                for st in ll[i].SubTable:
                    if getattr(st,'mapping',None):
                        st.mapping.update({new:st.mapping[old] for old,new in mapping.items() if old in st.mapping})

def apply_serbian_italic(font,weight=None,width=None):
    """Apply to a fresh static italic master after default form edits and
    before recenter_changed_anchors()/outline_shear(). Returns all new names."""
    f=font;glyf=f['glyf'];cm=f.getBestCmap();m=f['hmtx']
    def get(s):return _cont(glyf[cm[ord(s)]])
    def widthof(s):return m[cm[ord(s)]][0]
    o=get('о');stem=o[1][1][0]-o[0][6][0]
    horizontal=o[0][0][1]-o[1][0][1]
    gep=get('г');lo,hi=_bounds_X(gep)
    # Slightly narrower than upright blocky ghe, but no compression of stems.
    gh=_serb_ghe(lo,hi,stem);d=get('g');p=get('и');t=_serb_te(get('m'))
    news={
        'б':(_serb_be(o),widthof('о')),
        'г':(gh+[_bar(gh,stem,horizontal,.28)],widthof('г')),
        'д':(d,widthof('g')),
        'п':(p+[_bar(p,stem,horizontal)],widthof('и')),
        'т':(t+[_bar(t,stem,horizontal)],widthof('m')),
    }
    mapping={};clones={};names=[];order=list(f.getGlyphOrder())
    for old,(cs,adv) in news.items():
        a=cm[ord(old)];b=a+'.loclSRB';g=_make(cs);glyf[b]=g;g.recalcBounds(glyf);m[b]=(adv,g.xMin)
        mapping[a]=b;clones[b]=cm[ord({'б':'б','г':'i','д':'g','п':'и','т':'ш'}[old])];names.append(b)
    f.setGlyphOrder(order+names)
    add_classes(f,clones)
    # GPOS has no new positioning lookup, but its Serbian language system must
    # inherit all default Cyrillic behavior (mark attachment, kerning).
    for rec in f['GPOS'].table.ScriptList.ScriptRecord:
        if rec.ScriptTag=='cyrl':
            sc=rec.Script;lang=ot.LangSysRecord();lang.LangSysTag='SRB ';lang.LangSys=deepcopy(sc.DefaultLangSys)
            sc.LangSysRecord.append(lang);sc.LangSysRecord.sort(key=lambda r:r.LangSysTag);sc.LangSysCount=len(sc.LangSysRecord)
    _add_locl(f,mapping)
    return names
