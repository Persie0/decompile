"""Checkpoint441: native GlobalFocalLength solver pair loop on six live pairs.

Checkpoint348 already resolved the original virtual target at 0x123020 to
0x1287c0 via R_AARCH64_RELATIVE [0x3fdf88+0x18]. This probe executes the
unmodified original 0x128b10..0x128b38 pair cursor and 0x31701c native
status predicate on the SAME four-image VM after checkpoint440 postgraph.
The entry registers are explicitly reconstructed at the observed inner loop
ABI; the full Ceres solver is NOT invoked, and no status is synthesized.
"""
import hashlib
import struct
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn.arm64_const import (
    UC_ARM64_REG_PC,UC_ARM64_REG_SP,UC_ARM64_REG_X20,
    UC_ARM64_REG_X22,UC_ARM64_REG_X23,UC_ARM64_REG_X25,
    UC_ARM64_REG_X26,UC_ARM64_REG_X30,UC_ARM64_REG_W0,
    UC_ARM64_REG_X19,UC_ARM64_REG_X28,
)

LOOP=0x128b10
PREDICATE_BL=0x128b30
PREDICATE=0x31701c
BRANCH=0x128b34
ENDPOINTS=0x128b38
STOPS={0x128b3c:"eligible",0x128b0c:"skipped",0x128ee0:"exhausted"}
SLOT=0x3fdf88+0x18
TARGET=0x1287c0
EXPECTED_STATUS=[0,0,0,0,2,0]
EXPECTED_ENDPOINTS=[(0,1),(0,2),(1,2),(0,3),(1,3),(2,3)]
PAIRS=6
STRIDE=128

def inspect_live_original_solver_pair_loop(vm,estimator,graph,postgraph):
    uc=vm.uc
    assert graph["source_original_graph_entry_and_return_verified"]
    assert postgraph["source_original_postgraph_completed"]
    assert postgraph["source_original_same_estimator_verified"]
    assert postgraph["source_original_440_status_gate_all_completed"]
    owner=estimator+0xf8
    begin,end,capacity=struct.unpack("<3Q",bytes(uc.mem_read(owner,24)))
    assert begin and end-begin==PAIRS*STRIDE and begin<=end<=capacity
    records=bytes(uc.mem_read(begin,PAIRS*STRIDE))
    statuses=[struct.unpack_from("<I",records,i*STRIDE+0x40)[0]
              for i in range(PAIRS)]
    endpoints=[struct.unpack_from("<ii",records,i*STRIDE+0x44)
               for i in range(PAIRS)]
    assert statuses==EXPECTED_STATUS,(statuses,EXPECTED_STATUS)
    assert endpoints==EXPECTED_ENDPOINTS,(endpoints,EXPECTED_ENDPOINTS)
    assert [p["status_u32"] for p in
            postgraph["source_original_postgraph_pair_after"]["pairs"]]==statuses
    # ABI resolution is tied to exact ELF relocation-mapped memory, not a
    # guessed Python callback target or a fabricated vtable.
    observed_target=vm.u64(SLOT)
    assert observed_target==TARGET,(
        "original adjuster vtable is not correctly relocated",hex(observed_target))
    receipt={
        "source_original_same_six_matcher_pair_records_verified":True,
        "source_original_solver_vtable_slot":hex(SLOT),
        "source_original_solver_vtable_target":hex(observed_target),
        "source_original_solver_vcall_at_0x123020_not_executed":True,
        "source_original_bounded_inner_loop_abi_join":True,
        "source_original_full_ceres_not_executed":True,
        "source_original_solver_pair_loop_completed":False,
        "source_original_solver_pair_statuses_before":statuses,
        "source_original_solver_pair_endpoints_before":[list(p) for p in endpoints],
        "source_original_pair_sha256_before":hashlib.sha256(records).hexdigest(),
        "source_original_solver_pair_rows":[],
        "source_original_pair_buffer_writes":[],
    }
    rows=receipt["source_original_solver_pair_rows"]
    changed=receipt["source_original_pair_buffer_writes"]
    state={"trace":[],"last_predicate_w0":None,"endpoints_pc_seen":False,
           "predicate_calls":0,"stop":None}
    def on_code(u,pc,size,_):
        if len(state["trace"])<64:state["trace"].append(hex(pc))
        if pc==PREDICATE:state["predicate_calls"]+=1
        if pc==BRANCH:state["last_predicate_w0"]=u.reg_read(UC_ARM64_REG_W0)&0xffffffff
        if pc==ENDPOINTS:state["endpoints_pc_seen"]=True
        if pc in STOPS:
            state["stop"]=pc
            u.emu_stop()
    def on_write(u,access,address,size,value,_):
        if address+size<=begin or address>=end:return
        changed.append({"pc":hex(u.reg_read(UC_ARM64_REG_PC)),
                        "address":hex(address),"size":size})
        raise RuntimeError("original bounded solver eligibility wrote into source pair buffer")
    hook=uc.hook_add(UC_HOOK_CODE,on_code)
    write_hook=uc.hook_add(UC_HOOK_MEM_WRITE,on_write)
    try:
        for i in range(PAIRS+1):
            state.update(trace=[],last_predicate_w0=None,
                         endpoints_pc_seen=False,predicate_calls=0,stop=None)
            uc.reg_write(UC_ARM64_REG_SP,vm.ns["STACK"]+0xf000)
            uc.reg_write(UC_ARM64_REG_X25,owner)
            uc.reg_write(UC_ARM64_REG_X20,(i-1)&0xffffffffffffffff)
            uc.reg_write(UC_ARM64_REG_X19,0)
            uc.reg_write(UC_ARM64_REG_X28,0)
            uc.reg_write(UC_ARM64_REG_X30,vm.ns["RET"])
            try:
                uc.emu_start(LOOP,vm.ns["RET"],
                             timeout=5_000_000,count=90)
                actual=uc.reg_read(UC_ARM64_REG_PC)
                assert state["stop"]==actual and actual in STOPS,(
                    "original solver failed to hit a bounded branch",i,
                    state["stop"],hex(actual),state["trace"][-12:])
                expected=(0x128ee0 if i==PAIRS else
                          0x128b3c if statuses[i] in (0,5,7,9,10)
                          else 0x128b0c)
                assert actual==expected,(i,hex(actual),hex(expected))
                expected_calls=0 if i==PAIRS else 1
                assert state["predicate_calls"]==expected_calls,(
                    "original status predicate call count",i,state)
                expected_return=int(i!=PAIRS and statuses[i] in (0,5,7,9,10))
                assert state["last_predicate_w0"]==(
                    expected_return if i!=PAIRS else None),(i,state)
                assert state["endpoints_pc_seen"]==(expected_return==1),(
                    "native signed endpoint load was gated incorrectly",i,state)
                if expected_return:
                    x23=uc.reg_read(UC_ARM64_REG_X23)
                    x22=uc.reg_read(UC_ARM64_REG_X22)
                    assert (x23,x22)==endpoints[i],(i,x23,x22,endpoints[i])
                    assert uc.reg_read(UC_ARM64_REG_X26)==begin+i*STRIDE
                rows.append({
                    "index":i,
                    "source_original_status_u32":statuses[i] if i<PAIRS else None,
                    "source_original_pair_endpoints":list(endpoints[i])
                         if expected_return else None,
                    "source_original_predicate_entry_reached":
                        state["predicate_calls"]==1,
                    "source_original_predicate_w0":state["last_predicate_w0"],
                    "source_original_endpoint_load_reached":state["endpoints_pc_seen"],
                    "source_original_stop_pc":hex(actual),
                    "source_original_branch":STOPS[actual],
                    "source_original_code_trace":state["trace"],
                })
            except Exception as error:
                receipt["source_original_solver_pair_loop_error"]={
                    "pair_index":i,"type":type(error).__name__,
                    "message":str(error)[:400],
                    "pc":hex(uc.reg_read(UC_ARM64_REG_PC)),
                    "trace":state["trace"][-25:],
                }
                break
    finally:
        uc.hook_del(write_hook)
        uc.hook_del(hook)
    after=bytes(uc.mem_read(begin,PAIRS*STRIDE))
    receipt["source_original_pair_sha256_after"]=hashlib.sha256(after).hexdigest()
    receipt["source_original_source_pair_records_unchanged"]=(after==records)
    receipt["source_original_solver_pair_loop_completed"]=(
        len(rows)==PAIRS+1 and
        not changed and after==records and
        "source_original_solver_pair_loop_error" not in receipt)
    return receipt
