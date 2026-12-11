import re, struct, sys
w=open('ogs_world.bin','rb').read()
CLS=[b'ARenderList',b'OGSInventorRenderNode',b'SMxCSNBIWrapper',b'InventorOGSLODNode',b'InvLODFacesStart',b'InvLODEdgesStart',
 b'OGSBridge::SubRenderNodeCell',b'OGSBridge::SubRenderNode',b'OGSBridge::NestedSubNode',b'RenderItem',b'SimpleMesh',b'VertexFormat',b'VertexBuffer',b'AIndexBuffer',
 b'AdvancedMaterialEffectInstance',b'InventorAdvancedEffectInstance',b'InvLODNodeSrlEM',b'InvRNSrlEM',b'InvSNCSrlEM',b'InvNSNSrlEM',b'OGSSimpleLODNode',b'InvSimLODNodeSrlEM',b'ARefCounted']
pat=b'|'.join(re.escape(struct.pack('<I',len(c))+c.decode().encode('utf-16le'))+ (b'(?![\x00-\xff]\x00)' if False else b'') for c in CLS)
hdr=[m for m in re.finditer(pat,w)]
a=int(sys.argv[1]); b=int(sys.argv[2])
for k,m in enumerate(hdr[a:b]):
    s=m.start(); e=m.end(); n=struct.unpack_from('<I',w,s)[0]; cls=w[s+4:s+4+2*n].decode('utf-16le')
    nxt=hdr[a+k+1].start() if a+k+1<len(hdr) else len(w)
    body=w[e:nxt]
    extra=''
    if cls in ('OGSInventorRenderNode','InventorOGSLODNode','OGSBridge::NestedSubNode','OGSSimpleLODNode'):
        idl=struct.unpack_from('<I',body,0)[0]; r=body[4+2*idl:]
        if len(r)>=65 and r[0]==1:
            M=struct.unpack_from('<16f',r,1)
            extra='T=(%.2f,%.2f,%.2f) R0=(%.3f,%.3f,%.3f)'%(M[12],M[13],M[14],M[0],M[1],M[2])
        extra+=' len=%d'%len(r)
    if cls=='SMxCSNBIWrapper':
        idl=struct.unpack_from('<I',body,0)[0]; r=body[4+2*idl:]
        u=re.findall(rb'(?:[\x20-\x7e]\x00){2,}',r)
        extra='len=%d %s %s'%(len(r), [x.decode('utf-16le') for x in u][:4], r[:60].hex(' ') if len(r)<200 else '')
    print('%5d %8d %-32s %s'%(a+k,s,cls,extra))
