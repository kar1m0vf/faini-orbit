"""Faini Orbit ss04: a distinguishable l-family and Latin/Cyrillic double-storey a.
Apply once to each of the nine authentic *static upright masters* before varLib.
No default glyphs, existing outlines, encoded codepoints, or default widths change.
GPOS, mark anchors and GDEF membership are inherited for added unencoded glyphs.
"""
from copy import deepcopy
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot
from fontTools.pens.ttGlyphPen import TTGlyphPen

def extended_l(f, name, stretch, crossed=False):
    glyf=f['glyf']
    g=glyf[name]; coords,ends,flags=g.getCoordinates(glyf); pen=TTGlyphPen(None)
    # Source contours authored as straight segments. Preserve accent paths, proper
    # horizontal bearings, cap height, native stroke weight and terminal bevels.
    assert all(int(v)&1 for v in flags)
    last=0; count=0
    for end in ends:
        pts=list(coords[last:end+1]); last=end+1
        if max(y for x,y in pts)>680 and min(y for x,y in pts)<100:
            j=6 if crossed else 2
            topx,top=pts[1]; right,y0=pts[j]; tip,base=pts[j+1]; left,_=pts[j+2]
            assert abs(right-topx)<=2 and left<tip<right and base<y0 and top>680,(name,pts)
            stem=right-left; ht=round(.70*stem+20); ext=round(150*stretch)
            endx=right+ext; ch=round((20+.11*stem)*stretch)
            pts[j:j+3]=[(right,base+ht),(endx-ch,base+ht),(endx,base+ht-ch),
                       (endx,base+ch),(endx-ch,base),(left+ch,base),(left,base+ch)]
            count+=1
        pen.moveTo(pts[0])
        for p in pts[1:]: pen.lineTo(p)
        pen.closePath()
    assert count==1
    result=pen.glyph(); result.recalcBounds(glyf)
    # Keep breathing room around the enlarged foot in line, without double-
    # counting advance already reserved for a caron or Catalan middle dot.
    return result, (max(f['hmtx'][name][0],endx+round(54*stretch)),result.xMin)

def add_classes(f, clones):
    # clones[new]=original. Pair class 0 is implicit. For class-based GPOS a
    # glyph can be first only if in Coverage; it can be second by ClassDef2.
    def copy_defs(defs):
        if not defs: return
        d=defs.classDefs
        for new,src in clones.items():
            if src in d: d[new]=d[src]
    def with_records(coverage, records=None):
        if coverage is None:return
        old=coverage.glyphs
        table={k: (None if records is None else v) for k,v in zip(old,records if records is not None else [None]*len(old))}
        for new,src in clones.items():
            if src in table: table[new]=deepcopy(table[src])
        ordered=sorted(table,key=f.getGlyphID)
        coverage.glyphs=ordered
        if records is not None:records[:]=[table[n] for n in ordered]
    gd=f['GDEF'].table
    copy_defs(gd.GlyphClassDef);copy_defs(gd.MarkAttachClassDef)
    for lu in f['GPOS'].table.LookupList.Lookup:
        for st0 in lu.SubTable:
            st=getattr(st0,'ExtSubTable',st0)
            if st.__class__.__name__=='PairPos':
                # Original 0.7 masters use class kerning (format 2).
                assert st.Format==2
                with_records(st.Coverage);copy_defs(st.ClassDef1);copy_defs(st.ClassDef2)
            elif st.__class__.__name__=='MarkBasePos':
                with_records(st.BaseCoverage,st.BaseArray.BaseRecord)
                st.BaseArray.BaseCount=len(st.BaseArray.BaseRecord)
            else:raise ValueError('Unhandled 0.7 master GPOS '+str(type(st)))

def add_ss04(f, featureName='Readable IDs'):
    if 'fvar' in f:
        raise ValueError('Apply to static source masters, not prebuilt VF (alternates must interpolate).')
    tags=f['GSUB'].table
    fl=tags.FeatureList.FeatureRecord
    if any(x.FeatureTag=='ss04' for x in fl):raise ValueError('ss04 already exists')
    cm=f.getBestCmap(); newmap=dict(); clones={}; newShapes={}
    latin_alts={}
    sourceSS03=next(r.Feature for r in fl if r.FeatureTag=='ss03')
    for i in sourceSS03.LookupListIndex:
        for st in tags.LookupList.Lookup[i].SubTable:
            latin_alts.update(st.mapping)
    partial=['l','ĺ','ļ','ľ','ŀ','ł']; scale=f['hmtx'][cm[0x49]][0]/289
    for c in partial:
        n=cm[ord(c)]; new=n+'.ui'; newShapes[new]=extended_l(f,n,scale,c=='ł'); clones[new]=n; newmap[n]=new
    # Existing .alt glyphs from ss03 lack normal mark-to-base anchors. Reuse
    # their silhouettes as zero-transform components but inherit each default
    # character's GPOS classes/anchors; don't change the old ss03 itself.
    paired=dict(latin_alts)
    for c,ref in [('а','a'),('ӑ','ă'),('ӓ','ä')]:paired[cm[ord(c)]]=latin_alts[cm[ord(ref)]]
    for n,src in paired.items():
        new=n+'.ui';pen=TTGlyphPen(f.getGlyphSet());pen.addComponent(src,(1,0,0,1,0,0))
        newShapes[new]=(pen.glyph(),f['hmtx'][src]);clones[new]=n;newmap[n]=new
        if n in latin_alts: newmap[src]=new
    order=list(f.getGlyphOrder())
    for n,(g,metrics) in newShapes.items():f['glyf'][n]=g; f['hmtx'][n]=metrics
    f.setGlyphOrder(order+list(newShapes))
    add_classes(f,clones)
    lookup=ot.Lookup();lookup.LookupType=1;lookup.LookupFlag=0; sub=ot.SingleSubst();sub.mapping=newmap;lookup.SubTable=[sub];lookup.SubTableCount=1
    ix=len(tags.LookupList.Lookup);tags.LookupList.Lookup.append(lookup);tags.LookupList.LookupCount=ix+1
    fr=ot.FeatureRecord(); fr.FeatureTag='ss04'; ft=fr.Feature=ot.Feature(); ft.LookupCount=1;ft.LookupListIndex=[ix]
    p=ft.FeatureParams=ot.FeatureParamsStylisticSet();p.Version=0
    p.UINameID=f['name'].addName(featureName,platforms=[(3,1,0x409)],minNameID=350)
    pos=next((i for i,r in enumerate(fl) if r.FeatureTag>'ss04'),len(fl))
    fl.insert(pos,fr); tags.FeatureList.FeatureCount=len(fl)
    for sr in tags.ScriptList.ScriptRecord:
        langs=[sr.Script.DefaultLangSys]+[r.LangSys for r in sr.Script.LangSysRecord]
        for lang in filter(None,langs):
            if lang.ReqFeatureIndex<65535 and lang.ReqFeatureIndex>=pos:lang.ReqFeatureIndex+=1
            inds=[i+(i>=pos) for i in lang.FeatureIndex]
            if sr.ScriptTag in ('DFLT','cyrl','latn'):inds.append(pos)
            lang.FeatureIndex=sorted(inds);lang.FeatureCount=len(inds)
    return newmap

if __name__=='__main__':
    import sys
    f=TTFont(sys.argv[1],recalcTimestamp=False); print(len(add_ss04(f))); f.save(sys.argv[2])
