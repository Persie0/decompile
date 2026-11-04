#!/usr/bin/env python3
"""Verify exact original GCam ARM64 vector growth and imported ABI boundaries."""
import argparse
import hashlib
import json
from pathlib import Path

SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
PINS={
    0x3146b4:("ldp","x9, x8, [x20, #8]"),
    0x3146bc:("cmp","x9, x8"),
    0x3146c0:("b.hs","#0x3146d0"),
    0x3146c4:("str","w25, [x9], #4"),
    0x3146d0:("ldr","x24, [x20]"),
    0x3146d8:("sub","x26, x9, x24"),
    0x3146dc:("asr","x28, x26, #2"),
    0x3146e0:("add","x9, x28, #1"),
    0x3146f0:("asr","x10, x8, #1"),
    0x3146f4:("cmp","x10, x9"),
    0x3146f8:("csel","x9, x9, x10, lo"),
    0x314718:("lsl","x0, x21, #2"),
    0x31471c:("bl","#0x3f19f4"),
    0x314734:("str","w25, [x28], #4"),
    0x314738:("b.lt","#0x31474c"),
    0x314748:("bl","#0x3fbb60"),
    0x314750:("stp","x27, x28, [x20]"),
    0x314768:("str","x8, [x20, #0x10]"),
    0x31476c:("cbz","x24, #0x314778"),
    0x314774:("bl","#0x3f1a98"),
    0x31477c:("cmp","x8, x9"),
    0x314780:("b.ne","#0x314650"),
    0x314784:("ldr","x24, [x19]"),
    0x314788:("sub","x25, x8, x24"),
    0x31478c:("asr","x27, x25, #2"),
    0x314790:("add","x8, x27, #1"),
    0x31479c:("asr","x9, x25, #1"),
    0x3147a0:("cmp","x9, x8"),
    0x3147a4:("csel","x8, x8, x9, lo"),
    0x3147c4:("lsl","x0, x21, #2"),
    0x3147c8:("bl","#0x3f19f4"),
    0x3147e0:("str","w23, [x27], #4"),
    0x3147e4:("b.lt","#0x3147f8"),
    0x3147f4:("bl","#0x3fbb60"),
    0x314804:("stp","x26, x27, [x19]"),
    0x314808:("str","x8, [x19, #0x10]"),
    0x31480c:("cbz","x24, #0x314658"),
    0x314814:("bl","#0x3f1a98"),
    0x314838:("cmp","x0, x1"),
    0x31483c:("b.ne","#0x314868"),
    0x314864:("ret",""),
}
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("elf",type=Path)
    ap.add_argument("--output",type=Path,default=Path("checkpoint314-original-native-growth-opcodes.json"))
    a=ap.parse_args()
    b=a.elf.read_bytes()
    assert hashlib.sha256(b).hexdigest()==SHA
    from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
    from elftools.elf.elffile import ELFFile
    from elftools.dwarf.callframe import FDE
    with a.elf.open("rb") as f:
        elf=ELFFile(f)
        text_section=elf.get_section_by_name(".text")
        original_text_end=int(text_section["sh_addr"])+int(text_section["sh_size"])
        fdes=sorted((int(x["initial_location"]),int(x["initial_location"])+int(x["address_range"])) for x in elf.get_dwarf_info().EH_CFI_entries() if isinstance(x,FDE))
        assert (0x3145c8,0x3148b8) in fdes
        plt=elf.get_section_by_name(".plt")
        rela=elf.get_section_by_name(".rela.plt")
        syms=elf.get_section(int(rela["sh_link"]))
        imports={int(plt["sh_addr"])+0x20+i*0x10:syms.get_symbol(x["r_info_sym"]).name for i,x in enumerate(rela.iter_relocations())}
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    for pc,expected in PINS.items():
        instr=list(cs.disasm(b[pc:pc+4],pc))
        assert len(instr)==1
        got=(instr[0].mnemonic,instr[0].op_str)
        assert got==expected,(hex(pc),got,expected)
    imports_at={hex(k):imports.get(k) for k in [0x3f19f4,0x3f1a98,0x3fbb60,0x3fbf70]}
    assert imports_at["0x3fbb60"]=="memcpy",imports_at
    assert imports_at["0x3fbf70"]=="fmodf",imports_at
    # 0x3f19f4 and 0x3f1a98 are original local helper targets;
    # unlike memcpy/fmodf, they are NOT entries in .rela.plt.
    assert imports_at["0x3f19f4"] is None,imports_at
    assert imports_at["0x3f1a98"] is None,imports_at
    assert 0x3f19f4 < original_text_end
    for name,lo,hi in [
        ("local_allocate_helper",0x3f19f4,0x3f1a30),
        ("local_release_helper",0x3f1a98,0x3f1acc),
    ]:
        print("CHECKPOINT314_LOCAL_HELPER_START",name)
        for ins in cs.disasm(b[lo:hi],lo):
            print(f"{ins.address:#010x} {ins.mnemonic:8} {ins.op_str}")
        print("CHECKPOINT314_LOCAL_HELPER_END",name)

    # Both original vector-growth paths call the same internal
    # allocation/release helpers, and imported memcpy and fmodf.
    result={
        "checkpoint":314,
        "original_elf_sha256":SHA,
        "original_exact_opcode_pins":len(PINS),
        "original_unwind_fde_count":len(fdes),
        "original_loop_owner":["0x3145c8","0x3148b8"],
        "original_callee_targets":imports_at,
        "original_new_delete_are_local_elf_helpers_not_imported_plt":True,
        "original_mapped_growth_branch_pc":"0x3146d0",
        "original_bin_growth_branch_pc":"0x314784",
        "original_mapped_new_pc":"0x31471c",
        "original_bin_new_pc":"0x3147c8",
        "original_mapped_memcpy_pc":"0x314748",
        "original_bin_memcpy_pc":"0x3147f4",
        "original_mapped_free_pc":"0x314774",
        "original_bin_free_pc":"0x314814",
        "original_device_allocator_executed":False,
    }
    a.output.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print("CHECKPOINT314_ORIGINAL_VECTOR_GROWTH_PINS_VERIFIED",len(PINS),len(fdes))
    for name,value in imports_at.items():
        print("CHECKPOINT314_ORIGINAL_VECTOR_GROWTH_IMPORT",name,value)
if __name__=="__main__":
    main()
