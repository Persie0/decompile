"""Photo Sphere checkpoint442: genuine camera getter bodies on live native pairs.

Source-original four-image matcher/graph/postgraph have produced six real
128-byte pair records, statuses [0,0,0,0,2,0]. This opt-in probe retains the ALREADY SOURCE-POPULATED four-child camera
vector in the live StandardRosette, without cloning, rewriting, or replacing
it, and executes unmodified original solver 0x128b3c..128b90
plus real 0x3448d0/0x330ebc/0x330eb4 vtable method bodies for the five
eligible pairs. No test RET callbacks; no real Ceres or residual evaluation.
"""
import hashlib
import struct
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.arm64_const import (
    UC_ARM64_REG_PC, UC_ARM64_REG_SP, UC_ARM64_REG_X0,
    UC_ARM64_REG_X20, UC_ARM64_REG_X21, UC_ARM64_REG_X22,
    UC_ARM64_REG_X23, UC_ARM64_REG_X24, UC_ARM64_REG_X25,
    UC_ARM64_REG_X26, UC_ARM64_REG_X28,
    UC_ARM64_REG_X30, UC_ARM64_REG_S0, UC_ARM64_REG_S1,
)

SOURCE=0x128b3c
END=0x128d84
CALLS=(0x128b54,0x128b70,0x128b80)
MODEL_GETTER=0x3448d0
CHILD_CENTER=0x330ebc
CHILD_FOCAL=0x330eb4
PROVIDER_VPTR=0x40dc10
CHILD_VPTR=0x40d540
PAIR_STRIDE=128
EXPECTED_STATUS=[0,0,0,0,2,0]
EXPECTED_ENDPOINTS=[(0,1),(0,2),(1,2),(0,3),(1,3),(2,3)]
SOURCE_WORD_BYTES=56
CAMERA_COUNT=4
RESIDUAL_START=0x128d84
RESIDUAL_STOPS={0x128da8:"nonempty28",0x129a64:"nonempty36",
                0x128b10:"empty"}
POINT_SETUP_START=0x128da8
POINT_SETUP_STOP=0x128e40
POINT_SETUP_PCS=[0x128da8,0x128dac,0x128db0,
                 0x128e38,0x128e3c,0x128e40]
POINT_HELPER_TARGET=0x129e80

def inspect_live_original_getters(vm,estimator,camera,rosettes,solver,*,
                                  residual_443=False,first_point_444=False):
    assert not first_point_444 or residual_443,(
        "native first-point setup requires source-native residual branch")
    uc=vm.uc
    assert solver["source_original_solver_pair_loop_completed"]
    assert solver["source_original_source_pair_records_unchanged"]
    assert solver["source_original_same_six_matcher_pair_records_verified"]
    assert len(rosettes)==2
    provider=vm.u64(estimator+0x70)
    assert provider==rosettes[1],(
        "original source solver X4 model/provider is not the live second rosette",
        hex(provider),[hex(r) for r in rosettes])
    assert vm.u64(provider)==PROVIDER_VPTR
    assert vm.u64(PROVIDER_VPTR+0x28)==MODEL_GETTER
    assert vm.u64(CHILD_VPTR+0x30)==CHILD_CENTER
    assert vm.u64(CHILD_VPTR+0x28)==CHILD_FOCAL
    assert vm.u64(camera)==CHILD_VPTR
    assert vm.u64(camera+0x30)==0,(
        "original native camera is not fresh null-correction LinearCamera")
    owner=estimator+0xf8
    begin,end,cap=struct.unpack("<3Q",bytes(uc.mem_read(owner,24)))
    assert begin and end-begin==6*PAIR_STRIDE and end<=cap
    raw_before=bytes(uc.mem_read(begin,6*PAIR_STRIDE))
    statuses=[struct.unpack_from("<I",raw_before,i*128+0x40)[0]
              for i in range(6)]
    endpoints=[struct.unpack_from("<ii",raw_before,i*128+0x44)
               for i in range(6)]
    assert statuses==EXPECTED_STATUS and endpoints==EXPECTED_ENDPOINTS
    # Snapshot ORIGINAL matcher-owned 28/36-byte vectors before callbacks.
    # This is a pure read of existing native pair headers and payloads.
    def vector_row_receipt(pair,offset,stride):
        b,e,c=struct.unpack("<3Q",bytes(uc.mem_read(pair+offset,24)))
        assert (b==e==c==0) or (
            b and b<=e<=c and (e-b)%stride==0 and
            0<=e-b<=stride*4096 and c-b<=stride*8192),(
            "invalid original nested vector header",hex(pair),hex(offset),
            [hex(v) for v in (b,e,c)])
        raw=bytes(uc.mem_read(b,e-b)) if e>b else b""
        return {"stride":stride,"count":(e-b)//stride if b else 0,
                "begin":hex(b),"end":hex(e),"capacity":hex(c),
                "sha256":hashlib.sha256(raw).hexdigest()}
    native_vectors=[{
        "pair_index":i,
        "point28":vector_row_receipt(begin+i*PAIR_STRIDE,0x50,28),
        "line36":vector_row_receipt(begin+i*PAIR_STRIDE,0x68,36),
    } for i in range(6)]
    initial_camera=bytes(uc.mem_read(camera,SOURCE_WORD_BYTES))
    provider_header=bytes(uc.mem_read(provider+0x28,24))
    # Public original source run #43155868134 confirmed this same live
    # model provider ALREADY has a four-pointer child vector after AddImage.
    # Never replace it with synthetic children; use original owner and data.
    ptr_begin,ptr_end,ptr_cap=struct.unpack("<3Q",provider_header)
    assert ptr_begin and ptr_end-ptr_begin==CAMERA_COUNT*8 and (
        ptr_end==ptr_cap),(
        "expected four ORIGINAL source-owned camera child slots",
        [hex(v) for v in (ptr_begin,ptr_end,ptr_cap)])
    children=[vm.u64(ptr_begin+i*8) for i in range(CAMERA_COUNT)]
    assert all(children) and len(set(children))==CAMERA_COUNT
    for index,child in enumerate(children):
        assert vm.u64(child)==CHILD_VPTR,(
            "source model child does not have original fresh LinearCamera vptr",
            index,hex(child),hex(vm.u64(child)))
        assert vm.u64(child+0x30)==0,(
            "source model child has unsupported correction object",index,hex(child))
    camera_snapshots=[bytes(uc.mem_read(p,SOURCE_WORD_BYTES)) for p in children]
    receipt={
        "source_original_same_live_six_matcher_pair_records_verified":True,
        "source_original_callback_provider_from_estimator_plus70":hex(provider),
        "source_original_provider_vtable":hex(PROVIDER_VPTR),
        "source_original_source_camera_vptr":hex(CHILD_VPTR),
        "source_original_provider_getter_target":hex(MODEL_GETTER),
        "source_original_center_getter_target":hex(CHILD_CENTER),
        "source_original_focal_getter_target":hex(CHILD_FOCAL),
        "source_original_provider_child_vector_test_supplied":False,
        "source_original_provider_child_vector_already_populated":True,
        "source_original_provider_native_child_count":CAMERA_COUNT,
        "source_original_provider_child_header_original_words":
            [hex(v) for v in (ptr_begin,ptr_end,ptr_cap)],
        "source_original_sample_table_base_test_supplied":True,
        "source_original_child_camera_cloning_not_reexecuted_at_this_join":True,
        "source_original_child_cameras_original_provider_owned":True,
        "source_original_three_getter_bodies_native_executed":False,
        "source_original_full_solver_or_ceres_executed":False,
        "source_original_residual_construction_executed":False,
        "source_original_matcher_owned_nested_vectors_443":native_vectors if residual_443 else [],
        "source_original_residual_dispatch_443_requested":residual_443,
        "source_original_residual_dispatch_443_completed":False,
        "source_original_residual_branch_rows_443":[],
        "source_original_residual_numeric_bodies_executed_443":False,
        "source_original_first_point_setup_444_requested":first_point_444,
        "source_original_first_point_setup_444_completed":False,
        "source_original_first_point_setup_rows_444":[],
        "source_original_point_setup_loss_factory_executed_444":False,
        "source_original_first_point_numeric_residual_executed_444":False,
        "source_original_callback_rows":[],
        "source_original_pair_buffer_write_events":[],
        "source_original_source_pairs_sha256_before":
            hashlib.sha256(raw_before).hexdigest(),
    }
    # Read-only source-owned camera provenance (no synthetic children and
    # no child pointer header installation). The later virtual provider
    # getter must select precisely these native owner pointers.
    receipt["source_original_provider_owned_child_addresses"]=[hex(p) for p in children]
    receipt["source_original_provider_owned_child_camera_bytes_sha256"]=[
        hashlib.sha256(value).hexdigest() for value in camera_snapshots]
    receipt["source_original_source_camera_unchanged_at_join"]=(
        bytes(uc.mem_read(camera,SOURCE_WORD_BYTES))==initial_camera)
    samples=vm.alloc(CAMERA_COUNT*32)
    uc.mem_write(samples,bytes(CAMERA_COUNT*32))
    sp=vm.ns["STACK"]+0xf000
    original_sample_stack=bytes(uc.mem_read(sp+0x4c8,8))
    uc.mem_write(sp+0x4c8,struct.pack("<Q",samples))

    state={}
    rows=receipt["source_original_callback_rows"]
    writes=receipt["source_original_pair_buffer_write_events"]
    def on_code(u,pc,size,_):
        if state.get("point_setup_mode"):
            if len(state["point_setup_trace"])<24:
                state["point_setup_trace"].append(pc)
            if pc==POINT_SETUP_STOP:
                state["point_setup_stop"]=pc
                u.emu_stop()
            return
        if state.get("residual_mode"):
            if len(state["residual_trace"])<48:
                state["residual_trace"].append(hex(pc))
            if pc in RESIDUAL_STOPS:
                state["residual_stop"]=pc
                u.emu_stop()
            return
        if len(state["pcs"])<150:
            state["pcs"].append(hex(pc))
        if pc in CALLS:
            state["call_sites"].append(hex(pc))
        if pc in (MODEL_GETTER,CHILD_CENTER,CHILD_FOCAL):
            state["real_bodies"].append(hex(pc))
        if pc==0x128b58:
            state["child_at_provider_return"]=hex(u.reg_read(UC_ARM64_REG_X0))
        if pc==0x128b74:
            state["center_bits"]=[u.reg_read(UC_ARM64_REG_S0)&0xffffffff,
                                 u.reg_read(UC_ARM64_REG_S1)&0xffffffff]
        if pc==0x128b84:
            state["focal_bits"]=[u.reg_read(UC_ARM64_REG_S0)&0xffffffff,
                                u.reg_read(UC_ARM64_REG_S1)&0xffffffff]
        if pc==END:
            state["end"]=pc
            u.emu_stop()
    def on_write(u,access,address,size,value,_):
        if address+size<=begin or address>=end:
            return
        writes.append({"pc":hex(u.reg_read(UC_ARM64_REG_PC)),
                       "address":hex(address),"size":size})
        raise RuntimeError("native getter wrote into original source pair vector")
    h=uc.hook_add(UC_HOOK_CODE,on_code)
    wh=uc.hook_add(UC_HOOK_MEM_WRITE,on_write)
    try:
        for i,(a,b) in enumerate(endpoints):
            if statuses[i]!=0:
                # The original bounded solver gate in checkpoint441 rejects
                # the status2 pair BEFORE any getter is invoked.
                rows.append({"pair_index":i,"status_u32":statuses[i],
                             "pair_endpoints":[a,b],"native_solver_gate_skipped":True,
                             "source_original_callback_calls":0})
                if residual_443:
                    receipt["source_original_residual_branch_rows_443"].append({
                        "pair_index":i,"status_u32":statuses[i],
                        "native_solver_gate_skipped":True,
                        "point28_count":native_vectors[i]["point28"]["count"],
                        "line36_count":native_vectors[i]["line36"]["count"],
                        "native_residual_dispatch_executed":False})
                if first_point_444:
                    receipt["source_original_first_point_setup_rows_444"].append({
                        "pair_index":i,"status_u32":statuses[i],
                        "source_native_point_row_count":native_vectors[i]["point28"]["count"],
                        "native_solver_gate_skipped":True,
                        "source_original_first_point_setup_executed":False})
                continue
            state.clear()
            state.update(pcs=[],call_sites=[],real_bodies=[],end=None)
            uc.reg_write(UC_ARM64_REG_SP,sp)
            uc.reg_write(UC_ARM64_REG_X30,vm.ns["RET"])
            uc.reg_write(UC_ARM64_REG_X24,provider)
            uc.reg_write(UC_ARM64_REG_X26,begin+i*PAIR_STRIDE)
            uc.reg_write(UC_ARM64_REG_X21,begin+i*PAIR_STRIDE)
            uc.reg_write(UC_ARM64_REG_X20,0)
            uc.reg_write(UC_ARM64_REG_X23,a)
            uc.reg_write(UC_ARM64_REG_X22,b)
            try:
                uc.emu_start(SOURCE,END+4,timeout=5_000_000,count=350)
                assert state["end"]==END,(
                    "did not reach source-native status0 residual boundary",i,state)
                assert state["call_sites"]==[hex(k) for k in CALLS],(
                    "original native virtual caller order",i,state)
                assert state["real_bodies"]==[hex(MODEL_GETTER),hex(CHILD_CENTER),
                                             hex(CHILD_FOCAL)],(
                    "missing original provider/child callee",i,state)
                assert state["child_at_provider_return"]==hex(children[a]),(
                    "actual native provider getter selected wrong SOURCE-OWNED child",i,state)
                native_child=camera_snapshots[a]
                expect_center=list(struct.unpack_from("<2I",native_child,0x1c))
                expect_focal=list(struct.unpack_from("<2I",native_child,0x0c))
                assert state.get("center_bits")==expect_center,(i,state,expect_center)
                assert state.get("focal_bits")==expect_focal,(i,state,expect_focal)
                # Original X23/X22 are sample-table pointers after source
                # arithmetic, not image indices. Do not interpret them as such.
                assert uc.reg_read(UC_ARM64_REG_X23)==samples+a*32
                assert uc.reg_read(UC_ARM64_REG_X22)==samples+b*32
                if residual_443:
                    # Continue from ORIGINAL residual-entry CPU registers
                    # immediately after all three actual getter bodies.
                    # No X19/X21/X29 repair, no status edits or fake row data.
                    assert uc.reg_read(UC_ARM64_REG_PC)==RESIDUAL_START
                    point_count=native_vectors[i]["point28"]["count"]
                    line_count=native_vectors[i]["line36"]["count"]
                    expected=(0x129a64 if line_count else
                              0x128da8 if point_count else 0x128b10)
                    state.update(residual_mode=True,residual_trace=[],residual_stop=None)
                    uc.emu_start(RESIDUAL_START,vm.ns["RET"],
                                 timeout=3_000_000,count=60)
                    actual=state["residual_stop"]
                    assert actual==expected and uc.reg_read(UC_ARM64_REG_PC)==expected,(
                        "native residual branch disagrees with original row ownership",
                        i,[point_count,line_count],hex(actual or 0),
                        hex(expected),state["residual_trace"])
                    receipt["source_original_residual_branch_rows_443"].append({
                        "pair_index":i,"status_u32":statuses[i],
                        "native_solver_gate_skipped":False,
                        "point28_count":point_count,"line36_count":line_count,
                        "source_original_native_expected_branch":RESIDUAL_STOPS[expected],
                        "source_original_native_branch_stop":hex(actual),
                        "source_original_native_branch_pcs":state["residual_trace"],
                        "native_residual_dispatch_executed":True,
                    })
                    state["residual_mode"]=False
                    if first_point_444:
                        assert expected==POINT_SETUP_START,(
                            "cannot execute point setup on non-point branch",
                            i,hex(expected))
                        # Exactly the CPU state after the original residual
                        # dispatch: no restored registers and no fabricated
                        # 28-byte matcher row. Stop before original BL loss
                        # factory (0x128e40 -> 0x129e80).
                        assert uc.reg_read(UC_ARM64_REG_PC)==POINT_SETUP_START
                        point_begin=int(native_vectors[i]["point28"]["begin"],16)
                        assert point_begin and point_count>0
                        source_first_row=bytes(uc.mem_read(point_begin,28))
                        original_full_points_sha=native_vectors[i]["point28"]["sha256"]
                        state.update(point_setup_mode=True,point_setup_trace=[],
                                     point_setup_stop=None)
                        uc.emu_start(POINT_SETUP_START,vm.ns["RET"],
                                     timeout=3_000_000,count=24)
                        assert state["point_setup_stop"]==POINT_SETUP_STOP,(
                            "native first-point setup did not stop at loss factory",
                            i,state["point_setup_trace"])
                        assert state["point_setup_trace"]==POINT_SETUP_PCS,(
                            "original ARM64 point-setup PC trace mismatch",
                            i,[hex(pc) for pc in state["point_setup_trace"]])
                        assert uc.reg_read(UC_ARM64_REG_PC)==POINT_SETUP_STOP
                        assert uc.reg_read(UC_ARM64_REG_X28)==point_begin,(
                            "native X28 is not matcher-owned first 28-byte row",i)
                        assert uc.reg_read(UC_ARM64_REG_X24)==0
                        assert uc.reg_read(UC_ARM64_REG_X25)==0
                        assert bytes(uc.mem_read(point_begin,28))==source_first_row
                        point_raw=bytes(uc.mem_read(point_begin,point_count*28))
                        assert hashlib.sha256(point_raw).hexdigest()==original_full_points_sha,(
                            "source-native point observations modified by setup",i)
                        receipt["source_original_first_point_setup_rows_444"].append({
                            "pair_index":i,"status_u32":statuses[i],
                            "native_solver_gate_skipped":False,
                            "source_native_point_row_count":point_count,
                            "source_original_first_point_setup_executed":True,
                            "source_original_point_setup_pcs":[hex(pc) for pc in POINT_SETUP_PCS],
                            "source_original_first_point_begin_x28":hex(
                                uc.reg_read(UC_ARM64_REG_X28)),
                            "source_original_first_point_source_28_bytes_hex":source_first_row.hex(),
                            "source_original_point_iteration_x24":uc.reg_read(UC_ARM64_REG_X24),
                            "source_original_point_offset_x25":uc.reg_read(UC_ARM64_REG_X25),
                            "source_original_first_helper_call_pc":hex(POINT_SETUP_STOP),
                            "source_original_first_helper_target_pc":hex(POINT_HELPER_TARGET),
                            "source_original_first_helper_not_executed":True,
                            "source_original_source_points_unchanged":True,
                        })
                        state["point_setup_mode"]=False
                rows.append({
                    "pair_index":i,"status_u32":statuses[i],
                    "pair_endpoints":[a,b],
                    "native_solver_gate_skipped":False,
                    "source_original_callback_calls":3,
                    "source_original_vcall_sites":state["call_sites"],
                    "source_original_real_callee_entries":state["real_bodies"],
                    "source_original_child_pointer":state["child_at_provider_return"],
                    "source_original_native_center_f32_bits":state["center_bits"],
                    "source_original_native_focal_f32_bits":state["focal_bits"],
                    "source_original_center_matches_source_child_bytes":True,
                    "source_original_focal_matches_source_child_bytes":True,
                    "source_original_first_sample_offset_bytes":a*32,
                    "source_original_second_sample_offset_bytes":b*32,
                    "source_original_callback_segment_end_pc":hex(END),
                })
            except Exception as error:
                receipt["source_original_callback_execution_error"]={
                    "pair_index":i,"type":type(error).__name__,
                    "message":str(error)[:450],
                    "pc":hex(uc.reg_read(UC_ARM64_REG_PC)),
                    "recent_pcs":state.get("pcs",[])[-30:],
                    "real_bodies":state.get("real_bodies",[]),
                }
                break
    finally:
        uc.hook_del(wh)
        uc.hook_del(h)
        uc.mem_write(sp+0x4c8,original_sample_stack)
    after=bytes(uc.mem_read(begin,6*PAIR_STRIDE))
    receipt["source_original_source_pairs_sha256_after"]=hashlib.sha256(after).hexdigest()
    receipt["source_original_pair_buffer_unchanged"]=(after==raw_before)
    receipt["source_original_source_camera_unchanged"]=(
        bytes(uc.mem_read(camera,SOURCE_WORD_BYTES))==initial_camera)
    receipt["source_original_provider_owned_children_unchanged"]=all(
        bytes(uc.mem_read(p,SOURCE_WORD_BYTES))==raw
        for p,raw in zip(children,camera_snapshots))
    receipt["source_original_provider_owner_header_unchanged"]=(
        bytes(uc.mem_read(provider+0x28,24))==provider_header)
    receipt["source_original_nested_vector_payloads_unchanged_443"]=(
        not residual_443 or all(
            native_vectors[i]["point28"]==vector_row_receipt(begin+i*PAIR_STRIDE,0x50,28)
            and native_vectors[i]["line36"]==vector_row_receipt(begin+i*PAIR_STRIDE,0x68,36)
            for i in range(6)))
    receipt["source_original_residual_dispatch_443_completed"]=(
        residual_443 and len(receipt["source_original_residual_branch_rows_443"])==6
        and all(r["native_solver_gate_skipped"] or r["native_residual_dispatch_executed"]
                for r in receipt["source_original_residual_branch_rows_443"])
        and receipt["source_original_nested_vector_payloads_unchanged_443"]
        and not writes and
        "source_original_callback_execution_error" not in receipt)
    point_rows=receipt["source_original_first_point_setup_rows_444"]
    receipt["source_original_first_point_setup_444_completed"]=(
        first_point_444 and receipt["source_original_residual_dispatch_443_completed"]
        and len(point_rows)==6 and
        [r["source_native_point_row_count"] for r in point_rows]==[25,15,16,11,0,19]
        and [r["source_original_first_point_setup_executed"] for r in point_rows]
            ==[True,True,True,True,False,True]
        and all(r["native_solver_gate_skipped"] or (
            r["source_original_first_helper_not_executed"] and
            r["source_original_source_points_unchanged"] and
            r["source_original_point_setup_pcs"]==[hex(pc) for pc in POINT_SETUP_PCS])
            for r in point_rows)
        and receipt["source_original_pair_buffer_unchanged"]
        and receipt["source_original_nested_vector_payloads_unchanged_443"]
        and not writes and
        "source_original_callback_execution_error" not in receipt)
    receipt["source_original_three_getter_bodies_native_executed"]=(
        len(rows)==6 and
        [r["source_original_callback_calls"] for r in rows]==[3,3,3,3,0,3] and
        not writes and
        receipt["source_original_pair_buffer_unchanged"] and
        receipt["source_original_source_camera_unchanged"] and
        receipt["source_original_provider_owned_children_unchanged"] and
        receipt["source_original_provider_owner_header_unchanged"] and
        "source_original_callback_execution_error" not in receipt)
    return receipt
