"""Build separate upright and custom italic VFs from matched source masters.

Two axes are kept intact on each face. The twelve degree italic shear is
performed on the actual master drawings; select authored italic forms are
applied prior to the transform. Mark anchors agree with the transformed ink.
"""
from pathlib import Path
import argparse,json,sys,math,shutil
from copy import deepcopy
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.ttLib.tables import otTables as ot
from fontTools.designspaceLib import DesignSpaceDocument,AxisDescriptor,SourceDescriptor,InstanceDescriptor
from fontTools.varLib import build
from family_metadata import set_style,set_stat,set_identity_avar,STYLES,SHEAR,PIVOT,FAMILY,style_parts
ROOT=Path(__file__).resolve().parents[1]
# The integer shear of nine extremely tight/chamfered glyphs introduced
# sub-unit contour artifacts in preliminary dense testing. Preserve their
# verified upright geometry as internal components with a real affine transform.
AFFINE_COMPONENTS={'uni0076','uni004D.sc','uni041C.sc','uni1EA0.sc','uni2122','uni04DC.sc','uni04C1.sc','uni1EAE.sc','uni2205'}
def outline_shear(f):
    glyf=f['glyf'];order=list(f.getGlyphOrder());special=sorted(AFFINE_COMPONENTS & set(order))
    internal=[]
    for n in special:
        name=n+'.italicSource';glyph=deepcopy(glyf[n]);glyf[name]=glyph
        f['hmtx'][name]=f['hmtx'][n];internal.append(name)
    f.setGlyphOrder(order+internal)
    for n in order:
        g=glyf[n]
        if n in special:
            pen=TTGlyphPen(f.getGlyphSet())
            pen.addComponent(n+'.italicSource',(1,0,SHEAR,1,round(-SHEAR*PIVOT),0))
            glyf[n]=pen.glyph()
        elif g.isComposite():
            for c in g.components:
                gn,m=c.getComponentInfo()
                if tuple(m[:4])!=(1,0,0,1):raise AssertionError(('unsupported composite transform',n,m))
                c.x=round(c.x+SHEAR*c.y)
        elif g.numberOfContours>0:
            g.coordinates=GlyphCoordinates([(round(x+SHEAR*(y-PIVOT)),y) for x,y in g.coordinates])
    for n in f.getGlyphOrder():
        g=glyf[n];g.recalcBounds(glyf);aw,lsb=f['hmtx'][n]
        f['hmtx'][n]=(aw,getattr(g,'xMin',0) if g.numberOfContours else 0)
def apply_pads(f,w,wd,italic):
    # Master sidebearing correction derived from actual shaped alphabet pairs.
    # Component shifts cancel any padding on their referenced glyph, so the
    # requested translation moves the compound as one intact outline.
    file=ROOT/'source'/('padding-italic.json' if italic else 'padding-upright.json')
    if not file.exists():return
    raw=json.loads(file.read_text());i={300:0,400:1,700:2}[w];fac=wd/100
    if italic:
        for n in f.getGlyphOrder():
            if n.endswith('.loclSRB') and n not in raw:
                base=raw.get(n.removesuffix('.loclSRB'),{'L':[0,0,0],'R':[0,0,0]})
                raw[n]={'L':[max(12,v) for v in base['L']],'R':[max(12,v) for v in base['R']]}
    pads={n:(round(v['L'][i]*fac),round(v['R'][i]*fac)) for n,v in raw.items()}
    glyf=f['glyf']
    for n in f.getGlyphOrder():
        g=glyf[n];left,right=pads.get(n,(0,0))
        if g.isComposite():
            for component in g.components:
                ref,m=component.getComponentInfo()
                pl=pads.get(ref,(0,0))[0]
                if left or pl:
                    component.x=round(component.x+left-m[0]*pl)
                    component.y=round(component.y-m[1]*pl)
        elif left and g.numberOfContours>0:
            g.coordinates=GlyphCoordinates([(x+left,y) for x,y in g.coordinates])
        if left or right:
            adv,lsb=f['hmtx'][n];f['hmtx'][n]=(adv+left+right,lsb)
    for n in f.getGlyphOrder():
        g=glyf[n];g.recalcBounds(glyf);aw,lsb=f['hmtx'][n]
        f['hmtx'][n]=(aw,getattr(g,'xMin',0) if g.numberOfContours else 0)
    for lookup in f['GPOS'].table.LookupList.Lookup:
        for ss in lookup.SubTable:
            st=getattr(ss,'ExtSubTable',ss)
            if not getattr(st,'BaseCoverage',None):continue
            for n in set(pads)&set(st.BaseCoverage.glyphs):
                left=pads[n][0]
                if left:
                    for anchor in st.BaseArray.BaseRecord[st.BaseCoverage.glyphs.index(n)].BaseAnchor:
                        if anchor:anchor.XCoordinate+=left
def anchor_shear(f):
    # All master GPOS values are integer positions, with no VarStore yet.
    # The pair kern only uses horizontal advances; no vertical shift is lost.
    visited=set()
    def walk(v):
        if v is None or id(v) in visited:return
        if isinstance(v,(int,float,str,bytes,bool)):return
        visited.add(id(v))
        if isinstance(v,ot.Anchor):
            assert v.Format==1,(v.Format,'master anchor expected')
            v.XCoordinate=round(v.XCoordinate+SHEAR*(v.YCoordinate-PIVOT))
            return
        if isinstance(v,dict):
            for x in v.values():walk(x)
        elif isinstance(v,(list,tuple)):
            for x in v:walk(x)
        elif hasattr(v,'__dict__'):
            for x in vars(v).values():walk(x)
    walk(f['GPOS'].table)
def recenter_changed_anchors(f,changed):
    if not changed:return
    glyf=f['glyf']
    for l in f['GPOS'].table.LookupList.Lookup:
        for ss in l.SubTable:
            t=getattr(ss,'ExtSubTable',ss)
            if not getattr(t,'BaseCoverage',None):continue
            for n in set(changed)&set(t.BaseCoverage.glyphs):
                g=glyf[n];g.recalcBounds(glyf);x=round(f['hmtx'][n][0]/2)
                for a,y in zip(t.BaseArray.BaseRecord[t.BaseCoverage.glyphs.index(n)].BaseAnchor,(g.yMax+67,g.yMin)):
                    if a:a.XCoordinate=x;a.YCoordinate=round(y)
def designspace(directory,italic):
    ds=DesignSpaceDocument()
    for name,tag,mn,df,mx in [('Weight','wght',300,400,700),('Width','wdth',85,100,115)]:
        ax=AxisDescriptor();ax.name=name;ax.tag=tag;ax.minimum=mn;ax.default=df;ax.maximum=mx;ds.addAxis(ax)
    for sty,w in [('Light',300),('Regular',400),('Bold',700)]:
        for wd in (85,100,115):
            p=directory/f'RivenDisplayLab-{sty}-{wd}.ttf'
            s=SourceDescriptor();s.path=str(p);s.name=sty+str(wd);s.familyName=FAMILY;s.styleName=style_parts(sty,italic);s.location={'Weight':w,'Width':wd}
            if w==400 and wd==100:s.copyInfo=True;s.copyLib=True;s.copyFeatures=True
            ds.addSource(s)
    for wd,wn in [(85,'Condensed'),(100,''),(115,'Expanded')]:
        for sty,w in STYLES:
            sn=' '.join(x for x in [wn,style_parts(sty,italic)] if x)
            i=InstanceDescriptor();i.name=sn;i.familyName=FAMILY;i.styleName=sn;i.postScriptFontName='FainiOrbit-'+sn.replace(' ','');i.location={'Weight':w,'Width':wd};ds.addInstance(i)
    return ds
def make_master(src,dst,sty,w,wd,italic):
    f=TTFont(src,recalcTimestamp=False)
    # Optional readability feature applies to both styles before design edits.
    from readable_ui_08 import add_ss04
    add_ss04(f)
    changed=[]
    if italic:
        from italic_forms import apply_italic_forms
        changed=apply_italic_forms(f,w,wd) or []
        if not isinstance(changed,(list,tuple,set,dict)):changed=[]
        from serbian_italic import apply_serbian_italic
        changed=list(changed)+apply_serbian_italic(f,w,wd)
        recenter_changed_anchors(f,changed)
        outline_shear(f);anchor_shear(f)
    apply_pads(f,w,wd,italic)
    from optical_09 import apply_optical_09
    apply_optical_09(f,italic)
    set_style(f,sty,italic)
    dst.parent.mkdir(parents=True,exist_ok=True);f.save(dst)
    return list(changed)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--reference',type=Path,required=True,help='Nine validated upright masters from preview 0.7 or 0.8 source');ap.add_argument('--only',choices=['upright','italic','both'],default='both');a=ap.parse_args()
    for italic in [False,True]:
        if a.only=='upright' and italic or a.only=='italic' and not italic:continue
        directory=ROOT/'masters'/('italic' if italic else 'upright');directory.mkdir(exist_ok=True,parents=True)
        changed={}
        for sty,w in [('Light',300),('Regular',400),('Bold',700)]:
            for wd in (85,100,115):
                name=f'RivenDisplayLab-{sty}-{wd}.ttf'
                changed[f'{sty}/{wd}']=make_master(a.reference/name,directory/name,sty,w,wd,italic)
        ds=designspace(directory,italic);path=ROOT/'source'/('FainiOrbit-Italic.designspace' if italic else 'FainiOrbit-Upright.designspace');ds.write(path)
        f,_,_=build(ds);set_style(f,'Regular',italic,True);set_stat(f,italic);set_identity_avar(f)
        dest=ROOT/'unoptimized'/('FainiOrbit-Italic-VF.ttf' if italic else 'FainiOrbit-VF.ttf')
        dest.parent.mkdir(exist_ok=True);f.save(dest)
        (ROOT/'qa'/('italic-authored-glyphs.json' if italic else 'upright-authored-glyphs.json')).write_text(json.dumps(changed,indent=2))
        print('master build',dest,len(f.getBestCmap()),len(f.getGlyphOrder()),flush=True)
if __name__=='__main__':main()
