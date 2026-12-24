"""Optimized desktop, office and web builds of the paired upright/italic family."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import argparse,json,unicodedata as ud
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools import subset
from family_metadata import set_style, STYLES
from release_metadata import update as release_update
from optimize_release import dedup,woff,write
from repack_kern import pack
ROOT=Path(__file__).resolve().parents[1];DIST=ROOT/'dist'
def read(p):return TTFont(p,recalcTimestamp=False)
def clean(f):
    f['name'].names=[n for n in f['name'].names if n.platformID!=1]
def core(f):
    clean(f);pack(f);return dedup(f)
def prefix(italic):return 'FainiOrbit-Italic' if italic else 'FainiOrbit'
def ref(italic):return ROOT/'unoptimized'/(prefix(italic)+'-VF.ttf')
def report(dst,f,extra=None):
    return str(dst.relative_to(DIST)),dict(bytes=dst.stat().st_size,characters=len(f.getBestCmap()),glyphs=len(f.getGlyphOrder()),**(extra or {}))
def static_job(t):
    italic,style,w=t
    f=instantiateVariableFont(read(ref(italic)),{'wght':w,'wdth':100},inplace=True,updateFontNames=True)
    set_style(f,style,italic,False)
    # Explicit family and PostScript style names; no variable name prefix on a static font.
    f['name'].names=[n for n in f['name'].names if n.nameID!=25 and n.platformID!=1]
    edits=core(f)
    name='Italic' if italic and style=='Regular' else style+('Italic' if italic else '')
    p=DIST/'static'/f'FainiOrbit-{name}.ttf';write(f,p)
    infos=dict([report(p,f,{'shared_outlines':len(edits)})])
    if style=='Regular':
        dest=DIST/'web'/(prefix(italic)+'-Regular-full.woff2')
        infos[str(dest.relative_to(DIST))]=dict(characters=len(f.getBestCmap()),glyphs=len(f.getGlyphOrder()),**woff(f,dest))
    print('static',name,infos,flush=True);return infos
def weight_job(italic):
    f=instantiateVariableFont(read(ref(italic)),{'wdth':100},inplace=True,updateFontNames=True)
    set_style(f,'Regular',italic,True)
    assert list(a.axisTag for a in f['fvar'].axes)==['wght']
    edits=core(f)
    # Weight-only TTF is an alternative desktop install; use no other
    # family member at the same time (same family name).
    office=DIST/'office'/(prefix(italic)+'-Weight-VF.ttf');write(f,office)
    p=DIST/'web'/(prefix(italic)+'-Weight-VF.woff2')
    info=dict([report(office,f,{'shared_outlines':len(edits)})])
    info[str(p.relative_to(DIST))]=dict(characters=len(f.getBestCmap()),glyphs=len(f.getGlyphOrder()),**woff(f,p,True))
    print('office',italic,info,flush=True);return info
def web_job(t):
    italic,n,points,full=t
    f=read(full)
    opts=subset.Options();opts.layout_features=['*'];opts.name_IDs=['*'];opts.name_legacy=False;opts.notdef_outline=True;opts.glyph_names=True
    ss=subset.Subsetter(options=opts);ss.populate(unicodes=points);ss.subset(f);clean(f)
    dst=DIST/'web'/(prefix(italic)+'-'+n+'-VF.woff2')
    info={str(dst.relative_to(DIST)):dict(characters=len(f.getBestCmap()),glyphs=len(f.getGlyphOrder()),**woff(f,dst,False))}
    print('subset',italic,n,info,flush=True);return info
def full_job(italic):
    f=read(ref(italic));edits=core(f)
    dst=DIST/(prefix(italic)+'-VF.ttf');write(f,dst)
    info=dict([report(dst,f,{'shared_outlines':len(edits)})])
    web=DIST/(prefix(italic)+'-VF.woff2');info[str(web.relative_to(DIST))]=dict(characters=len(f.getBestCmap()),glyphs=len(f.getGlyphOrder()),**woff(f,web,True))
    print('canonical',italic,info,flush=True);return info
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--style',choices=['upright','italic','both'],default='both');ap.add_argument('--jobs',type=int,default=3);a=ap.parse_args()
    styles=[False,True] if a.style=='both' else [a.style=='italic']
    all_sizes={}
    with ProcessPoolExecutor(max_workers=a.jobs) as pool:
        futures=[pool.submit(full_job,i) for i in styles]
        for job in futures:all_sizes.update(job.result())
        futures=[]
        for i in styles:
            f=read(DIST/(prefix(i)+'-VF.ttf'));cmap=f.getBestCmap()
            subsets={s:[cp for cp in cmap if s.upper() in ud.name(chr(cp),'')] for s in ['Latin','Cyrillic','Georgian']}
            shared=set(cmap)-set(sum(subsets.values(),[]))
            futures += [pool.submit(static_job,(i,n,w)) for n,w in STYLES]
            futures += [pool.submit(weight_job,i)]
            futures += [pool.submit(web_job,(i,n,sorted(set(p)|shared),DIST/(prefix(i)+'-VF.ttf'))) for n,p in subsets.items()]
        for job in futures:all_sizes.update(job.result())
    for path in sorted(DIST.rglob('*')):
        if path.suffix in ('.ttf','.woff2'):release_update(path)
    for name,info in all_sizes.items():info['bytes']=(DIST/name).stat().st_size
    q=ROOT/'qa'/'optimized-size.json';existing=json.loads(q.read_text()) if q.exists() else {}
    existing.update(all_sizes);q.write_text(json.dumps(existing,indent=2)+'\n')
if __name__=='__main__':main()
