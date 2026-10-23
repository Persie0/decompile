#!/usr/bin/env python3
"""Try 0x323f2c with two ELF-built native source-pyramid owners.

This reuses checkpoint188's pinned-ELF builder and its allocation stubs. The
only synthetic component is the mask-vector storage, whose entries are valid
native image wrappers with dimensions matching the built pyramids.
"""
from pathlib import Path
import runpy, json, struct

BASE = Path(__file__).resolve().parents[1] / "checkpoint188" / "native_builder_probe.py"
source = BASE.read_text()
needle = "    base_obj=u64(OWNER+8); base_desc=u64(base_obj+8) if base_obj else 0\n"
inject = r'''    # Run the original builder a second time in this same emulator. Give it a
    # separate owner/vector backing and an input plane with another pattern.
    OWNER2=OWNER+0x1000
    fields2={0x10:(8,levels),0x28:(8,levels),0x40:(8,levels),0x58:(8,levels),0x70:(24,levels)}
    for j,(off,(stride,count)) in enumerate(fields2.items()):
        base=ARENA+0x100000+j*0x10000
        uc.mem_write(OWNER2+off,struct.pack('<QQQ',base,base,base+stride*max(count,4)))
    uc.mem_write(OWNER2,bytes(16))
    src2=bytearray([0xee]*((w+5)*h))
    for yy in range(h):
        for xx in range(w): src2[yy*(w+5)+xx]=(211+xx*19+yy*31)&255
    uc.mem_write(SRC_DATA,bytes(src2))
    uc.reg_write(UC_ARM64_REG_SP,STACK+0xf000); uc.reg_write(UC_ARM64_REG_X30,RET)
    uc.reg_write(UC_ARM64_REG_X0,OWNER2); uc.reg_write(UC_ARM64_REG_X1,SRC_WRAP)
    uc.reg_write(UC_ARM64_REG_X2,0); uc.reg_write(UC_ARM64_REG_X3,levels); uc.reg_write(UC_ARM64_REG_X4,opts)
    builder2_error=None
    try: uc.emu_start(BUILDER,RET,count=20_000_000)
    except Exception as e: builder2_error=f'{type(e).__name__}: {e}'

    # Materialize a mask vector of native image-wrapper pointers. This
    # exercises the original accumulator with authentic builder-populated
    # origin/view vectors on both owners; only the mask samples are synthetic.
    mask_specs=[]
    dims=[]; dw,dh=w,h
    for lev in range(levels):
        dims.append((dw,dh)); dw,dh=dw//2+1,dh//2+1
    mask_vec=0x76000000; mask_ptrs=0x76000100
    uc.mem_map(0x77000000,0x5000,UC_PROT_ALL); uc.mem_map(0x77100000,0x3000,UC_PROT_ALL)
    for lev,(mw,mh) in enumerate(dims):
        wrap=0x77000000+lev*0x1000; dp=wrap+0x200; data=0x77100000+lev*0x1000
        st=mw+3
        raw=bytearray([0xee]*(st*mh))
        for yy in range(mh):
            for xx in range(mw): raw[yy*st+xx]=255
        uc.mem_write(data,bytes(raw)); uc.mem_write(dp,desc(data,mw,mh,st,1)); uc.mem_write(wrap+8,dp.to_bytes(8,'little'))
        uc.mem_write(mask_ptrs+lev*8,wrap.to_bytes(8,'little'))
        mask_specs.append({'level':lev,'wrapper':hex(wrap),'size':[mw,mh],'stride':st,'value':255})
    uc.mem_write(mask_vec,struct.pack('<QQQ',mask_ptrs,mask_ptrs+levels*8,mask_ptrs+levels*8))
    uc.reg_write(UC_ARM64_REG_SP,STACK+0xf000); uc.reg_write(UC_ARM64_REG_X30,RET)
    # ABI at the real callsites: parent owner, input/context owner, selector,
    # then the vector descriptor built by 0x32a6a4 in production.
    # Selector 1 addresses parent + 0xd8 + 0x50, so pass a parent base whose
    # selected record lands exactly on the second builder's 0x88-byte owner.
    parent_base=OWNER2-0xd8-0x50
    uc.reg_write(UC_ARM64_REG_X0,parent_base); uc.reg_write(UC_ARM64_REG_X1,OWNER)
    uc.reg_write(UC_ARM64_REG_X2,1); uc.reg_write(UC_ARM64_REG_X3,mask_vec)
    accum_error=None; accum_pc=[]; accum_tail=[]
    def accum_trace(emu,addr,size,user):
        accum_tail.append(hex(addr))
        del accum_tail[:-80]
        if addr in (0x323f2c,0x323bc4,0x324f80,0x324fa8,0x324fe0,RET):
            accum_pc.append({'pc':hex(addr),'x0':hex(emu.reg_read(UC_ARM64_REG_X0)),'x1':hex(emu.reg_read(UC_ARM64_REG_X1)),'x2':hex(emu.reg_read(UC_ARM64_REG_X2)),'x3':hex(emu.reg_read(UC_ARM64_REG_X3)),'lr':hex(emu.reg_read(UC_ARM64_REG_X30))})
    uc.hook_add(UC_HOOK_CODE,accum_trace)
    try: uc.emu_start(0x323f2c,RET,count=8_000_000)
    except Exception as e: accum_error=f'{type(e).__name__}: {e}'
    accum_state={'builder2_error':builder2_error,'accumulator_error':accum_error,
      'pc':hex(uc.reg_read(UC_ARM64_REG_PC)),'lr':hex(uc.reg_read(UC_ARM64_REG_X30)),
      'trace':accum_pc,'trace_tail':accum_tail,'mask_specs':mask_specs,
      'context_owner':bytes(uc.mem_read(OWNER,0x88)).hex(),
      'parent_owner':bytes(uc.mem_read(OWNER2,0x88)).hex(),
      'context_vectors':{},'parent_vectors':{}}
    for obj,key in ((OWNER,'context_vectors'),(OWNER2,'parent_vectors')):
        for off,st in ((0x10,8),(0x28,8),(0x40,8),(0x58,8),(0x70,24)):
            begin,end,cap=struct.unpack('<QQQ',uc.mem_read(obj+off,24))
            items=[]
            for pos in range(begin,end,st): items.append(bytes(uc.mem_read(pos,st)).hex())
            accum_state[key][hex(off)]={'begin':hex(begin),'end':hex(end),'items':items}
    # Per-level signed destination snapshots from the context's +0x70 vector.
    b,e,c=struct.unpack('<QQQ',uc.mem_read(OWNER+0x70,24))
    accum_state['context_signed_planes']=[]
    for pos in range(b,e,24):
        raw=bytes(uc.mem_read(pos,24)); ptr=int.from_bytes(raw[:8],'little')
        accum_state['context_signed_planes'].append({'record':raw.hex(),'view':view_desc(uc,ptr) if ptr else None})
    base_obj=u64(OWNER+8); base_desc=u64(base_obj+8) if base_obj else 0
'''
assert needle in source
source=source.replace(needle,inject+needle)
source=source.replace("'base_descriptor':plane(base_desc)}", "'base_descriptor':plane(base_desc),'accumulator_owner_attempt':accum_state}")
ns={'__file__':str(BASE),'__name__':'blend_builder_runtime'}
exec(compile(source,str(BASE),"exec"),ns)
result=ns['run']()
out=Path(__file__).with_suffix('.json')
out.write_text(json.dumps(result['accumulator_owner_attempt'],indent=2)+'\n')
print(json.dumps(result['accumulator_owner_attempt'],indent=2))
