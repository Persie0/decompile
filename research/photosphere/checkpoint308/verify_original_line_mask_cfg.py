#!/usr/bin/env python3
"""Source-pinned original ARM64 early mask branch and rand retry ownership.

The full 0x31367c..0x3145c8 CFG and branch opcodes are original ELF.
The bounded companion Unicorn execution starts at the original picker
0x313948; it does not execute all earlier setup or downstream geometry.
"""
import argparse
import hashlib
import json
from collections import deque, defaultdict
from pathlib import Path

SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
FUNCTION_START, FUNCTION_END = 0x31367C, 0x3145C8
PINS = {
    0x313914: ("cmp", "w9, #1"),
    0x313918: ("b.lt", "#0x314380"),
    0x313948: ("sub", "x28, x27, #1"),
    0x31394C: ("bl", "#0x3fbf30"),
    0x313950: ("sdiv", "w8, w0, w27"),
    0x313954: ("msub", "w8, w8, w27, w0"),
    0x313958: ("sbfiz", "x8, x8, #3, #0x20"),
    0x31395C: ("ldr", "x29, [x19, x8]"),
    0x313960: ("str", "x29, [sp, #0xe8]"),
    0x313964: ("ldr", "x9, [x19, w28, uxtw #3]"),
    0x313968: ("str", "x9, [x19, x8]"),
    0x31396C: ("ldp", "w19, w20, [sp, #0xe8]"),
    0x313970: ("ldr", "x8, [sp, #0x158]"),
    0x313978: ("mov", "w10, w20"),
    0x31397C: ("ldrsw", "x11, [x8, #0x14]"),
    0x313980: ("sxtw", "x8, w10"),
    0x313984: ("mov", "w10, w19"),
    0x313988: ("sxtw", "x22, w10"),
    0x31398C: ("madd", "x21, x11, x8, x9"),
    0x313990: ("ldrb", "w9, [x21, x22]"),
    0x313994: ("cmp", "w9, #0xc8"),
    0x313998: ("b.ne", "#0x3140b0"),
    0x31399C: ("ldr", "x9, [sp, #0x148]"),
    0x3139FC: ("bl", "#0x3145c8"),
    0x313AC0: ("mov", "w8, #0x96"),
    0x313AC4: ("strb", "w8, [x21, x22]"),
    0x313ADC: ("b", "#0x3140b0"),
    0x3140B0: ("cmp", "x27, #2"),
    0x3140B4: ("b.lt", "#0x314380"),
    0x3140B8: ("ldr", "x19, [sp, #0x160]"),
    0x3140BC: ("mov", "x27, x28"),
    0x3140C0: ("b", "#0x313948"),
}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("elf",type=Path)
    p.add_argument("--output",type=Path,default=Path("checkpoint308-original-mask-cfg.json"))
    args=p.parse_args()
    original=args.elf.read_bytes()
    assert hashlib.sha256(original).hexdigest()==SHA
    from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
    from elftools.elf.elffile import ELFFile
    from elftools.dwarf.callframe import FDE
    with args.elf.open("rb") as stream:
        elffile=ELFFile(stream)
        text=elffile.get_section_by_name(".text")
        assert int(text["sh_offset"])==int(text["sh_addr"])==0xED630
        fdes=sorted((int(e["initial_location"]),int(e["initial_location"])+int(e["address_range"])) for e in elffile.get_dwarf_info().EH_CFI_entries() if isinstance(e,FDE))
        assert (FUNCTION_START,FUNCTION_END) in fdes
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    for pc,expected in PINS.items():
        i=list(cs.disasm(original[pc:pc+4],pc))
        assert len(i)==1 and (i[0].mnemonic,i[0].op_str)==expected,(hex(pc),expected,[(x.mnemonic,x.op_str) for x in i])
    operations={i.address:i for i in cs.disasm(original[FUNCTION_START:FUNCTION_END],FUNCTION_START)}
    assert len(operations)==979,len(operations)
    edges={}
    inbound=defaultdict(list)
    for pc,i in operations.items():
        nxt=pc+4
        if i.mnemonic in ("ret","eret","br"): destinations=[]
        elif i.mnemonic=="b" or i.mnemonic.startswith(("b.","cbz","cbnz","tbz","tbnz")):
            token=i.op_str.split(",")[-1].strip()
            assert token.startswith("#0x"),(hex(pc),i.mnemonic,i.op_str)
            dest=int(token[1:],16)
            destinations=[dest] if i.mnemonic=="b" else [nxt,dest]
        else:
            # BL and BLR return synchronously; no indirect callback edges.
            destinations=[nxt]
        edges[pc]=[d for d in destinations if d in operations]
        for d in edges[pc]:inbound[d].append(pc)
    assert sum(map(len,edges.values()))==1067
    assert edges[0x313998]==[0x31399C,0x3140B0]
    assert edges[0x3140B4]==[0x3140B8,0x314380]
    assert edges[0x3140C0]==[0x313948]
    assert edges[0x313918]==[0x31391C,0x314380]
    def path(from_pc,to_pc,blocked=()):
        if from_pc in blocked:return None
        q=deque([(from_pc,0)])
        visited={from_pc}|set(blocked)
        while q:
            pc,length=q.popleft()
            if pc==to_pc:return length
            for dest in edges.get(pc,()):
                if dest not in visited:
                    visited.add(dest);q.append((dest,length+1))
        return None
    assert path(0x313998,0x3140B0,blocked=(0x31399C,))==1
    assert path(0x3140B0,0x313948,blocked=(0x314380,))==5
    assert path(0x313998,0x31399C,blocked=(0x3140B0,))==1
    assert path(0x313918,0x313948,blocked=(0x314380,)) is not None
    assert path(0x313998,0x314380,blocked=(0x31399C,)) is not None
    assert path(0x314380,0x313948) is None
    report={
        "checkpoint":308,
        "original_elf_sha256":SHA,
        "original_function_owner":[hex(FUNCTION_START),hex(FUNCTION_END)],
        "original_arm64_exact_pins":len(PINS),
        "original_eh_frame_fde_count":len(fdes),
        "original_function_instructions":len(operations),
        "original_function_cfg_edges":sum(map(len,edges.values())),
        "original_mask_compare_pc":"0x313994",
        "original_mask_branch_pc":"0x313998",
        "original_mask_required_value":200,
        "original_immediate_reject_target":"0x3140b0",
        "original_geometry_fallthrough":"0x31399c",
        "original_count_one_exit":"0x314380",
        "original_earlier_entry_nonempty_guard":"0x313918",
        "original_later_visited_marker_write_value":150,
        "original_later_visited_marker_write_pc":"0x313ac4",
        "original_mask_reject_path_skips_line_geometry":True,
        "original_rand_retry_loop_synchronous_path":True,
        "actual_device_executed":False,
        "original_intervening_geometric_validator_executed_in_native_probe":False,
    }
    args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print("CHECKPOINT308_ORIGINAL_MASK_GATE_CFG_ORACLE",json.dumps(report,sort_keys=True))
    print("CHECKPOINT308_ORIGINAL_MASK_GATE_VERIFIED",len(PINS),len(operations),len(fdes))


if __name__=="__main__":
    main()
