#!/usr/bin/env python3
"""Checkpoint305: exact original GCam 8.8.225 RNG consumer ownership.

Static, exact original SHA, PLT symbols, disassembly and EH-frame callers;
does NOT prove process-global Android Bionic RNG seed/state/draw ordering.
"""
import argparse
import hashlib
import json
from bisect import bisect_right
from collections import defaultdict, deque
from pathlib import Path

SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
EXPECTED_RAND_CALLS = [0x2d80e0, 0x2d80e8, 0x30fd60, 0x30fd6c, 0x31394c]
EXPECTED_SRAND_TAIL = [0x2d80d8]
EXPECTED_RAND_PLT = 0x3fbf30
EXPECTED_SRAND_PLT = 0x3fbf20
EXPECTED_RETRY = {
    0x30fd60: ("bl", "#0x3fbf30"),
    0x30fd64: ("sdiv", "w8, w0, w22"),
    0x30fd68: ("msub", "w23, w8, w22, w0"),
    0x30fd6c: ("bl", "#0x3fbf30"),
    0x30fd70: ("sdiv", "w8, w0, w22"),
    0x30fd74: ("msub", "w8, w8, w22, w0"),
    0x30fd78: ("cmp", "w23, w8"),
    0x30fd7c: ("b.eq", "#0x30fdd4"),
    0x30fdd4: ("tbnz", "w21, #0, #0x30fde8"),
    0x30fdd8: ("add", "w9, w20, #1"),
    0x30fddc: ("cmp", "w20, #0x31"),
    0x30fde0: ("mov", "w20, w9"),
    0x30fde4: ("b.lo", "#0x30fd60"),
    0x30fde8: ("sxtw", "x9, w23"),
    0x31394c: ("bl", "#0x3fbf30"),
    0x2d80e0: ("bl", "#0x3fbf30"),
    0x2d80e8: ("bl", "#0x3fbf30"),
    0x2d80d8: ("b", "#0x3fbf20"),
}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("elf",type=Path)
    p.add_argument("--output",type=Path,default=Path("checkpoint305-original-rng-consumers.json"))
    a=p.parse_args()
    b=a.elf.read_bytes()
    assert hashlib.sha256(b).hexdigest()==SHA
    from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
    from elftools.elf.elffile import ELFFile
    from elftools.dwarf.callframe import FDE
    with a.elf.open("rb") as f:
        elf=ELFFile(f)
        text=elf.get_section_by_name(".text")
        plt=elf.get_section_by_name(".plt")
        plt_reloc=elf.get_section_by_name(".rela.plt")
        assert text and plt and plt_reloc
        start=int(text["sh_addr"]);end=start+int(text["sh_size"])
        assert start==int(text["sh_offset"])==0xed630
        symbols=elf.get_section(int(plt_reloc["sh_link"]))
        imported=defaultdict(list)
        for index,r in enumerate(plt_reloc.iter_relocations()):
            sym=symbols.get_symbol(r["r_info_sym"])
            imported[sym.name].append(int(plt["sh_addr"])+0x20+index*0x10)
        assert imported["rand"]==[EXPECTED_RAND_PLT]
        assert imported["srand"]==[EXPECTED_SRAND_PLT]
        frames=sorted(
            (int(row["initial_location"]),int(row["initial_location"])+int(row["address_range"]))
            for row in elf.get_dwarf_info().EH_CFI_entries() if isinstance(row,FDE)
        )
    starts=[s for s,e in frames]
    def owner(pc):
        i=bisect_right(starts,pc)-1
        return starts[i] if i>=0 and pc<frames[i][1] else None

    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    for pc,expected in EXPECTED_RETRY.items():
        inst=list(cs.disasm(b[pc:pc+4],pc))
        assert len(inst)==1
        assert (inst[0].mnemonic,inst[0].op_str)==expected,(hex(pc),expected,inst[0].mnemonic,inst[0].op_str)

    inbound=defaultdict(list)
    callsites=defaultdict(list)
    tails=defaultdict(list)
    for ins in cs.disasm(b[start:end],start):
        if ins.mnemonic not in ("b","bl") or not ins.op_str.startswith("#0x"):continue
        try:t=int(ins.op_str[1:],16)
        except ValueError:continue
        if ins.mnemonic=="bl":callsites[t].append(ins.address)
        else:tails[t].append(ins.address)
        source=owner(ins.address)
        target=owner(t)
        if source is not None and target is not None and source!=target:
            if ins.mnemonic=="b" and t!=target:continue
            inbound[target].append((source,ins.address,ins.mnemonic))
    assert callsites[EXPECTED_RAND_PLT]==EXPECTED_RAND_CALLS
    assert not callsites[EXPECTED_SRAND_PLT]
    assert tails[EXPECTED_SRAND_PLT]==EXPECTED_SRAND_TAIL

    def reverse(root):
        seen={root:0};q=deque([(root,0)])
        while q:
            cur,n=q.popleft()
            for source,site,kind in inbound[cur]:
                if source not in seen:
                    seen[source]=n+1;q.append((source,n+1))
        return seen

    consumers=[]
    for address in EXPECTED_RAND_CALLS:
        function=owner(address)
        assert function is not None,hex(address)
        caller_tree=reverse(function)
        consumers.append({
            "rand_bl_pc":hex(address),
            "owner_fde_start":hex(function),
            "owner_first_direct_callsites":[[hex(s),hex(pc),kind] for s,pc,kind in inbound[function][:20]],
            "direct_ancestor_function_count":len(caller_tree),
            "direct_ancestor_leaf_roots":[hex(x) for x in sorted(caller_tree) if not inbound[x]][:30],
            "original_may_share_process_global_state":True,
        })

    ransac_owner=owner(0x30fd60)
    shuffle_owner=owner(0x31394c)
    assert ransac_owner==owner(0x30fd6c)
    assert shuffle_owner!=ransac_owner
    cross=sorted(set(reverse(ransac_owner)) & set(reverse(shuffle_owner)))
    report={
        "checkpoint":305,
        "original_elf_sha256":SHA,
        "original_rand_plt":hex(EXPECTED_RAND_PLT),
        "original_srand_plt":hex(EXPECTED_SRAND_PLT),
        "original_rand_direct_bl_callsites":[hex(pc) for pc in EXPECTED_RAND_CALLS],
        "original_srand_direct_tail_callsites":[hex(pc) for pc in EXPECTED_SRAND_TAIL],
        "original_rand_consumers":consumers,
        "additional_rand_shuffle_owner":hex(shuffle_owner),
        "native_robust_ransac_owner":hex(ransac_owner),
        "rng_consumer_direct_call_ancestor_intersection":[hex(x) for x in cross],
        "original_arm64_exact_instruction_count":len(EXPECTED_RETRY),
        "original_eh_frame_fde_count":len(frames),
        "native_sampler_sdiv_signed":True,
        "native_sampler_two_draws_per_attempt":True,
        "native_sampler_attempt_count_when_every_attempt_rejected":50,
        "native_sampler_rejected_pair_fallback_executed_in_this_static_audit":False,
        "actual_libc_rng_or_device_capture_executed":False,
        "process_global_rng_consumer_order_known":False,
    }
    a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print("CHECKPOINT305_NATIVE_RNG_CONSUMER_SUMMARY",json.dumps({k:v for k,v in report.items() if k!="original_rand_consumers"},sort_keys=True))
    print("CHECKPOINT305_ORIGINAL_RNG_OWNERS_VERIFIED",len(EXPECTED_RAND_CALLS),len(frames),len(EXPECTED_RETRY))
if __name__=="__main__":main()
