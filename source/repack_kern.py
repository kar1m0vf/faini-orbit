"""Lossless class-kerning packing for Faini Orbit 0.4. No rounding or dropped pairs.
Input: src.ttf, output.ttf, alternate tree parameters optional (see CLI)."""
import argparse, time, math, hashlib, sys
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot
from fontTools.ttLib.tables.otBase import ValueRecord
from collections import defaultdict
from scipy.cluster.hierarchy import linkage,leaves_list
from scipy.spatial.distance import squareform
import numpy as np
def read_matrix(f):
    order=f.getGlyphOrder();idx={n:i for i,n in enumerate(order)};k=len(order); ids={(0,-1):0}; pairs=[(0,-1)];vs={}
    m=np.zeros((k,k),dtype=np.uint32); flat=f['GPOS'].table; placed=set()
    kernlist=[record.Feature.LookupListIndex for record in flat.FeatureList.FeatureRecord if record.FeatureTag=='kern']
    assert len(kernlist)==1
    kernLook=kernlist[0]; assert len(kernLook)>0
    # Input kernel is unique to this exact set of non-overlapping pair lookups.
    assert all(set(rec.Feature.LookupListIndex).isdisjoint(kernLook) for rec in flat.FeatureList.FeatureRecord if rec.FeatureTag!='kern')
    for i in kernLook:
        l=flat.LookupList.Lookup[i]; assert l.LookupFlag==0
        for ss in l.SubTable:
            t=getattr(ss,'ExtSubTable',ss); assert t.Format==2 and t.ValueFormat1 in (0,4,64,68) and t.ValueFormat2==0
            left=t.Coverage.glyphs
            assert placed.isdisjoint(left),'overlapping lookup coverage';placed.update(left)
            cmap=np.array([t.ClassDef2.classDefs.get(n,0) for n in order],dtype='int')
            rows=np.zeros((t.Class1Count,t.Class2Count),dtype=np.uint32)
            for ri,r in enumerate(t.Class1Record):
                for j,c in enumerate(r.Class2Record):
                    v=c.Value1;d=getattr(v,'XAdvDevice',None)
                    assert d is None or d.DeltaFormat==0x8000
                    val=(getattr(v,'XAdvance',0) if v else 0, (d.StartSize<<16 | d.EndSize) if d else -1)
                    if val not in ids:
                        ids[val]=len(ids);pairs.append(val)
                    rows[ri,j]=ids[val]
            m[np.array([idx[x] for x in left])]=rows[np.array([t.ClassDef1.classDefs.get(x,0) for x in left])][:,cmap]
    return m,np.array(pairs,dtype='int64'),kernLook
def classcost(ass):
    nonzero=np.flatnonzero(ass)
    if not len(nonzero):return 4
    ranged=np.count_nonzero((ass!=0)&(ass!=np.roll(ass,1)))
    if ass[0] and ass[0]==ass[-1]: ranged+=1
    return min(4+6*ranged,6+2*(1+nonzero[-1]-nonzero[0]))
def pack(f, factor=1.0, metric=0, sortorder=0, maxrows=60):
    t0=time.monotonic()
    m,pairs,kernLook=read_matrix(f);order=f.getGlyphOrder()
    # Canonical numeric IDs from pair meaning, independent of previous storage.
    if sortorder!=2:
        dp=np.lexsort((pairs[:,1],pairs[:,0]));dp=dp[dp!=0];dp=np.r_[0,dp]
        invp=np.argsort(dp); m=invp[m].astype('uint32');pairs=pairs[dp]
    rows,inv=np.unique(m,axis=0,return_inverse=True); assert not np.any(rows[0])
    N,R=rows.shape; nrows=N-1
    ids=np.arange(1,N)
    dist=np.zeros((nrows,nrows),float)
    for i in range(nrows-1):
        r=rows[i+1];s=rows[i+2:]; a=s!=0;b=r!=0
        uni=np.maximum(1,np.sum(a|b,axis=1));diff=np.sum(r!=s,axis=1);eqnz=np.sum((r==s)&(a|b),axis=1)
        if metric==0: score=.7*np.sum(a!=b,axis=1)/uni+.3*diff/uni
        elif metric==1:score=diff/uni
        elif metric==2:score=.45*np.sum(a!=b,axis=1)/uni+.55*diff/uni
        elif metric==3:score=diff/len(r)
        else:score=np.sum(a!=b,axis=1)/uni
        dist[i,i+1:]=score
    z=linkage(squareform(dist+dist.T,checks=False),method="average")
    # Each group stores only unique columns; implicit all-zero class never encoded.
    reports={}; opt={}; groups={}; kids={}
    order_gids=np.arange(R)
    def material(group):
        sub=rows[group]
        uc,cinv=np.unique(sub.T,axis=0,return_inverse=True); assert not np.any(uc[0])
        if sortorder==1: # order by first occurrence
            pos=np.full(len(uc),R);np.minimum.at(pos,cinv,order_gids);oo=np.r_[0,np.argsort(pos)[np.argsort(pos)!=0]]
            ci=np.argsort(oo)[cinv];uc=uc[oo]
        else: ci=cinv
        return uc,ci
    def groupcost(gs):
        if len(gs)>maxrows:return 1e20
        uc,ci=material(gs);cells=uc.size;devuniq=len(set(pairs[uc.ravel(),1]))-1
        L=np.flatnonzero(np.isin(inv,gs));sel=len(L)
        return 45+min(2*sel,6*(1+np.count_nonzero(np.diff(L)!=1)))+classcost(ci) + 2*sel + cells*(4 if np.any(pairs[uc,1]!=-1) else 2) + factor*6*max(0,devuniq)
    for i in range(nrows):
        groups[i]=[i+1];opt[i]=groupcost(groups[i]);kids[i]=None
    for j,(l,r,*_) in enumerate(z):
        h=nrows+j;l=int(l);r=int(r);gs=groups[l]+groups[r];groups[h]=gs
        a=opt[l]+opt[r];b=groupcost(gs);kids[h]=(l,r) if a<b else None;opt[h]=min(a,b)
    chosen=[]
    def walk(q):
        if kids[q]:
            for i in kids[q]:walk(i)
        else: chosen.append(groups[q])
    walk(2*nrows-2)
    ds={}
    def device(code):
        if code>=0 and code not in ds:
            d=ot.Device();d.StartSize=int(code>>16);d.EndSize=int(code&65535);d.DeltaFormat=0x8000;ds[code]=d
        return ds.get(code)
    new=[];cache={}
    for gs in chosen:
        L=np.flatnonzero(np.isin(inv,gs));gg=sorted(gs,key=lambda x: (-int((inv==x).sum()),np.flatnonzero(inv==x)[0]))
        uc,ci=material(gg);ncol=len(uc);sub=ot.PairPos();sub.Format=2
        sub.Coverage=ot.Coverage();sub.Coverage.glyphs=[order[i] for i in L];sub.ClassDef1=ot.ClassDef();sub.ClassDef1.classDefs={order[i]:gg.index(inv[i]) for i in L if inv[i]!=gg[0]}
        sub.ClassDef2=ot.ClassDef();sub.ClassDef2.classDefs={order[i]:int(x) for i,x in enumerate(ci) if x}
        fv1=(4 if np.any(pairs[uc,0]!=0) else 0)|(64 if np.any(pairs[uc,1]!=-1) else 0)
        sub.ValueFormat1=fv1;sub.ValueFormat2=0;sub.Class1Count=len(gg);sub.Class2Count=ncol;sub.Class1Record=[]
        for row in uc.T:
            c1=ot.Class1Record();c1.Class2Record=[]
            for code in row:
                cachekey=(int(code),fv1)
                if cachekey not in cache:
                    adj,idx=pairs[code]; c2=ot.Class2Record();v=ValueRecord();c2.Value1=v;c2.Value2=None
                    if fv1&4:v.XAdvance=int(adj)
                    if fv1&64:v.XAdvDevice=device(int(idx))
                    cache[cachekey]=c2
                c1.Class2Record.append(cache[cachekey])
            sub.Class1Record.append(c1)
        ex=ot.ExtensionPos();ex.Format=1;ex.ExtensionLookupType=2;ex.ExtSubTable=sub;new.append(ex)
    # All previous left coverages disjoint, reads no inputs twice and has no Value2.
    # We dispatch via one lookup of identical flags referenced by the same feature.
    gg=f['GPOS'].table;ll=gg.LookupList;idx=kernLook[0]; assert kernLook==list(range(idx,len(ll.Lookup)))
    lookup=ot.Lookup();lookup.LookupType=9;lookup.LookupFlag=0;lookup.SubTable=new;lookup.SubTableCount=len(new)
    ll.Lookup[idx:]=[lookup];ll.LookupCount=len(ll.Lookup)
    for rec in gg.FeatureList.FeatureRecord:
        if rec.FeatureTag=='kern':rec.Feature.LookupListIndex=[idx];rec.Feature.LookupCount=1
    print('groups',len(new),'rows',nrows,'sec',round(time.monotonic()-t0,2),'largest',max(len(g) for g in chosen),flush=True)
def eq(a,b):
    am,ap,_=read_matrix(TTFont(a));bm,bp,_=read_matrix(TTFont(b))
    return np.array_equal(ap[am],bp[bm])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('out');p.add_argument('--factor',type=float,default=1);p.add_argument('--metric',type=int,default=0);p.add_argument('--sort',type=int,default=0);p.add_argument('--maxrows',type=int,default=60);p.add_argument('--woff2',action='store_true')
    a=p.parse_args();f=TTFont(a.input,recalcTimestamp=False);pack(f,a.factor,a.metric,a.sort,a.maxrows);f.flavor=None;f.save(a.out)
    print('equal',eq(a.input,a.out),flush=True)
    if a.woff2:f.flavor='woff2';f.save(a.out.replace('.ttf','.woff2'))
