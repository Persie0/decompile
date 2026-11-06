#!/usr/bin/env python3
"""Checkpoint334: original FOV owner pointer bridge into AlignmentEstimator.

Statically pin the exact FOV caller, registration setup, factory and
collector ABI. Source-execute *only* original constructor store at
0x11c9ac to confirm the forwarded external FOV owner pointer is kept
in AlignmentEstimator +0x270. Print the exact adjacent vtable+0x20
getter body; its calling behavior is not asserted in this script.

The stored owner pointer targets FOV's X21=SP+0xd0; its +0x48 header is
the vector used by 0x318770. This proves pointer reachability from
model to caller-owned records, NOT that AlignmentEstimator+0xf8
vector is the same header or that original statuses were produced.
"""
import argparse,hashlib,json,struct
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM,UC_HOOK_CODE
from unicorn.arm64_const import UC_ARM64_REG_X19,UC_ARM64_REG_X21
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
STORE=0x11c9ac
STOP=0x11c9b0
MODEL=0x241000
EXTERNAL=0x243000
VTABLE_SLOT=0x3fdca0+0x20

def main():
    p=argparse.ArgumentParser()
    p.add_argument("elf",type=Path)
    p.add_argument("--output",type=Path,default=Path("checkpoint334-fov-owner-bridge.json"))
    args=p.parse_args()
    b=args.elf.read_bytes()
    assert hashlib.sha256(b).hexdigest()==SHA
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    pins={
        0xf0ff8:("add","x21, sp, #0xd0"),
        0xf1014:("add","x5, sp, #0xd0"),
        0xf105c:("bl","#0xf1cd0"),
        0xf10a8:("bl","#0xf213c"),
        0xf10c4:("bl","#0xf1d48"),
        0xf10d0:("add","x0, x21, #0x48"),
        0xf1cf8:("mov","x1, x5"),
        0xf1cfc:("bl","#0x11c86c"),
        0xf1d08:("str","x8, [x20, #0x10]"),
        0x11c888:("mov","x21, x1"),
        0x11c94c:("str","q0, [x8, #0xf8]!"),
        0x11c9ac:("str","x21, [x19, #0x270]"),
        0xf213c:("ldr","x0, [x0, #0x10]"),
        0xf2144:("ldr","x2, [x8, #0x20]"),
        0xf2148:("br","x2"),
    }
    for pc,expected in pins.items():
        ins=list(cs.disasm(b[pc:pc+4],pc))
        assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==expected,(hex(pc),expected,ins)
    print("CHECKPOINT334_BRIDGE_PINS",len(pins))
    for pc in range(0x11d548,0x11d580,4):
        instruction=list(cs.disasm(b[pc:pc+4],pc))
        assert len(instruction)==1
        i=instruction[0]
        print("CHECKPOINT334_GETTER",hex(pc),i.mnemonic,i.op_str)

    source_cases=[]
    for j in range(12):
        value=EXTERNAL+j*0x80
        vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
        vm.mem_map(0x11c000,0x2000)
        vm.mem_write(0x11c000,b[0x11c000:0x11e000])
        vm.mem_map(0x240000,0x10000)
        before=bytearray((i*29+j*17)&255 for i in range(0x278))
        vm.mem_write(MODEL,bytes(before))
        vm.reg_write(UC_ARM64_REG_X19,MODEL)
        vm.reg_write(UC_ARM64_REG_X21,value)
        pcs=[]
        def hook(u,pc,size,user):
            pcs.append(pc)
            if pc==STOP:u.emu_stop()
        vm.hook_add(UC_HOOK_CODE,hook)
        vm.emu_start(STORE,STOP+4,timeout=1000000,count=10)
        assert pcs==[STORE,STOP],(j,pcs)
        after=bytes(vm.mem_read(MODEL,len(before)))
        expected=bytearray(before)
        struct.pack_into("<Q",expected,0x270,value)
        assert after==bytes(expected),(j,after[0x270:0x278],value)
        source_cases.append({
            "original_external_owner_pointer":hex(value),
            "original_model_270_pointer":hex(struct.unpack_from("<Q",after,0x270)[0]),
            "original_model_f8_header_unchanged":after[0xf8:0x110]==before[0xf8:0x110],
            "original_stop_pc":hex(pcs[-1]),
        })
        print("CHECKPOINT334_OWNER_STORE_PASS",j,hex(value))
    report={
        "checkpoint":334,"elf_sha256":SHA,"opcode_pins":len(pins),
        "original_factory_owner_store_source_executed":True,
        "original_FOV_caller_source_executed":False,
        "original_complete_factory_source_executed":False,
        "original_model_f8_to_fov_48_alias_verified":False,
        "original_real_pair_record_producer_executed":False,
        "source_cases":source_cases,
    }
    args.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print("CHECKPOINT334_OWNER_BRIDGE_PASS",len(source_cases),len(pins))

if __name__=="__main__":
    main()
