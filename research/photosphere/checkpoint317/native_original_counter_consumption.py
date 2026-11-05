#!/usr/bin/env python3
"""Execute GCam 8.8.225 ORIGINAL ARM64 counter loop after BL 0x314294.

Real 0x314298..0x3142ec instructions run; stop at 0x3142f0 diagnostic
or 0x314340 cleanup. These exit bodies and device data are NOT executed.
"""
import argparse, hashlib, json, struct
from pathlib import Path
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ENTRY,DIAG,DONE=0x314298,0x3142f0,0x314340
PINS={
  0x314298:("ldp","x0, x8, [sp, #0x1a0]"),
  0x3142a0:("b.eq","#0x31433c"),
  0x3142b4:("ldrsw","x12, [x0, x9]"),
  0x3142bc:("ldrsw","x10, [x10, #0x14]"),
  0x3142c0:("ldrsw","x9, [x11, x9]"),
  0x3142c8:("madd","x10, x10, x12, x13"),
  0x3142cc:("ldr","w11, [x10, x9, lsl #2]"),
  0x3142d0:("subs","w11, w11, #1"),
  0x3142d4:("b.lt","#0x3142f0"),
  0x3142d8:("str","w11, [x10, x9, lsl #2]"),
  0x3142e8:("b.lo","#0x3142a8"),
  0x3142ec:("b","#0x314340"),
}
# name, bin vector, mapped vector, initialized cells (bin,mapped,count), row byte stride
CASES=[
 ("empty_null",[],[],[],32),("empty_allocated",[],[],[],32),
 ("one_exact",[0],[1],[[0,1,1]],32),
 ("one_positive",[0],[1],[[0,1,2]],32),
 ("one_zero",[1],[2],[[1,2,0]],32),
 ("one_negative",[2],[3],[[2,3,-3]],32),
 ("one_intmin",[0],[0],[[0,0,-2147483648]],32),
 ("one_intmax",[0],[0],[[0,0,2147483647]],32),
 ("two_distinct",[0,2],[3,1],[[0,3,3],[2,1,1]],32),
 ("two_duplicate",[1,1],[2,2],[[1,2,2]],32),
 ("three_duplicate_fail",[1,1,1],[2,2,2],[[1,2,2]],32),
 ("three_late_fail",[0,1,2],[4,3,0],[[0,4,1],[1,3,2],[2,0,0]],32),
 ("four_distinct",[3,0,1,2],[0,4,2,3],[[3,0,4],[0,4,1],[1,2,7],[2,3,3]],32),
 ("padded_stride",[0,3],[4,1],[[0,4,8],[3,1,6]],48),
 ("same_col_other_bins",[0,2,3],[1,1,1],[[0,1,3],[2,1,2],[3,1,1]],32),
 ("late_negative",[3,3],[4,0],[[3,4,1],[3,0,-2]],64),
]
def s32(value):
    v=value&0xffffffff
    return v if v<0x80000000 else v-0x100000000
def run(binary,case):
    from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM,UC_HOOK_CODE
    from unicorn.arm64_const import UC_ARM64_REG_SP,UC_ARM64_REG_X22,UC_ARM64_REG_X12,UC_ARM64_REG_X9,UC_ARM64_REG_X10,UC_ARM64_REG_W11
    name,bins,mapped,cells,stride=case
    assert len(bins)==len(mapped)<=12 and stride%4==0 and stride>=20
    assert all(0<=v<4 for v in bins) and all(0<=v<5 for v in mapped)
    vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
    vm.mem_map(0x314000,0x2000);vm.mem_write(0x314000,binary[0x314000:0x316000])
    vm.mem_map(0x210000,0x5000);vm.mem_map(0x240000,0x9000);vm.mem_map(0x250000,0x2000)
    sp=0x250800;descriptor=0x240100;data=0x241000
    allocated=bool(bins) or name=="empty_allocated"
    bptr=0x210100 if allocated else 0
    mptr=0x211100 if allocated else 0
    if bins:
        vm.mem_write(bptr,struct.pack("<"+"i"*len(bins),*bins))
        vm.mem_write(mptr,struct.pack("<"+"i"*len(mapped),*mapped))
    for offset,ptr in ((0x1a0,bptr),(0x188,mptr)):
        end=ptr+len(bins)*4 if ptr else 0
        cap=ptr+max(1,len(bins))*4 if ptr else 0
        vm.mem_write(sp+offset,struct.pack("<QQQ",ptr,end,cap))
    table=bytearray(4*stride)
    for row,col,val in cells:
        assert 0<=row<4 and 0<=col<5 and -(1<<31)<=val<(1<<31)
        struct.pack_into("<i",table,row*stride+col*4,val)
    vm.mem_write(data,bytes(table))
    desc=bytearray(0x20)
    struct.pack_into("<Q",desc,0,data)
    struct.pack_into("<i",desc,0x14,stride)
    vm.mem_write(descriptor,bytes(desc))
    vm.mem_write(sp+0x148,struct.pack("<Q",descriptor))
    vm.reg_write(UC_ARM64_REG_SP,sp)
    pcs=[];attempts=[]
    def hook(uc,pc,size,ctx):
        pcs.append(pc)
        if pc==0x3142d0:
            i=uc.reg_read(UC_ARM64_REG_X22)
            row=uc.reg_read(UC_ARM64_REG_X12)
            col=uc.reg_read(UC_ARM64_REG_X9)
            old=s32(uc.reg_read(UC_ARM64_REG_W11))
            assert i==len(attempts) and (row,col)==(bins[i],mapped[i]),(name,i,row,col)
            assert uc.reg_read(UC_ARM64_REG_X10)==data+row*stride
            attempts.append({"index":i,"bin":row,"mapped":col,"old_value":old})
        elif pc==0x3142d4:
            attempts[-1]["decremented_i32"]=s32(uc.reg_read(UC_ARM64_REG_W11))
        elif pc in (DIAG,DONE):
            uc.emu_stop()
    vm.hook_add(UC_HOOK_CODE,hook)
    vm.emu_start(ENTRY,0x314400,timeout=1_000_000,count=500)
    assert pcs and pcs[-1] in (DIAG,DONE),(name,pcs[-15:])
    def snapshot(blob):
        return [[struct.unpack_from("<i",blob,r*stride+c*4)[0] for c in range(5)] for r in range(4)]
    before=snapshot(table);after=snapshot(bytes(vm.mem_read(data,len(table))))
    expected=[row[:] for row in before];bad=None;committed=0
    for i,(row,col) in enumerate(zip(bins,mapped)):
        old=expected[row][col]
        if old<=0:bad=i;break
        expected[row][col]=old-1;committed+=1
    assert after==expected,(name,before,after,expected)
    assert pcs[-1]==(DIAG if bad is not None else DONE),(name,pcs[-1])
    assert len(attempts)==committed+(bad is not None)
    for a in attempts:
        assert a["decremented_i32"]==s32(a["old_value"]-1),(name,a)
    return {"name":name,"bins":bins,"mapped_indices":mapped,"stride_bytes":stride,
            "initial_table":before,"final_table":after,"original_attempts":attempts,
            "original_committed_decrements":committed,"original_first_diagnostic_index":bad,
            "original_exit_pc":hex(pcs[-1]),"original_instruction_trace":[hex(pc) for pc in pcs],
            "original_arm64_counter_loop_executed":True}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("elf",type=Path)
    p.add_argument("--output",type=Path,default=Path("checkpoint317-original-counter-consumption.json"))
    a=p.parse_args();binary=a.elf.read_bytes()
    assert hashlib.sha256(binary).hexdigest()==SHA
    from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
    md=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    for pc,want in PINS.items():
        ins=list(md.disasm(binary[pc:pc+4],pc))
        assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==want,(hex(pc),want,ins)
    cases=[run(binary,c) for c in CASES]
    report={"checkpoint":317,"original_elf_sha256":SHA,
            "original_caller_bl_pc":"0x314294","original_entry_pc":hex(ENTRY),
            "original_diagnostic_pc":hex(DIAG),"original_cleanup_pc":hex(DONE),
            "original_bin_vector_stack_offset":0x1a0,
            "original_mapped_vector_stack_offset":0x188,
            "original_table_descriptor_stack_offset":0x148,
            "original_exact_opcode_pins":len(PINS),
            "original_fixture_count":len(cases),
            "original_attempt_count":sum(len(x["original_attempts"]) for x in cases),
            "original_write_count":sum(x["original_committed_decrements"] for x in cases),
            "original_diagnostic_count":sum(x["original_first_diagnostic_index"] is not None for x in cases),
            "original_bounded_arm64_counter_loop_executed":True,
            "original_diagnostic_handler_and_cleanup_executed":False,
            "original_android_device_execution":False,"cases":cases}
    a.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print("CHECKPOINT317_ORIGINAL_COUNTER_CONSUMPTION_PASS",report["original_fixture_count"],report["original_attempt_count"],report["original_write_count"],report["original_diagnostic_count"],len(PINS))
if __name__=="__main__":
    main()
