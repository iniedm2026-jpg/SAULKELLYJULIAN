import re, struct, collections, sys
w=open('ogs_world.bin','rb').read()
CLASSES=[b'ARenderList',b'OGSInventorRenderNode',b'SMxCSNBIWrapper',b'InventorOGSLODNode',b'InvLODFacesStart',b'InvLODEdgesStart',
 b'OGSBridge::SubRenderNode',b'OGSBridge::SubRenderNodeCell',b'OGSBridge::NestedSubNode',b'RenderItem',b'SimpleMesh',b'VertexFormat',b'VertexBuffer',b'AIndexBuffer',
 b'AdvancedMaterialEffectInstance',b'InventorAdvancedEffectInstance',b'InvLODNodeSrlEM',b'InvRNSrlEM',b'InvSNCSrlEM',b'InvNSNSrlEM',b'OGSSimpleLODNode',b'InvSimLODNodeSrlEM',b'ARefCounted']
pat=b'|'.join(re.escape(struct.pack('<I',len(c))+c.decode().encode('utf-16le')) for c in CLASSES)
hdr=[(m.start(),m.end()) for m in re.finditer(pat,w)]
print('headers',len(hdr))
objs=[]
for k,(s,e) in enumerate(hdr):
    n=struct.unpack_from('<I',w,s)[0]; cls=w[s+4:s+4+2*n].decode('utf-16le')
    nxt=hdr[k+1][0] if k+1<len(hdr) else len(w)
    objs.append((s,cls,e,nxt))
want=sys.argv[1] if len(sys.argv)>1 else 'VertexBuffer'
cnt=0
for s,cls,e,nxt in objs:
    if cls!=want: continue
    body=w[e:nxt]
    # ID
    idl=struct.unpack_from('<I',body,0)[0] if len(body)>=4 else 0
    oid=body[4:4+2*idl].decode('utf-16le','replace') if 0<idl<40 else ''
    rest=body[4+2*idl:] if 0<idl<40 else body
    print(s,cls,oid,len(rest),rest[:90].hex(' '))
    cnt+=1
    if cnt>=int(sys.argv[2] if len(sys.argv)>2 else 12): break
