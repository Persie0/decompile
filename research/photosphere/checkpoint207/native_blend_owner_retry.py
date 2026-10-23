#!/usr/bin/env python3
"""Try 0x323f2c with two ELF-built native source-pyramid owners.

This reuses checkpoint188's pinned-ELF builder and its allocation stubs. The
mask-vector storage is synthetic, with valid native image wrappers matching
the built pyramids. Optional larger controlled-contrast inputs exercise both
median eligibility vectors and the gain clamps. No image arithmetic is stubbed.
"""
from pathlib import Path
import runpy, json, struct, sys, hashlib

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
    uc.mem_map(0x77000000,0x5000,UC_PROT_ALL); uc.mem_map(0x77100000,0x30000,UC_PROT_ALL)
    for lev,(mw,mh) in enumerate(dims):
        wrap=0x77000000+lev*0x1000; dp=wrap+0x200; data=0x77100000+lev*0x10000
        st=mw+3
        raw=bytearray([0xee]*(st*mh))
        for yy in range(mh):
            for xx in range(mw): raw[yy*st+xx]=255
        uc.mem_write(data,bytes(raw)); uc.mem_write(dp,desc(data,mw,mh,st,1)); uc.mem_write(wrap+8,dp.to_bytes(8,'little'))
        uc.mem_write(mask_ptrs+lev*8,wrap.to_bytes(8,'little'))
        mask_specs.append({'level':lev,'wrapper':hex(wrap),'size':[mw,mh],'stride':st,'value':255})
    uc.mem_write(mask_vec,struct.pack('<QQQ',mask_ptrs,mask_ptrs+levels*8,mask_ptrs+levels*8))
    def owned_planes(obj):
        output=[]
        pointers=int.from_bytes(uc.mem_read(obj+0x10,8),'little')
        for lev in range(levels):
            wrap=int.from_bytes(uc.mem_read(obj+8 if lev==0 else pointers+lev*8,8),'little')
            v=view_desc(uc,wrap)
            data=int(v['data'],16); ww=v['w']; hh=v['h']; st=v['stride']
            rows=[]
            for yy in range(hh):
                raw=bytes(uc.mem_read(data+yy*st,ww*(1 if lev==0 else 2)))
                rows.append(list(struct.unpack('<'+('b' if lev==0 else 'h')*ww,raw)))
            output.append({'level':lev,'width':ww,'height':hh,'rows':rows})
        return output
    source_before=owned_planes(OWNER)
    canvas_before=owned_planes(OWNER2)
    uc.reg_write(UC_ARM64_REG_SP,STACK+0xf000); uc.reg_write(UC_ARM64_REG_X30,RET)
    # ABI at the real callsites: parent owner, input/context owner, selector,
    # then the vector descriptor built by 0x32a6a4 in production.
    # Selector 1 addresses parent + 0x88 + 0x50 = parent + 0xd8; pass a base whose
    # selected record lands exactly on the second builder's 0x88-byte owner.
    parent_base=OWNER2-0xd8
    uc.mem_write(parent_base+0x10,struct.pack('<i',probe_depth))
    uc.reg_write(UC_ARM64_REG_X0,parent_base); uc.reg_write(UC_ARM64_REG_X1,OWNER)
    uc.reg_write(UC_ARM64_REG_X2,1); uc.reg_write(UC_ARM64_REG_X3,mask_vec)
    accum_error=None; accum_pc=[]; accum_tail=[]; pixel_stores={}; contrast_trace=[]; weighted_gains={}; byte_examples=[]
    def accum_trace(emu,addr,size,user):
        if addr==0x32b42c:
            emu.reg_write(UC_ARM64_REG_PC,0x32b430); return
        accum_tail.append(hex(addr))
        del accum_tail[:-80]
        if addr==0x325098:
            sp=emu.reg_read(UC_ARM64_REG_SP)
            begin1=emu.reg_read(UC_ARM64_REG_X24); end1=emu.reg_read(UC_ARM64_REG_X29)
            begin2=int.from_bytes(emu.mem_read(sp+0xb0,8),'little'); end2=emu.reg_read(UC_ARM64_REG_X25)
            def signed16(x): return (x&65535)-65536 if x&32768 else x&65535
            contrast_trace.append({'pc':hex(addr),'sample_counts':[(end1-begin1)//2,(end2-begin2)//2],
                'medians':[signed16(emu.reg_read(UC_ARM64_REG_W20)),signed16(emu.reg_read(UC_ARM64_REG_W9))]})
        if addr in (0x3250e8,0x32511c):
            raw=emu.reg_read(UC_ARM64_REG_S9)
            contrast_trace.append({'pc':hex(addr),'gain':struct.unpack('<f',struct.pack('<I',raw))[0],'gain_f32_le':struct.pack('<I',raw).hex()})
        if addr in (0x324f80,0x324620):
            raw=emu.reg_read(UC_ARM64_REG_S9); key=hex(addr)+':'+struct.pack('<I',raw).hex()
            weighted_gains[key]=weighted_gains.get(key,0)+1
        if addr==0x324680 and len(byte_examples)<16:
            def signed8(v): return (v&255)-256 if v&128 else v&255
            pos=emu.reg_read(UC_ARM64_REG_X16)
            dst=emu.reg_read(UC_ARM64_REG_X14)+pos; src=emu.reg_read(UC_ARM64_REG_X13)+pos
            byte_examples.append({'destination':signed8(emu.mem_read(dst,1)[0]),'source':signed8(emu.mem_read(src,1)[0]),'result':signed8(emu.reg_read(UC_ARM64_REG_W17)),
                'gain_f32_le':struct.pack('<I',emu.reg_read(UC_ARM64_REG_S9)).hex()})
        if addr in (0x324460,0x324fe0,0x324680):
            pixel_stores[hex(addr)]=pixel_stores.get(hex(addr),0)+1
        if addr in (0x323f2c,RET):
            accum_pc.append({'pc':hex(addr),'x0':hex(emu.reg_read(UC_ARM64_REG_X0)),'x1':hex(emu.reg_read(UC_ARM64_REG_X1)),'x2':hex(emu.reg_read(UC_ARM64_REG_X2)),'x3':hex(emu.reg_read(UC_ARM64_REG_X3)),'lr':hex(emu.reg_read(UC_ARM64_REG_X30))})
    uc.hook_add(UC_HOOK_CODE,accum_trace)
    try: uc.emu_start(0x323f2c,RET,count=8_000_000)
    except Exception as e: accum_error=f'{type(e).__name__}: {e}'
    source_after=owned_planes(OWNER)
    canvas_after=owned_planes(OWNER2)
    accum_state={'builder2_error':builder2_error,'accumulator_error':accum_error,
      'depth':probe_depth,'mask_fill':probe_mask,'pixel_store_counts':pixel_stores,'contrast_trace':contrast_trace,'weighted_gain_f32_counts':weighted_gains,'byte_examples':byte_examples,
      'source_before':source_before,'source_after':source_after,
      'canvas_before':canvas_before,'canvas_after':canvas_after,
      'source_unchanged':source_before==source_after,'canvas_changed':canvas_before!=canvas_after,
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
    # Reconstruct the same canvas owner written by the accumulator, retaining
    # original pyramid math and skipping only its final cleanup/destruction.
    collapse_error=None
    uc.reg_write(UC_ARM64_REG_SP,STACK+0xf000); uc.reg_write(UC_ARM64_REG_X30,RET)
    uc.reg_write(UC_ARM64_REG_X0,OWNER2); uc.reg_write(UC_ARM64_REG_X1,1)
    try: uc.emu_start(0x32b348,RET,count=2_000_000)
    except Exception as e: collapse_error=f'{type(e).__name__}: {e}'
    accum_state['collapse_error']=collapse_error
    accum_state['collapse_return_pc']=hex(uc.reg_read(UC_ARM64_REG_PC))
    if collapse_error is None:
        wrap=int.from_bytes(uc.mem_read(OWNER2+8,8),'little')
        v=view_desc(uc,wrap); data=int(v['data'],16)
        accum_state['collapsed_canvas']={'width':v['w'],'height':v['h'],
            'rows':[list(uc.mem_read(data+yy*v['stride'],v['w'])) for yy in range(v['h'])]}
    base_obj=u64(OWNER+8); base_desc=u64(base_obj+8) if base_obj else 0
'''
assert needle in source
source=source.replace(needle,inject+needle)
source=source.replace("'base_descriptor':plane(base_desc)}", "'base_descriptor':plane(base_desc),'accumulator_owner_attempt':accum_state}")
ns={'__file__':str(BASE),'__name__':'blend_builder_runtime'}
ns['probe_depth']=int(sys.argv[1]) if len(sys.argv)>1 else 0
ns['probe_mask']=int(sys.argv[2]) if len(sys.argv)>2 else 1
assert ns['probe_depth'] in (0,2) and ns['probe_mask'] in (0,1,255)
source=source.replace('raw[yy*st+xx]=255','raw[yy*st+xx]=probe_mask')
source=source.replace("'value':255", "'value':probe_mask")
probe_w=int(sys.argv[3]) if len(sys.argv)>3 else 9
probe_h=int(sys.argv[4]) if len(sys.argv)>4 else 7
pattern=sys.argv[5] if len(sys.argv)>5 else 'ramps'
mask_pattern=sys.argv[6] if len(sys.argv)>6 else 'full'
assert mask_pattern in ('full','split','stripes')
if mask_pattern=='split':
    source=source.replace('raw[yy*st+xx]=probe_mask','raw[yy*st+xx]=probe_mask if xx>=mw//2 else 0')
if mask_pattern=='stripes':
    source=source.replace('raw[yy*st+xx]=probe_mask','raw[yy*st+xx]=probe_mask if (xx//8)%2 else 0')
assert pattern in ('ramps','gain2','gain3','gain7','gainthird')
if pattern!='ramps':
    # Same phase on both owners, with controlled contrast amplitude. Biases
    # keep every source byte in range; no pyramid/coefficient math is stubbed.
    low='112+((x*37+y*59+13)&31)'
    high='16+7*((x*37+y*59+13)&31)' if pattern=='gain7' else '80+3*((x*37+y*59+13)&31)'
    if pattern=='gain2': high='96+2*((x*37+y*59+13)&31)'
    first,second=(high,low) if pattern=='gainthird' else (low,high)
    source=source.replace('v=(x*37+y*59+13)&255',f'v={first}')
    source=source.replace('(211+xx*19+yy*31)&255',second.replace('x*','xx*').replace('y*','yy*'))
exec(compile(source,str(BASE),"exec"),ns)
result=ns['run'](probe_w,probe_h)
suffix='' if (probe_w,probe_h,pattern)==(9,7,'ramps') else f'-{probe_w}x{probe_h}-{pattern}-{mask_pattern}'
out=Path(__file__).with_name(f'native-blend-owner-depth{ns["probe_depth"]}-mask{ns["probe_mask"]}{suffix}.json')
state=result['accumulator_owner_attempt']
state['builder1_error']=result['error']; state['bad_memory']=result['bad_memory']; state['elf_sha256']=ns['SHA']
state['source_size']=[probe_w,probe_h]; state['pattern']=pattern; state['mask_pattern']=mask_pattern
if probe_w*probe_h>1000:
    # Keep complete small oracle planes; larger contrast traces retain exact
    # plane hashes/counts and collapsed output hash instead of bulky rows.
    for key in ('source','canvas'):
        for before,after in zip(state[key+'_before'],state[key+'_after']):
            a=[v for row in before['rows'] for v in row]; b=[v for row in after['rows'] for v in row]
            after['changed_samples']=sum(x!=y for x,y in zip(a,b))
    for key in ('source_before','source_after','canvas_before','canvas_after'):
        for plane in state[key]:
            vals=[v for row in plane.pop('rows') for v in row]
            code='b' if plane['level']==0 else 'h'
            plane['sha256']=hashlib.sha256(struct.pack('<'+code*len(vals),*vals)).hexdigest()
    if 'collapsed_canvas' in state:
        plane=state['collapsed_canvas']; raw=bytes(v for row in plane.pop('rows') for v in row)
        plane['sha256']=hashlib.sha256(raw).hexdigest(); plane['first_32_bytes']=raw[:32].hex()
out.write_text(json.dumps(state,indent=2)+'\n')
state=result['accumulator_owner_attempt']
print(json.dumps({k:state[k] for k in ['depth','mask_fill','builder2_error','accumulator_error','pc','source_unchanged','canvas_changed','pixel_store_counts','collapse_error','collapse_return_pc','contrast_trace','weighted_gain_f32_counts']}))
