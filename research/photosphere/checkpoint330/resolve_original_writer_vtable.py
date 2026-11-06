#!/usr/bin/env python3
"""Checkpoint330: resolve original FOV producer factory vtable and +0x28 writer.

Factory 0x11c86c returns an object with vptr written at 0x11c8e0 from
ADRP 0x3fd000 + ADD 0xca0. Producer 0xf1ef8 dispatches through
[vptr+0x28] on that object. Resolve ELF rela.dyn entries before naming
a concrete writer; raw file zeros are not callable targets.
"""
import argparse
import bisect
import hashlib
import json
import struct
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection
from elftools.dwarf.callframe import FDE

SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
VTABLE = 0x3fdca0
WRITER_SLOT = 0x28


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("elf", type=Path)
    parser.add_argument("--output", type=Path, default=Path("checkpoint330-vtable-writer.json"))
    args = parser.parse_args()
    original = args.elf.read_bytes()
    assert hashlib.sha256(original).hexdigest() == SHA
    with args.elf.open("rb") as fp:
        elf = ELFFile(fp)
        relocations = {}
        for section in elf.iter_sections():
            if not isinstance(section, RelocationSection):
                continue
            for r in section.iter_relocations():
                off = int(r["r_offset"])
                if VTABLE <= off < VTABLE + 0xa0:
                    relocations[off] = {
                        "type": int(r["r_info_type"]),
                        "addend": int(r["r_addend"]) if r.is_RELA() else None,
                        "symbol": int(r["r_info_sym"]),
                        "section": section.name,
                    }
        frames = sorted((int(r["initial_location"]), int(r["initial_location"])+int(r["address_range"])) for r in elf.get_dwarf_info().EH_CFI_entries() if isinstance(r, FDE))
        segments = [
            {
                "vaddr": int(p["p_vaddr"]),
                "file_offset": int(p["p_offset"]),
                "file_size": int(p["p_filesz"]),
                "flags": int(p["p_flags"]),
            }
            for p in elf.iter_segments() if p["p_type"] == "PT_LOAD"
        ]
    starts = [a for a,b in frames]
    def owner(pc):
        i = bisect.bisect_right(starts,pc)-1
        return frames[i] if i >= 0 and pc < frames[i][1] else None
    def foffset(vaddr):
        for p in segments:
            if p["vaddr"] <= vaddr < p["vaddr"]+p["file_size"]:
                return p["file_offset"]+vaddr-p["vaddr"]
        raise ValueError(f"unmapped ELF virtual address: {vaddr:#x}")
    def executable(pc):
        return any(p["vaddr"] <= pc < p["vaddr"]+p["file_size"] and p["flags"] & 1 for p in segments)
    dis = Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    pins = {
        0x11c8d0: ("adrp", "x8, #0x3fd000"),
        0x11c8d4: ("add", "x8, x8, #0xca0"),
        0x11c8e0: ("str", "x8, [x0]"),
        0x11cb04: ("str", "x20, [x24]"),
        0xf1ed8: ("ldr", "x0, [x21, #0x10]"),
        0xf1ef4: ("ldr", "x8, [x9, #0x28]"),
        0xf1ef8: ("blr", "x8"),
    }
    for pc, expected in pins.items():
        off = foffset(pc)
        got = list(dis.disasm(original[off:off+4],pc))
        assert len(got)==1 and (got[0].mnemonic,got[0].op_str)==expected, (hex(pc),expected,got)
    slots = []
    for delta in range(0,0xa0,8):
        pc = VTABLE + delta
        raw = struct.unpack_from("<Q",original,foffset(pc))[0]
        reloc = relocations.get(pc)
        target = reloc["addend"] if reloc and reloc["addend"] is not None else raw
        span = owner(target) if target and executable(target) else None
        slots.append({
            "slot_offset":hex(delta),"slot_pc":hex(pc),"raw_word":hex(raw),
            "relocation":reloc,"resolved_target":hex(target),
            "executable":bool(target and executable(target)),
            "target_fde":[hex(x) for x in span] if span else None,
        })
        print("CHECKPOINT330_VTABLE",hex(delta),hex(pc),"raw",hex(raw),
              "reloc",reloc,"target",hex(target),"fde",span)
    writer = slots[WRITER_SLOT//8]
    writer_target = int(writer["resolved_target"],16)
    writer_span = owner(writer_target) if writer["executable"] else None
    instructions=[]
    if writer_span:
        begin,end=writer_span
        assert begin<=writer_target<end and end-begin<=0x10000,(writer_target,writer_span)
        off=foffset(begin)
        source=list(dis.disasm(original[off:off+end-begin],begin))
        assert len(source)*4==end-begin
        for i in source:
            instructions.append({"pc":hex(i.address),"op":i.mnemonic,"arg":i.op_str})
        print("CHECKPOINT330_WRITER_FDE",hex(begin),hex(end),"instructions",len(instructions))
        for x in instructions:
            if len(instructions)<=260 or (
                int(x["pc"],16)<writer_target+0xc0
                or x["op"] in ("bl","blr","ret","str","stur","stp","strb","strh","strd")
            ):
                print("WRITER",x["pc"],x["op"],x["arg"])
    report = {
        "checkpoint":330,"elf_sha256":SHA,
        "vtable_address":hex(VTABLE),"writer_slot_offset":hex(WRITER_SLOT),
        "source_executed":False,"original_factory_vtable_store_verified":True,
        "opcode_pins":len(pins),"slots":slots,
        "writer_target":hex(writer_target),
        "writer_function_range":[hex(x) for x in writer_span] if writer_span else None,
        "writer_instructions":instructions,
        "writer_execution_verified":False
    }
    args.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print("CHECKPOINT330_VTABLE_WRITER_SCAN_PASS",hex(writer_target),len(instructions),len(pins))

if __name__ == "__main__":
    main()
