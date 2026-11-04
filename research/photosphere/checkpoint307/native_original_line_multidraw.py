#!/usr/bin/env python3
"""Checkpoint307: replay multiple exact ORIGINAL ARM64 candidate picks.

Re-enters the *original* 0x313950..68 picker and 0x3140b0..c0
count-update instructions with test-declared W0 rand returns, preserving
the same native candidate array across picks. The complex intervening
line-validity code is NOT executed; each count decrement is a controlled
eligible branch, not an assertion about the real loop's acceptance rate.

This executes no Android libc/Bionic rand(), no device capture, and no
full LineAligner. It validates only deterministic isolated candidate
selection and array compaction under synthetic draw sequences.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
PICK=0x313950
AFTER_PICK=0x31396C
COUNT_GATE=0x3140B0
NEXT_PICK=0x313948
EXIT=0x314380
STREAMS=[
    ("two_first_complete",2,[0]),
    ("two_last_complete",2,[0x7fffffff]),
    ("three_left_complete",3,[0,1]),
    ("five_zero_complete",5,[0,0,0,0]),
    ("five_randmax_complete",5,[0x7fffffff]*4),
    ("seven_mixed_complete",7,[6,0x7fffffff,1,9,0,5]),
    ("seven_short_prefix",7,[5,1]),
    ("eleven_complete",11,[3,31,0,5,10,1,2,0,50,17]),
    ("twentyfive_short",25,[0,24,24,0x7fffffff,31]),
    ("fifty_short",50,[49,0x7fffffff,0,100,17]),
    ("hundred_short",100,[99,0x7fffffff,0,72,103]),
]


def main():
    p=argparse.ArgumentParser()
    p.add_argument("elf",type=Path)
    p.add_argument("--output",type=Path,default=Path("checkpoint307-native-line-multidraw.json"))
    a=p.parse_args()
    b=a.elf.read_bytes()
    assert hashlib.sha256(b).hexdigest()==SHA
    from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM,UC_HOOK_CODE
    from unicorn.arm64_const import (
        UC_ARM64_REG_PC,UC_ARM64_REG_SP,UC_ARM64_REG_X19,
        UC_ARM64_REG_X27,UC_ARM64_REG_X28,
        UC_ARM64_REG_W0,UC_ARM64_REG_X29
    )
    cases=[]
    assert len(STREAMS)==11
    for case_index,(label,n,draws) in enumerate(STREAMS):
        assert 2<=n<=100 and len(draws)<=n-1
        assert all(0<=v<=0x7fffffff for v in draws)
        vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
        vm.mem_map(0x313000,0x3000)
        vm.mem_map(0x210000,0x1000)
        vm.mem_map(0x220000,0x1000)
        vm.mem_map(0x3fb000,0x1000)
        # Imported libc rand PLT is stubbed ONLY to return a test word.
        # The original native BL at 0x31394c and all post-return code execute.
        vm.mem_write(0x3fbf30,bytes.fromhex('c0035fd6'))  # ret x30
        # Include the original SUB count-1 and BL rand before the picker.
        vm.mem_write(0x313948,b[0x313948:AFTER_PICK])
        vm.mem_write(COUNT_GATE,b[COUNT_GATE:0x3140C4])
        orig=[((0xa0000+i)<<32)|(0x10000+i) for i in range(n)]
        vm.mem_write(0x210000,struct.pack("<"+"Q"*n,*orig))
        vm.reg_write(UC_ARM64_REG_SP,0x220000)
        vm.mem_write(0x220160,struct.pack("<Q",0x210000))
        vm.reg_write(UC_ARM64_REG_X19,0x210000)
        trace=[]
        vm.hook_add(UC_HOOK_CODE,lambda uc,pc,sz,ud:trace.append(pc))
        active=n
        rows=[]
        for ordinal,draw in enumerate(draws):
            before=list(struct.unpack("<"+"Q"*n,vm.mem_read(0x210000,n*8)))
            vm.reg_write(UC_ARM64_REG_X27,active)
            vm.reg_write(UC_ARM64_REG_X28,active-1)
            vm.reg_write(UC_ARM64_REG_W0,draw)
            vm.reg_write(UC_ARM64_REG_X19,0x210000)
            oldidx=len(trace)
            vm.emu_start(PICK,AFTER_PICK,timeout=1_000_000,count=10)
            pickpcs=trace[oldidx:]
            assert pickpcs==list(range(PICK,AFTER_PICK,4)),(label,ordinal,pickpcs)
            selected=vm.reg_read(UC_ARM64_REG_X29)
            chosen_index=draw%active
            assert selected==before[chosen_index],(label,ordinal,selected,before[chosen_index])
            assert struct.unpack("<Q",vm.mem_read(0x2200e8,8))[0]==selected
            afterpick=list(struct.unpack("<"+"Q"*n,vm.mem_read(0x210000,n*8)))
            expected=before.copy()
            expected[chosen_index]=before[active-1]
            assert afterpick==expected,(label,ordinal,afterpick,expected)
            oldidx=len(trace)
            vm.emu_start(COUNT_GATE,NEXT_PICK,timeout=1_000_000,count=6)
            gatepcs=trace[oldidx:]
            assert gatepcs==list(range(COUNT_GATE,0x3140C4,4))
            active-=1
            assert vm.reg_read(UC_ARM64_REG_X27)==active
            assert vm.reg_read(UC_ARM64_REG_PC)==NEXT_PICK
            rows.append({
                "draw_ordinal":ordinal,
                "count_before":active+1,
                "rand_w0":draw,
                "selected_index":chosen_index,
                "selected_u64":selected,
                "full_native_memory_before":before,
                "full_native_memory_after":afterpick,
                "active_pool_after":afterpick[:active],
                "count_after":active,
                "pick_executed_pcs":[hex(x) for x in pickpcs],
                "count_gate_executed_pcs":[hex(x) for x in gatepcs],
                "next_pc":hex(NEXT_PICK),
            })
        terminal=None
        if active==1:
            # Off-by-one boundary: original count=2 gate *decrements to 1*
            # then unconditionally branches to 0x313948, followed by a
            # further original BL rand at 0x31394c while count is ONE.
            # Execute the original SUB+BL+7 pick instructions, with a
            # synthetic rand() PLT stub returning the controlled W0.
            terminal_rand_word=0x7fffffff if case_index%2==0 else 0
            pre_terminal=list(struct.unpack("<"+"Q"*n,vm.mem_read(0x210000,n*8)))
            vm.reg_write(UC_ARM64_REG_X27,1)
            vm.reg_write(UC_ARM64_REG_X28,0)
            vm.reg_write(UC_ARM64_REG_X19,0x210000)
            def inject_import_rand(uc,pc,sz,ud):
                if pc==0x3fbf30:
                    uc.reg_write(UC_ARM64_REG_W0,terminal_rand_word)
            vm.hook_add(UC_HOOK_CODE,inject_import_rand)
            initial_trace_len=len(trace)
            vm.emu_start(0x313948,AFTER_PICK,timeout=1_000_000,count=15)
            terminal_trace=trace[initial_trace_len:]
            assert terminal_trace==[0x313948,0x31394c,0x3fbf30]+list(range(PICK,AFTER_PICK,4)),(
                label,terminal_trace
            )
            assert vm.reg_read(UC_ARM64_REG_X27)==1
            assert vm.reg_read(UC_ARM64_REG_X28)==0
            assert vm.reg_read(UC_ARM64_REG_X29)==pre_terminal[0]
            assert struct.unpack("<Q",vm.mem_read(0x2200e8,8))[0]==pre_terminal[0]
            assert list(struct.unpack("<"+"Q"*n,vm.mem_read(0x210000,n*8)))==pre_terminal
            count=len(trace)
            vm.emu_start(COUNT_GATE,EXIT,timeout=1_000_000,count=4)
            assert trace[count:]==[COUNT_GATE,COUNT_GATE+4]
            assert vm.reg_read(UC_ARM64_REG_PC)==EXIT
            assert vm.reg_read(UC_ARM64_REG_X27)==1
            termination_pcs=[hex(x) for x in trace[count:]]
            terminal={
                "original_entry_pc":"0x313948",
                "original_libc_rand_bl_pc":"0x31394c",
                "libc_rand_result_test_injected":True,
                "rand_w0":terminal_rand_word,
                "original_selected_index":0,
                "original_selected_u64":pre_terminal[0],
                "original_full_array_before":pre_terminal,
                "original_full_array_after":pre_terminal,
                "original_active_count_before":1,
                "original_active_count_after":1,
                "original_pick_trace_pcs":[hex(x) for x in terminal_trace],
                "original_count_one_exit_pcs":termination_pcs,
                "original_exit_pc":hex(EXIT),
            }
        else:
            termination_pcs=None
        cases.append({
            "name":label,
            "initial_candidates_u64":orig,
            "injected_rand_words":draws,
            "original_executed_steps":rows,
            "remaining_active_count":active,
            "remaining_active_u64":list(struct.unpack("<"+"Q"*active,vm.mem_read(0x210000,active*8))),
            "last_candidate_count_gate_exit_pcs":termination_pcs,
            "original_count_one_terminal_draw":terminal,
        })
    report={
        "checkpoint":307,
        "original_elf_sha256":SHA,
        "original_pick_entry":hex(PICK),
        "original_count_decrement_gate":hex(COUNT_GATE),
        "original_count_loop_target":hex(NEXT_PICK),
        "original_count_termination_target":hex(EXIT),
        "original_executed_scenarios":len(cases),
        "original_executed_draw_total":sum(len(x["original_executed_steps"])+(x["original_count_one_terminal_draw"] is not None) for x in cases),
        "original_count_one_terminal_draw_scenarios":sum(x["original_count_one_terminal_draw"] is not None for x in cases),
        "original_candidate_loop_one_more_rand_at_count_one":True,
        "original_arm64_fragment_reexecuted_per_draw":True,
        "intervening_line_validity_logic_executed":False,
        "android_bionic_rand_executed":False,
        "actual_capture_order_or_seed_observed":False,
        "cases":cases,
    }
    a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    compact={
        "checkpoint":307,
        "original_elf_sha256":SHA,
        "original_pick_entry":hex(PICK),
        "original_count_decrement_gate":hex(COUNT_GATE),
        "original_count_loop_target":hex(NEXT_PICK),
        "original_count_termination_target":hex(EXIT),
        "original_executed_scenarios":len(cases),
        "original_executed_draw_total":sum(len(x["original_executed_steps"])+(x["original_count_one_terminal_draw"] is not None) for x in cases),
        "original_count_one_terminal_draw_scenarios":sum(x["original_count_one_terminal_draw"] is not None for x in cases),
        "original_candidate_loop_one_more_rand_at_count_one":True,
        "intervening_line_validity_logic_executed":False,
        "android_bionic_rand_executed":False,
        "actual_capture_order_or_seed_observed":False,
        "cases":[{
            "name":x["name"],
            "initial_candidates_u64":x["initial_candidates_u64"],
            "injected_rand_words":x["injected_rand_words"],
            "original_selected_indices":[r["selected_index"] for r in x["original_executed_steps"]],
            "original_selected_words_u64":[r["selected_u64"] for r in x["original_executed_steps"]],
            "original_active_candidate_words_after_each":[r["active_pool_after"] for r in x["original_executed_steps"]],
            "original_count_after_each":[r["count_after"] for r in x["original_executed_steps"]],
            "original_stop_at_one_gate_executed":x["last_candidate_count_gate_exit_pcs"] is not None,
            "original_count_one_terminal_draw":x["original_count_one_terminal_draw"],
            "remaining_active_u64":x["remaining_active_u64"],
        } for x in cases],
    }
    Path("checkpoint307-native-multidraw-compact.json").write_text(
        json.dumps(compact,indent=2,sort_keys=True)+"\n"
    )
    print("CHECKPOINT307_ORIGINAL_COMPACT_WRITTEN",len(compact["cases"]),compact["original_executed_draw_total"])
    print("CHECKPOINT307_ORIGINAL_COUNT_ONE_TERMINAL_VERIFIED",sum(x["original_count_one_terminal_draw"] is not None for x in cases))
    print("CHECKPOINT307_NATIVE_MULTI_DRAW_SUMMARY",json.dumps([
        (x["name"],len(x["original_executed_steps"]),x["remaining_active_count"])
        for x in cases
    ]))
    print("CHECKPOINT307_ORIGINAL_MULTIDRAW_VERIFIED",len(cases),report["original_executed_draw_total"])


if __name__=="__main__":
    main()
