"""Permute GDEF rows losslessly to improve Brotli compression. No delta quantisation."""
from fontTools.ttLib import TTFont
from fontTools.varLib.varStore import Object_remap_device_varidxes
from fontTools.ttLib.tables import otTables as ot
from fontTools.varLib import builder
from collections import defaultdict,Counter
import struct,sys,argparse
def items(f):
 s=f['GDEF'].table.VarStore
 return {(i<<16)+j:tuple(tuple((reg,n) for reg,n in sorted(zip(d.VarRegionIndex,row)) if n)) for i,d in enumerate(s.VarData) for j,row in enumerate(d.Item)}
def recode(font,mode):
 f=font
 g=f['GDEF'].table;s=g.VarStore
 raw=f.getTableData('GPOS');sv=items(f);pos={i:9999999+i for i in sv};freq=Counter()
 st=0
 while (j:=raw.find(b'\x80\x00',st))>=0:
  st=j+1
  if j<4:continue
  idx=struct.unpack_from('>L',raw,j-4)[0]
  if idx in sv:
   pos[idx]=min(pos[idx],j);freq[idx]+=1
 curr={key:row for key,row in sv.items()};remap={}
 if mode.startswith('keep'):
  for k,d in enumerate(s.VarData):
   ids=list(range(d.ItemCount));ids.sort(key=lambda i: pos[k<<16|i] if mode=='keep' else (-freq[k<<16|i],pos[k<<16|i]))
   d.Item=[d.Item[i] for i in ids]
   remap.update({k<<16|v:k<<16|i for i,v in enumerate(ids)})
 else:
  groups=defaultdict(list)
  for idx,vec in sv.items():
   if mode.startswith('flat'):grp=()
   elif mode.startswith('partition'): grp=tuple(reg for reg,n in vec)
   elif mode.startswith('block'): grp=pos[idx]//32768
   else:raise ValueError(mode)
   groups[grp].append(idx)
  s.VarData=[]
  for k,(grp,idxs) in enumerate(sorted(groups.items(),key=lambda kv:min(pos[i] for i in kv[1]))):
   regs=sorted({reg for idx in idxs for reg,n in sv[idx]})
   if mode.endswith('lex'): 
    sortedids=sorted(idxs,key=lambda i:tuple(dict(sv[i]).get(reg,0) for reg in regs))
   else:sortedids=sorted(idxs,key=lambda i:pos[i])
   rows=[[dict(sv[idx]).get(reg,0) for reg in regs] for idx in sortedids]
   d=builder.buildVarData(regs,rows,optimize=False);s.VarData.append(d)
   remap.update({old:(k<<16)+i for i,old in enumerate(sortedids)})
  s.VarDataCount=len(s.VarData)
 done=set()
 for t in ('GDEF','GPOS'):
  f[t].table.remap_device_varidxes(remap,done=done)
 now=items(f);assert len(sv)==len(now) and all(row==now[remap[idx]] for idx,row in sv.items())
def main():
 f=TTFont(sys.argv[1],recalcTimestamp=False);recode(f,sys.argv[3]);f.save(sys.argv[2]);f.flavor='woff2';f.save(sys.argv[2].replace('.ttf','.woff2'))
if __name__=='__main__':main()
