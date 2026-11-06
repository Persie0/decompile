#!/usr/bin/env python3
"""Checkpoint327 source-exec original ARM64 FOV status copy.

Nonlocal helper calls are RET-stubbed; this does not execute the full
constructor, original registration, vector growth or camera optimizer.
"""
import argparse,hashlib,json,struct
from pathlib import Path
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm64_const import UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2, UC_ARM64_REG_X19, UC_ARM64_REG_X20, UC_ARM64_REG_SP
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
parser=argparse.ArgumentParser(description="Run source-original GCam pair helper status-copy fragment")
parser.add_argument("elf",type=Path)
parser.add_argument("--output",type=Path,default=Path("checkpoint327-original-status-transfer.json"))
args=parser.parse_args()
binary=args.elf.read_bytes()
assert hashlib.sha256(binary).hexdigest()=="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
pins={0x3170c4:("ldp","q1, q0, [x0]"),0x3170e4:("str","w8, [x2, #0x20]"),0x3170f8:("bl","#0x3f2d5c"),0x317124:("bl","#0x3cd2bc"),0x317128:("ldr","w8, [x20, #0x40]"),0x31712c:("str","w8, [x19, #0x40]")}
cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
for pc,exp in pins.items():
    i=list(cs.disasm(binary[pc:pc+4],pc))
    assert len(i)==1 and (i[0].mnemonic,i[0].op_str)==exp,(pc,exp,i)
cases=[]
for status in [0,1,2,3,9,0x10000,0x80000000,0xffffffff]:
    vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
    vm.mem_map(0x317000,0x1000)
    vm.mem_write(0x317000,binary[0x317000:0x318000])
    vm.mem_map(0x3f2000,0x2000)
    vm.mem_map(0x3cd000,0x1000)
    vm.mem_write(0x3f2d5c,b"\xc0\x03\x5f\xd6")
    vm.mem_write(0x3cd2bc,b"\xc0\x03\x5f\xd6")
    vm.mem_map(0x240000,0x4000)
    vm.mem_map(0x250000,0x2000)
    SRC,DST,SP=0x241000,0x242000,0x250800
    data=bytearray(128)
    for i in range(40):data[i]=(i*19+5)&255
    data[0x28]=0
    data[0x40:0x44]=struct.pack("<I",status)
    data[0x44:0x4c]=struct.pack("<ii",-7,9)
    vm.mem_write(SRC,bytes(data))
    vm.mem_write(DST,b"\xa5"*128)
    vm.reg_write(UC_ARM64_REG_X0,SRC)
    vm.reg_write(UC_ARM64_REG_X1,1)
    vm.reg_write(UC_ARM64_REG_X2,DST)
    vm.reg_write(UC_ARM64_REG_SP,SP)
    pcs=[]
    def hook(u,pc,size,_):
        pcs.append(pc)
        if pc==0x317130:u.emu_stop()
    vm.hook_add(UC_HOOK_CODE,hook)
    vm.emu_start(0x3170c4,0x317134,timeout=1000000,count=120)
    assert pcs[-1]==0x317130,(status,[hex(v) for v in pcs])
    assert 0x317128 in pcs and 0x31712c in pcs
    assert vm.reg_read(UC_ARM64_REG_X19)==DST and vm.reg_read(UC_ARM64_REG_X20)==SRC
    output=bytes(vm.mem_read(DST,128))
    assert output[:0x28]==data[:0x28],status
    assert output[0x40:0x44]==data[0x40:0x44],status
    cases.append({"source_status_bits":status,"copied_status_bits":struct.unpack("<I",output[0x40:0x44])[0],"executed_pc_count":len(pcs),"original_status_copy_pcs":["0x317128","0x31712c"],"nonlocal_calls":["0x3f2d5c RET stub","0x3cd2bc RET stub"]})
report={"checkpoint":327,"original_source_fragment_executed":True,"entire_helper_executed":False,"original_collector_executed":False,"original_optimizer_executed":False,"elf_sha256":hashlib.sha256(binary).hexdigest(),"oracle_cases":cases,"opcode_pins":len(pins)}
args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
print("CHECKPOINT327_STATUS_TRANSFER_PASS",len(cases),len(pins))
