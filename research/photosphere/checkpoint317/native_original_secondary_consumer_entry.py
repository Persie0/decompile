#!/usr/bin/env python3
"""Checkpoint317: disassemble and execute original secondary line-bin consumer gate.

The native program at 0x314298 reads the source-bin std::vector<int32_t>
header returned by the 0x314294 -> 0x3145c8 call. This bounded source
execution only reaches the empty/non-empty branch target and does not
purport to run the downstream consumer, which is separately disassembled.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
START, END = 0x314298, 0x3143a0
EMPTY, NONEMPTY = 0x31433c, 0x3142a4
PINS = {
    0x314298: ("ldp", "x0, x8, [sp, #0x1a0]"),
    0x31429c: ("cmp", "x8, x0"),
    0x3142a0: ("b.eq", "#0x31433c"),
    0x3142a4: ("mov", "x22, xzr"),
}
# case, previous vector begin, 32-bit element count, allocated capacity
CASES = [
    ("empty_unallocated", 0, 0, 0),
    ("empty_allocated_one", 0x210100, 0, 1),
    ("empty_allocated_eight", 0x210100, 0, 8),
    ("one_bin", 0x210100, 1, 1),
    ("two_bins", 0x210100, 2, 2),
    ("four_bins_with_capacity", 0x210100, 4, 8),
    ("eight_bins", 0x210100, 8, 8),
    ("twelve_bins", 0x210100, 12, 16),
]

def run_case(binary, name, begin, length, capacity):
    from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
    from unicorn.arm64_const import UC_ARM64_REG_SP, UC_ARM64_REG_X0, UC_ARM64_REG_X8
    vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
    vm.mem_map(0x314000,0x2000)
    vm.mem_write(0x314000,binary[0x314000:0x316000])
    vm.mem_map(0x210000,0x3000)
    vm.mem_map(0x250000,0x2000)
    sp=0x250800
    end=begin+length*4 if begin else 0
    cap=begin+capacity*4 if begin else 0
    assert length<=capacity and (bool(begin)==bool(capacity)),(name,begin,length,capacity)
    vm.mem_write(sp+0x1a0,struct.pack("<QQQ",begin,end,cap))
    if length:
        vm.mem_write(begin,struct.pack("<"+"i"*length,*range(10,10+length)))
    vm.reg_write(UC_ARM64_REG_SP,sp)
    pcs=[]
    obs={}
    def callback(uc,pc,size,user):
        pcs.append(pc)
        if pc in (EMPTY,NONEMPTY):
            obs["original_target_pc"]=pc
            obs["original_x0_begin"]=uc.reg_read(UC_ARM64_REG_X0)
            obs["original_x8_end"]=uc.reg_read(UC_ARM64_REG_X8)
            uc.emu_stop()
    vm.hook_add(UC_HOOK_CODE,callback)
    vm.emu_start(START,0x314400,timeout=1_000_000,count=25)
    expected=EMPTY if length==0 else NONEMPTY
    assert obs["original_target_pc"]==expected,(name,pcs,obs)
    assert pcs==[0x314298,0x31429c,0x3142a0,expected],(name,pcs)
    assert obs["original_x0_begin"]==begin,(name,obs)
    assert obs["original_x8_end"]==end,(name,obs)
    return {
        "name":name,
        "initial_bin_begin":begin,
        "initial_bin_length":length,
        "initial_bin_capacity":capacity,
        "original_selected_pc":hex(expected),
        "original_loaded_begin":obs["original_x0_begin"],
        "original_loaded_end":obs["original_x8_end"],
        "original_trace_pcs":[hex(p) for p in pcs],
    }

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("elf",type=Path)
    parser.add_argument("--output",type=Path,default=Path("checkpoint317-original-consumer-entry.json"))
    args=parser.parse_args()
    binary=args.elf.read_bytes()
    assert hashlib.sha256(binary).hexdigest()==SHA
    from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
    from elftools.elf.elffile import ELFFile
    from elftools.dwarf.callframe import FDE
    with args.elf.open("rb") as stream:
        elf=ELFFile(stream)
        owners=[(int(e["initial_location"]),int(e["initial_location"])+int(e["address_range"]))
                for e in elf.get_dwarf_info().EH_CFI_entries() if isinstance(e,FDE)]
    assert (0x31367c,0x3145c8) in owners
    engine=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    instructions=list(engine.disasm(binary[START:END],START))
    assert len(instructions)==(END-START)//4
    for pc,expected in PINS.items():
        instr=list(engine.disasm(binary[pc:pc+4],pc))
        assert len(instr)==1,(hex(pc),instr)
        assert (instr[0].mnemonic,instr[0].op_str)==expected,(hex(pc),instr[0],expected)
    rows=[run_case(binary,*case) for case in CASES]
    report={
        "checkpoint":317,
        "original_elf_sha256":SHA,
        "original_caller_bl_pc":"0x314294",
        "original_helper_entry":"0x3145c8",
        "original_consumer_entry_pc":hex(START),
        "original_empty_target_pc":hex(EMPTY),
        "original_nonempty_target_pc":hex(NONEMPTY),
        "original_bin_vector_descriptor_stack_offset":0x1a0,
        "original_mapped_vector_descriptor_stack_offset":0x188,
        "original_unwind_owner":["0x31367c","0x3145c8"],
        "original_exact_opcode_pins":len(PINS),
        "original_disassembled_instruction_count":len(instructions),
        "original_fixture_count":len(rows),
        "original_source_arm64_entry_executed":True,
        "original_consumer_loop_executed":False,
        "original_device_execution":False,
        "instructions":[{"pc":hex(ins.address),"mnemonic":ins.mnemonic,"operands":ins.op_str}
                        for ins in instructions],
        "cases":rows,
    }
    args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print("CHECKPOINT317_NATIVE_CONSUMER_ENTRY_PASS",len(rows),len(instructions))
    for ins in instructions:
        print(f"DISASM {ins.address:#x} {ins.mnemonic} {ins.op_str}")
if __name__=="__main__":
    main()
