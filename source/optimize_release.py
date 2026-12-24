"""Build a reversible 0.7 distribution from a 0.7-compatible unoptimized VF.
No kerning quantization, glyph identity changes or removal of encoded characters
in the full files. Retains source-compatible all-simple masters.
"""
from pathlib import Path
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from io import BytesIO
import argparse,json,unicodedata as ud
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph,GlyphComponent,USE_MY_METRICS
from fontTools.ttLib.woff2 import WOFF2FlavorData
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools import subset
from repack_kern import pack
from repack_varstore import recode
from layout_polish import polish
ROOT=Path(__file__).resolve().parents[1]
DIST=ROOT/'dist'
def dedup(f):
    """Exact equal coordinates, on-curve flags, programs, metrics and deltas only."""
    groups=defaultdict(list)
    variations=f['gvar'].variations if 'gvar' in f else {}
    for n in f.getGlyphOrder():
        g=f['glyf'][n]
        if g.isComposite():continue
        c,e,fl=g.getCoordinates(f['glyf'])
        if not c:continue
        v=tuple((tuple(sorted(x.axes.items())),tuple(x.coordinates)) for x in variations.get(n,[]))
        key=(tuple(c),tuple(e),bytes(fl),v,f['hmtx'][n],g.program.getBytecode() if hasattr(g,'program') else b'')
        groups[key].append(n)
    # Never turn a referenced simple outline into a component: this would
    # make an existing composite nested, risking variable-font compatibility.
    referenced={c.glyphName for name in f.getGlyphOrder() if f['glyf'][name].isComposite() for c in f['glyf'][name].components}
    pairs={}
    for ns in groups.values():
        for n in ns[1:]:
            if n in referenced:continue
            g=Glyph();g.numberOfContours=-1
            c=GlyphComponent();c.glyphName=ns[0];c.x=c.y=0;c.flags=USE_MY_METRICS
            g.components=[c];f['glyf'][n]=g
            if 'gvar' in f:variations[n]=[]
            pairs[n]=ns[0]
    return pairs
def version(f):
    f['head'].fontRevision=.7
    f['name'].names=[n for n in f['name'].names if n.platformID!=1]
    for n in f['name'].names:
        if n.nameID in (3,5):
            s=n.toUnicode()
            s=s.replace('0.400','0.700').replace('0.600','0.700').replace(':0.4',':0.7').replace(':0.6',':0.7').replace('Version 0.4','Version 0.7').replace('Version 0.6','Version 0.7')
            n.string=s.encode(n.getEncoding())
    f.recalcTimestamp=False
def sfnt(f):
    old_flavor=f.flavor;old_data=f.flavorData
    f.flavor=None;f.flavorData=None
    o=BytesIO();f.save(o)
    f.flavor=old_flavor;f.flavorData=old_data
    return o.getvalue()
def woff(src,dst,try_recode=False):
    # Use both reversible WOFF2 transforms. Optionally reindex the identical
    # GDEF regional delta vectors to improve Brotli compression.
    raw=sfnt(src);choices=[]
    modes=['original','flatlex'] if try_recode and getattr(src['GDEF'].table,'VarStore',None) else ['original']
    for mode in modes:
        f=TTFont(BytesIO(raw),recalcTimestamp=False)
        if mode=='flatlex':recode(f,mode)
        for transforms in [('glyf','loca'),('glyf','loca','hmtx')]:
            f.flavor='woff2';f.flavorData=WOFF2FlavorData(transformedTables=set(transforms))
            o=BytesIO();f.save(o);data=o.getvalue()
            choices.append((len(data),mode,transforms,data))
    length,mode,transforms,data=min(choices,key=lambda c:c[0])
    dst.parent.mkdir(exist_ok=True,parents=True);dst.write_bytes(data)
    return dict(bytes=length,delta_storage=mode,transforms=list(transforms))
def read(src):return TTFont(src,recalcTimestamp=False)
def write(f,dst):
    f.flavor=None;f.flavorData=None
    dst.parent.mkdir(exist_ok=True,parents=True);f.save(dst)
def optimize(f,composite=True):
    polish(f);version(f);pack(f)
    return dedup(f) if composite else {}
def web_job(args):
    name,points,full=args
    f=read(full);opts=subset.Options();opts.layout_features=['*'];opts.name_IDs=['*'];opts.name_legacy=False;opts.notdef_outline=True;opts.glyph_names=True
    sub=subset.Subsetter(options=opts);sub.populate(unicodes=points);sub.subset(f)
    # Subsetting may retain or compact classes; let fontTools preserve semantics.
    # The baseline optimized full font still holds all 533 characters.
    dst=DIST/'web'/f'FainiOrbit-{name}-VF.woff2'
    return str(dst.relative_to(DIST)),dict(characters=len(f.getBestCmap()),**woff(f,dst,False))
def static_job(args):
    name,w,src,static_dir=args
    p=Path(static_dir)/f'FainiOrbit-{name}.ttf' if static_dir else None
    f=read(p) if p and p.exists() else instantiateVariableFont(read(src),{'wght':w,'wdth':100},inplace=True,updateFontNames=True)
    assert 'fvar' not in f
    pairs=optimize(f)
    dst=DIST/'static'/f'FainiOrbit-{name}.ttf';write(f,dst)
    info={str(dst.relative_to(DIST)):dict(bytes=dst.stat().st_size,shared_outlines=len(pairs))}
    if name=='Regular':
        web=DIST/'web'/'FainiOrbit-Regular-full.woff2';info[str(web.relative_to(DIST))]=dict(characters=len(f.getBestCmap()),**woff(f,web))
    return info
def weight_job(src):
    f=instantiateVariableFont(read(src),{'wdth':100},inplace=True,updateFontNames=True)
    assert [a.axisTag for a in f['fvar'].axes]==['wght']
    pairs=optimize(f)
    dst=DIST/'web'/'FainiOrbit-Weight-VF.woff2'
    return str(dst.relative_to(DIST)),dict(characters=len(f.getBestCmap()),shared_outlines=len(pairs),**woff(f,dst,True))
def main():
    a=argparse.ArgumentParser();a.add_argument('baseline',type=Path);a.add_argument('--static-dir',type=Path);a.add_argument('--jobs',type=int,default=3);args=a.parse_args()
    base=args.baseline.resolve();assert base!= (DIST/'FainiOrbit-VF.ttf').resolve(),'Supply a separate unoptimized baseline path.'
    f=read(base);pairs=optimize(f)
    dst=DIST/'FainiOrbit-VF.ttf';write(f,dst)
    report={'FainiOrbit-VF.ttf':dict(bytes=dst.stat().st_size,characters=len(f.getBestCmap()),shared_outlines=len(pairs))}
    report['FainiOrbit-VF.woff2']=dict(characters=len(f.getBestCmap()),**woff(f,DIST/'FainiOrbit-VF.woff2',True))
    print('canonical',report,flush=True)
    cmap=f.getBestCmap()
    subsets={s:[cp for cp in cmap if s.upper() in ud.name(chr(cp),'')] for s in ['Latin','Cyrillic','Georgian']}
    common=set(cmap)-set(sum(subsets.values(),[]))
    scripts=[(n,sorted(set(points)|common),dst) for n,points in subsets.items()]
    specs=[(n,w,base,args.static_dir) for n,w in [('Light',300),('Regular',400),('Medium',500),('SemiBold',600),('Bold',700)]]
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        jobs=[pool.submit(web_job,t) for t in scripts]+[pool.submit(static_job,t) for t in specs]+[pool.submit(weight_job,base)]
        for job in jobs:
            x=job.result()
            if isinstance(x,tuple):report[x[0]]=x[1]
            else:report.update(x)
            print(x,flush=True)
    (ROOT/'qa/optimized-size.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
