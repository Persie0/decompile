#!/usr/bin/env python3
"""Directly execute native base predictor 0x3a3d48 on synthetic u8 planes."""
from __future__ import annotations
import hashlib, json, random
from pathlib import Path
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE, UC_PROT_ALL
from unicorn.arm64_const import *
ROOT=Path(__file__).resolve().parents[3]
ELF=ROOT/"research/native/liblightcycle.so"
SHA256="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
PREDICT=0x3A3D48
PREDICT_AND_Q7=0x3A3A8C
IMAGE_CREATE=0xF0B28
RET=0x70000000; STACK=0x71000000
SRC_WRAP=0x72000000; SRC_DESC=0x72001000; SRC_DATA=0x72100000
DST_WRAP=0x73000000; DST_DESC=0x73001000; DST_DATA=0x73100000
TMP_DESC=0x74001000; TMP_DATA=0x74100000

def desc(data:int,width:int,height:int,stride:int)->bytes:
    raw=bytearray(0x30)
    raw[0:8]=data.to_bytes(8,"little")
    raw[8:12]=width.to_bytes(4,"little",signed=True)
    raw[12:16]=height.to_bytes(4,"little",signed=True)
    raw[20:24]=stride.to_bytes(4,"little",signed=True)
    raw[32:40]=(1).to_bytes(8,"little")
    return bytes(raw)

def reduce_axis(values,axis):
    """Independent byte-domain separable equation for comparison only."""
    height,width=len(values),len(values[0]); n=width if axis==1 else height
    out_n=n//2+1
    def at(line,center):
        if center==0: return (11*line[0]+4*line[1]+line[2]+8)>>4
        if n&1 and center==n-1: return (line[n-3]+4*line[n-2]+11*line[n-1]+8)>>4
        if not n&1 and center==n: return (line[n-2]+15*line[n-1]+8)>>4
        if not n&1 and center==n-2: return (line[n-4]+4*line[n-3]+6*line[n-2]+5*line[n-1]+8)>>4
        return (line[center-2]+4*line[center-1]+6*line[center]+4*line[center+1]+line[center+2]+8)>>4
    if axis==1: return [[at(row,2*x) for x in range(out_n)] for row in values]
    columns=[[values[y][x] for y in range(height)] for x in range(width)]
    reduced=[[at(col,2*y) for y in range(out_n)] for col in columns]
    return [[reduced[x][y] for x in range(width)] for y in range(out_n)]

def run(width:int,height:int,src_stride_pad:int=3,dst_stride_pad:int=4,source_values=None,include_pixels:bool=True,entry:int=PREDICT)->dict:
    assert width>=3 and height>=3
    uc=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
    with ELF.open("rb") as f:
        elf=ELFFile(f); loads=[s for s in elf.iter_segments() if s["p_type"]=="PT_LOAD"]
        start=min(s["p_vaddr"] for s in loads)&~0xfff
        end=(max(s["p_vaddr"]+s["p_memsz"] for s in loads)+0xfff)&~0xfff
    uc.mem_map(start,end-start,UC_PROT_ALL)
    with ELF.open("rb") as f:
        elf=ELFFile(f)
        for seg in (s for s in elf.iter_segments() if s["p_type"]=="PT_LOAD"):
            uc.mem_write(seg["p_vaddr"],seg.data())
    for a in (RET,STACK,SRC_WRAP,SRC_DATA,DST_WRAP,DST_DATA,TMP_DESC,TMP_DATA): uc.mem_map(a,0x10000,UC_PROT_ALL)
    out_w,out_h=width//2+1,height//2+1
    src_stride=width+src_stride_pad
    dst_stride=out_w*2+dst_stride_pad
    rng=random.Random(width*65537+height)
    src=bytearray([0xcc]*(src_stride*height)); logical=[]
    for y in range(height):
        row=[]
        for x in range(width):
            v=source_values[y][x] if source_values is not None else rng.randrange(256)
            row.append(v); src[y*src_stride+x]=v
        logical.append(row)
    uc.mem_write(SRC_DATA,bytes(src))
    uc.mem_write(SRC_DESC,desc(SRC_DATA,width,height,src_stride))
    uc.mem_write(SRC_WRAP+8,SRC_DESC.to_bytes(8,"little"))
    uc.mem_write(DST_DATA,bytes([0xa7]*(dst_stride*out_h)))
    uc.mem_write(DST_DESC,desc(DST_DATA,out_w,out_h,dst_stride))
    uc.mem_write(DST_WRAP+8,DST_DESC.to_bytes(8,"little"))
    events=[]
    watched={entry:0, PREDICT:0, PREDICT_AND_Q7:0,
             0x3A3B00:0, 0x3A3B30:0, 0x3A3B34:0}
    def hook(emu,address,size,user_data):
        if address in watched:
            watched[address]+=1
        if address==0x3f1a98:
            events.append({"intercept":"wrapper_destructor","address":hex(address)})
            emu.reg_write(UC_ARM64_REG_PC,emu.reg_read(UC_ARM64_REG_X30)); return
        if address!=IMAGE_CREATE:return
        w=emu.reg_read(UC_ARM64_REG_X0); h=emu.reg_read(UC_ARM64_REG_X1)
        ch=emu.reg_read(UC_ARM64_REG_X2); bits=emu.reg_read(UC_ARM64_REG_X3); target=emu.reg_read(UC_ARM64_REG_X4)
        assert (w,h,ch)==(out_w,height+(height%2==0),1),(w,h,ch,bits)
        uc.mem_write(TMP_DESC,desc(TMP_DATA,w,h,w))
        uc.mem_write(target,TMP_DESC.to_bytes(8,"little"))
        uc.mem_write(TMP_DATA,bytes([0]*(w*h)))
        events.append({"intercept":"image_constructor_allocator_only","address":hex(address),"width":w,"height":h,"channels":ch,"bits":bits})
        emu.reg_write(UC_ARM64_REG_X0,1); emu.reg_write(UC_ARM64_REG_PC,emu.reg_read(UC_ARM64_REG_X30))
    uc.hook_add(UC_HOOK_CODE,hook)
    uc.reg_write(UC_ARM64_REG_SP,STACK+0xf000); uc.reg_write(UC_ARM64_REG_X30,RET)
    uc.reg_write(UC_ARM64_REG_X0,SRC_WRAP); uc.reg_write(UC_ARM64_REG_X1,DST_WRAP)
    uc.emu_start(entry,RET,count=50_000_000)
    return_pc=uc.reg_read(UC_ARM64_REG_PC)
    assert return_pc==RET,(hex(entry),hex(return_pc),"native emulation did not reach RET sentinel")
    event_kinds=[event["intercept"] for event in events]
    assert event_kinds==["image_constructor_allocator_only","wrapper_destructor","wrapper_destructor"],(entry,events)
    assert events[0]["address"]==hex(IMAGE_CREATE) and events[0]["channels"]==1 and events[0]["bits"]==8,events
    assert watched[PREDICT]>0,(entry,watched)
    if entry==PREDICT_AND_Q7:
        assert watched[PREDICT_AND_Q7]>0 and (watched[0x3A3B00]+watched[0x3A3B30]+watched[0x3A3B34])>0,(entry,watched)
    else:
        assert watched[PREDICT_AND_Q7]==0,(entry,watched)
    dst=bytes(uc.mem_read(DST_DATA,dst_stride*out_h)); result=[]
    for y in range(out_h):
        row=[]
        for x in range(out_w):
            i=y*dst_stride+x*2; row.append(int.from_bytes(dst[i:i+2],"little",signed=True))
        result.append(row)
        assert dst[y*dst_stride+out_w*2:(y+1)*dst_stride]==bytes([0xa7])*dst_stride_pad
    expected=reduce_axis(reduce_axis(logical,1),0)
    if entry==PREDICT_AND_Q7:
        expected=[[((value*128+32768)%65536)-32768 for value in row] for row in expected]
    assert result==expected,(width,height,result,expected)
    packed=b"".join(int(v).to_bytes(2,"little",signed=True) for row in result for v in row)
    case={"source_size":[width,height],"destination_size":[out_w,out_h],"source_stride_bytes":src_stride,"destination_stride_bytes":dst_stride,"entry":hex(entry),"executed_predictor":"0x3a3d48","emulation_completed":True,"return_pc":hex(return_pc),"watched_native_instruction_hits":{hex(a):n for a,n in watched.items() if n},"constructor_intercept_count":sum(e["intercept"]=="image_constructor_allocator_only" for e in events),"destructor_intercept_count":sum(e["intercept"]=="wrapper_destructor" for e in events),"expected_hook_sequence_asserted":event_kinds,"constructor_intercepts_only":events,"destination_padding_preserved":True,"exact_vs_independent_byte_domain_reference":True,"destination_sha256":hashlib.sha256(packed).hexdigest()}
    if include_pixels:
        case["source_pixels_u8"]=logical
        case["destination_pixels_i16"]=result
    return case

def main():
    digest=hashlib.sha256(ELF.read_bytes()).hexdigest(); assert digest==SHA256
    sizes=[(3,3),(4,4),(5,4),(4,5),(5,5),(6,6),(7,8),(8,7),(17,5),(18,6),(33,5),(34,6)]
    results=[run(w,h) for w,h in sizes]
    top_left_impulse=[[255 if (x,y)==(0,0) else 0 for x in range(7)] for y in range(7)]
    bottom_right_impulse=[[255 if (x,y)==(5,5) else 0 for x in range(6)] for y in range(6)]
    results.append(run(7,7,source_values=top_left_impulse))
    results.append(run(6,6,source_values=bottom_right_impulse))
    print(json.dumps({"function":"0x3a3d48","elf_sha256":digest,"case_count":len(results),"results":results},indent=2))

def corpus_main():
    digest=hashlib.sha256(ELF.read_bytes()).hexdigest(); assert digest==SHA256
    dims=[3,4,5,6,7,8,9,15,16,17,32,33,34]
    results=[run(w,h,include_pixels=False) for w in dims for h in dims]
    print(json.dumps({"function":"0x3a3d48","elf_sha256":digest,"case_count":len(results),"reference":"two byte-domain passes with [11,4,1], [1,4,6,4,1], odd [1,4,11], even [1,4,6,5] and [1,15], +8 >> 4 after each pass","all_exact_vs_independent_reference":all(r["exact_vs_independent_byte_domain_reference"] for r in results),"all_output_padding_preserved":all(r["destination_padding_preserved"] for r in results),"results":results},indent=2))

def q7_main():
    digest=hashlib.sha256(ELF.read_bytes()).hexdigest(); assert digest==SHA256
    sizes=[(3,3),(4,4),(5,4),(4,5),(17,5),(18,6),(33,5),(34,6)]
    results=[run(w,h,entry=PREDICT_AND_Q7) for w,h in sizes]
    print(json.dumps({"function":"0x3a3a8c","elf_sha256":digest,"case_count":len(results),"meaning":"execute 0x3a3d48 then native signed-halfword left shift by 7","all_exact_vs_independent_reference":all(r["exact_vs_independent_byte_domain_reference"] for r in results),"results":results},indent=2))

if __name__=="__main__":
    import sys
    if sys.argv[1:]==["--corpus"]: corpus_main()
    elif sys.argv[1:]==["--q7"]: q7_main()
    else: main()
