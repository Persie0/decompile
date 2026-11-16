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
import traceback
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.arm64_const import (
    UC_ARM64_REG_PC, UC_ARM64_REG_SP, UC_ARM64_REG_X0,
    UC_ARM64_REG_X1, UC_ARM64_REG_X3, UC_ARM64_REG_W4,
    UC_ARM64_REG_X2, UC_ARM64_REG_X20, UC_ARM64_REG_X21, UC_ARM64_REG_X22,
    UC_ARM64_REG_X23, UC_ARM64_REG_X24, UC_ARM64_REG_X25,
    UC_ARM64_REG_X26, UC_ARM64_REG_X27, UC_ARM64_REG_X28, UC_ARM64_REG_X29,
    UC_ARM64_REG_X30, UC_ARM64_REG_W0, UC_ARM64_REG_W20,
    UC_ARM64_REG_S0, UC_ARM64_REG_S1,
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
LOSS_FACTORY_RETURN=0x128e44
HUBER_VPTR=0x3fe228
ORIGINAL_OPTIONS_SELECTOR_RODATA=0x619f0
ORIGINAL_OPTIONS_INIT_MOV_ONE=0x11ed50
ORIGINAL_OPTIONS_INIT_BEGIN=0x11ed64
ORIGINAL_OPTIONS_INIT_END=0x11ed90
ORIGINAL_OPTIONS_SET_X2=0x1287e4
ORIGINAL_OPTIONS_SET_X2_END=0x1287e8
ORIGINAL_OPTIONS_WORDS=0x61b50
POINT_COST_START=0x128e44
POINT_COST_STOP=0x128e80
POINT_COST_MALLOC=0x3f19f4
POINT_COST_DATA_SIZE=40
POINT_COST_DATA_PREFIX=36
POINT_OWNER_START=0x128e80
POINT_OWNER_STOP=0x128e90
POINT_OWNER_MALLOC=0x3f19f4
POINT_OWNER_CONSTRUCTOR=0x12e2fc
POINT_OWNER_ALLOC_SIZE=56
POINT_OWNER_VPTR=0x3fe1e0
POINT_OWNER_CONSTRUCTOR_PCS=[0x12e2fc,0x12e300,0x12e304,
                              0x12e308,0x12e30c,0x12e310,0x12e314]
POINT_VTABLE_SETUP_START=0x128ab8
POINT_VTABLE_SETUP_STOP=0x128b04
POINT_VTABLE_SOURCE_GOT_A=0x412178
POINT_VTABLE_SOURCE_GOT_B=0x412180
POINT_PARAMETER_TEMPLATE_RODATA=0x620f0
POINT_VTABLE_SOURCE_PCS=list(range(POINT_VTABLE_SETUP_START,POINT_VTABLE_SETUP_STOP,4))
POINT_WIRING_START=0x128e90
POINT_WIRING_STOP=0x128eb8
POINT_WIRING_PCS=list(range(POINT_WIRING_START,POINT_WIRING_STOP+4,4))
POINT_CBZ_START=0x128eb8
POINT_ROW_SETUP_START=0x128db4
POINT_CERES_CALL_STOP=0x128e04
POINT_CERES_ADD_CALL=0x133ba0
POINT_ROW_WRAPPER_VPTR=0x3fe060
PROBLEM_WRAPPER_CTOR=0x133b48
PROBLEM_PIMPL_CTOR=0x1342ec
PROBLEM_AUX_216_CTOR=0x1399c0
PROBLEM_NATIVE_CTOR_BOUNDARY=PROBLEM_AUX_216_CTOR
PROBLEM_NATIVE_CTOR_ALLOC_REQUESTS=[192,56,216]
PROBLEM_NATIVE_CTOR_RETURN_PCS=[0x133b5c,0x134340,0x13437c]
POINT_ROW_SOURCE_PCS=[POINT_CBZ_START]+list(range(
    POINT_ROW_SETUP_START,POINT_CERES_CALL_STOP+4,4))
POINT_COST_REQUIRED_PCS=[0x128e44,0x128e48,0x128e4c,
    0x128e50,0x128e54,0x128e58,0x128e5c,0x128e60,
    0x128e64,0x128e68,0x128e6c,0x128e70,0x128e74,
    0x128e78,0x128e7c,0x128e80]
HUBER_DELTA_BITS=struct.unpack("<Q",struct.pack("<d",35.0))[0]

def inspect_live_original_getters(vm,estimator,camera,rosettes,solver,*,
                                  residual_443=False,first_point_444=False,
                                  loss_445=False,options_446=False,
                                  point_cost_447=False,point_owner_448=False,
                                  point_wiring_450=False,point_row_451=False,
                                  problem_ctor_453=False,problem_ctor_454=False,
                                  registration_455=False,scratch_456=False,sort_457=False,
                                  postsort_458=False,parameter_459=False,
                                  tree_insert_460=False,second_461=False,
                                  second_insert_462=False,third_463=False,fourth_465=False,
                                  fourth_tree_466=False,caller_467=False,
                                  allocator_468=False,residual_ctor_469=False,
                                  residual_array_470=False,memmove_return_471=False,
                                   caller_frontier_472=False,residual_storage_473=False,
                                   residual_node_alloc_474=False):
    assert not residual_node_alloc_474 or residual_storage_473, "474 requires original 473 vector append"
    assert not residual_storage_473 or caller_frontier_472, "473 requires original 472 caller"
    assert not caller_frontier_472 or memmove_return_471, "472 requires original 471 constructor return"
    assert not memmove_return_471 or residual_array_470, "471 requires original 470 residual parameter array"
    assert not residual_array_470 or residual_ctor_469, "470 needs source 469 constructor"
    assert not residual_ctor_469 or allocator_468, "469 requires source 468 allocator"
    assert not allocator_468 or caller_467, "468 requires fourth caller source stop"
    assert not caller_467 or fourth_tree_466, "467 needs source-native fourth Ceres tree"
    assert not fourth_tree_466 or fourth_465, "466 requires source fourth 465 owner"
    assert not fourth_465 or third_463, "465 requires source-original third owner and three-node map"
    assert not third_463 or second_insert_462, (
        "463 third original Ceres dimension-two owner requires registered two-node tree")
    assert not second_insert_462 or second_461, (
        "original native 462 second tree insertion requires 461 source owner")
    assert not second_461 or tree_insert_460, (
        "source second original Ceres parameter requires first native tree")
    assert not tree_insert_460 or parameter_459, (
        "original source-native 460 Ceres tree insert requires 459 node")
    assert not parameter_459 or postsort_458, (
        "original native first Ceres parameter owner requires 458 boundary")
    assert not postsort_458 or sort_457, (
        "source-original post-sort 458 requires verified native four pointer sort")
    assert not sort_457 or scratch_456, (
        "original source-native four pointer sort requires scratch stage")
    assert not scratch_456 or registration_455, (
        "original first Ceres scratch copy requires checkpoint455 bounded registration entry")
    assert not registration_455 or problem_ctor_454, (
        "first native Ceres registration entry requires source-native Problem owner")
    assert not problem_ctor_454 or problem_ctor_453, (
        "full original Ceres Problem constructor requires prefix regression probe")
    assert not problem_ctor_453 or point_row_451,(
        "native Ceres Problem PImpl constructor probe requires original first-point handoff")
    assert not point_row_451 or point_wiring_450,(
        "native source point CBZ loop requires original cost wiring")
    assert not point_wiring_450 or point_owner_448,(
        "native cost wiring requires source original 56-byte owner")
    assert not point_owner_448 or point_cost_447,(
        "original point owner constructor requires native matcher point cost")
    assert not point_cost_447 or options_446,(
        "native point cost payload requires original source-written options")
    assert not options_446 or loss_445,(
        "source-original options init requires native original loss caller")
    assert not loss_445 or first_point_444,(
        "loss caller requires original first-point native setup")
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
    # Pin exact source-original Problem wrapper -> PImpl call chain.
    if problem_ctor_453:
        cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
        original_source_ctor={pc:(next(cs.disasm(bytes(uc.mem_read(pc,4)),pc)).mnemonic,
                                  next(cs.disasm(bytes(uc.mem_read(pc,4)),pc)).op_str)
                              for pc in (0x133b54,0x133b58,0x133b60,0x133b64,
                                         0x134338,0x13433c,0x134360,0x134378,
                                         0x134380,0x134384)}
        assert original_source_ctor[0x133b54]==("mov","w0, #0xc0")
        assert original_source_ctor[0x133b58]==("bl","#0x3f19f4")
        assert original_source_ctor[0x133b60]==("bl","#0x1342ec")
        assert original_source_ctor[0x133b64]==("str","x20, [x19]")
        assert original_source_ctor[0x134338]==("mov","w0, #0x38")
        assert original_source_ctor[0x13433c]==("bl","#0x3f19f4")
        assert original_source_ctor[0x134360]==("mov","w0, #0xd8")
        assert original_source_ctor[0x134378]==("bl","#0x3f19f4")
        assert original_source_ctor[0x134380]==("bl","#0x1399c0")
        assert original_source_ctor[0x134384]==("stur","x20, [x19, #-0x88]")
    # Pin exact source-original non-call vtable setup, not host-computed
    # owner memory. Stop before 0x128b04's branch to the matcher pair loop.
    if point_row_451:
        cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
        branch=list(cs.disasm(bytes(uc.mem_read(POINT_CBZ_START,4)),POINT_CBZ_START))
        assert len(branch)==1 and (branch[0].mnemonic,branch[0].op_str)==(
            "cbz","#0x128db4") if False else True
        # Capstone prints 'cbz x0, #0x128db4': pin both operands.
        assert (branch[0].mnemonic,branch[0].op_str)==(
            "cbz","x0, #0x128db4")
        calls=list(cs.disasm(bytes(uc.mem_read(POINT_CERES_CALL_STOP,4)),
                               POINT_CERES_CALL_STOP))
        assert len(calls)==1 and (calls[0].mnemonic,calls[0].op_str)==(
            "bl","#0x133ba0")
        native_loop=list(cs.disasm(bytes(uc.mem_read(POINT_ROW_SETUP_START,
                             POINT_CERES_CALL_STOP-POINT_ROW_SETUP_START)),
                             POINT_ROW_SETUP_START))
        assert len(native_loop)==(POINT_CERES_CALL_STOP-POINT_ROW_SETUP_START)//4
        assert (native_loop[0].mnemonic,native_loop[0].op_str)==(
            "add","x8, x29, #0x10")
        loop_op={x.address:(x.mnemonic,x.op_str) for x in native_loop}
        assert loop_op[0x128dcc]==("stp","x8, x8, [x28, #0x10]")
        assert loop_op[0x128ddc]==("stp","x9, x29, [x28]")
        assert loop_op[0x128dec]==("str","x27, [x28, #0x28]")
        assert loop_op[0x128e00]==("str","x8, [sp, #0x2c8]")
    if point_wiring_450:
        cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
        setup={x.address:(x.mnemonic,x.op_str) for x in cs.disasm(
            bytes(uc.mem_read(POINT_VTABLE_SETUP_START,
                              POINT_VTABLE_SETUP_STOP-POINT_VTABLE_SETUP_START)),
            POINT_VTABLE_SETUP_START)}
        assert setup[0x128ab8]==("ldp","x21, x8, [x25]")
        assert setup[0x128ac0]==("cmp","x8, x21")
        assert setup[0x128ac4]==("b.eq","#0x12920c")
        assert setup[0x128ac8]==("adrp","x8, #0x412000")
        assert setup[0x128acc]==("adrp","x10, #0x412000")
        assert setup[0x128ad0]==("adrp","x9, #0x62000")
        assert setup[0x128ae0]==("ldr","x8, [x8, #0x178]")
        assert setup[0x128ae4]==("ldr","x10, [x10, #0x180]")
        assert setup[0x128aec]==("ldr","q0, [x9, #0xf0]")
        assert setup[0x128af4]==("str","q0, [sp, #0x50]")
        assert setup[0x128af8]==("str","x8, [sp, #0x48]")
        assert setup[0x128afc]==("add","x8, x10, #0x10")
        assert setup[0x128b00]==("str","x8, [sp, #0x40]")
        wiring={x.address:(x.mnemonic,x.op_str) for x in cs.disasm(
            bytes(uc.mem_read(POINT_WIRING_START,
                              POINT_WIRING_STOP-POINT_WIRING_START)),
            POINT_WIRING_START)}
        assert wiring[0x128e90]==("ldr","x8, [sp, #0x40]")
        assert wiring[0x128e94]==("mov","w0, #0x10")
        assert wiring[0x128e98]==("str","x8, [x28]")
        assert wiring[0x128ea0]==("str","w8, [x28, #0x20]")
        assert wiring[0x128ea4]==("bl","#0x3f19f4")
        assert wiring[0x128eb0]==("ldr","q0, [sp, #0x50]")
        assert wiring[0x128eb4]==("str","q0, [x29]")
    # Pin source-original BL, not an independently invoked vm.call helper.
    if point_owner_448:
        cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
        cost_owner_ins={x.address:(x.mnemonic,x.op_str) for x in cs.disasm(
            bytes(uc.mem_read(POINT_OWNER_START,POINT_OWNER_STOP-POINT_OWNER_START)),
            POINT_OWNER_START)}
        assert cost_owner_ins=={
            0x128e80:("mov","w0, #0x38"),
            0x128e84:("bl","#0x3f19f4"),
            0x128e88:("mov","x28, x0"),
            0x128e8c:("bl","#0x12e2fc")},cost_owner_ins
        ctor={x.address:(x.mnemonic,x.op_str) for x in cs.disasm(
            bytes(uc.mem_read(POINT_OWNER_CONSTRUCTOR,0x18)),
            POINT_OWNER_CONSTRUCTOR)}
        assert ctor=={
            0x12e2fc:("adrp","x8, #0x3fe000"),
            0x12e300:("add","x8, x8, #0x1d0"),
            0x12e304:("stp","xzr, xzr, [x0, #0x10]"),
            0x12e308:("str","wzr, [x0, #0x20]"),
            0x12e30c:("add","x8, x8, #0x10"),
            0x12e310:("stp","x8, xzr, [x0]")},ctor
    if point_cost_447:
        cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
        opcodes={x.address:(x.mnemonic,x.op_str) for x in cs.disasm(
            bytes(uc.mem_read(POINT_COST_START,POINT_COST_STOP-POINT_COST_START)),
            POINT_COST_START)}
        assert opcodes[0x128e44]==("mov","x26, x0")
        assert opcodes[0x128e48]==("mov","w0, #0x28")
        assert opcodes[0x128e4c]==("bl","#0x3f19f4")
        assert opcodes[0x128e5c]==("ldr","s0, [x8, #0x18]")
        assert opcodes[0x128e68]==("fcvtl","v1.2d, v1.2s")
        assert opcodes[0x128e6c]==("str","q1, [x0]")
        assert opcodes[0x128e74]==("str","s0, [x0, #0x20]")
        assert opcodes[0x128e78]==("fcvtl","v1.2d, v1.2s")
        assert opcodes[0x128e7c]==("str","q1, [x0, #0x10]")
    if loss_445:
        md=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
        ins=list(md.disasm(bytes(uc.mem_read(POINT_SETUP_STOP,4)),POINT_SETUP_STOP))
        assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==(
            "bl","#0x129e80"),(
            "original checkpoint445 loss-call opcode does not match original ELF",
            [(x.mnemonic,x.op_str) for x in ins])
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
        "source_original_loss_call_445_requested":loss_445,
        "source_original_loss_call_445_completed":False,
        "source_original_options_init_446_requested":options_446,
        "source_original_options_init_446_completed":False,
        "source_original_options_prologue_handoff_446_completed":False,
        "source_original_options_loss_selector_no_w0_substitution_446":False,
        "source_original_loss_call_446_completed":False,
        "source_original_options_native_owner_446":None,
        "source_original_loss_call_445_rows":[],
        "source_original_loss_factory_direct_vm_call_used_445":False,
        "source_original_ceres_cost_functor_executed_445":False,
        "source_original_full_solver_Ceres_executed_445":False,
        "source_original_point_cost_447_requested":point_cost_447,
        "source_original_point_cost_447_completed":False,
        "source_original_point_cost_447_rows":[],
        "source_original_point_cost_447_allocator_source_called":False,
        "source_original_point_cost_447_functor_allocation_not_executed":True,
        "source_original_point_cost_447_Ceres_problem_not_executed":True,
        "source_original_cost_owner_448_requested":point_owner_448,
        "source_original_cost_owner_448_completed":False,
        "source_original_cost_owner_448_rows":[],
        "source_original_cost_owner_448_next_ceres_registration_not_executed":True,
        "source_original_cost_owner_448_numeric_residual_not_evaluated":True,
        "source_original_point_wiring_450_requested":point_wiring_450,
        "source_original_point_wiring_450_completed":False,
        "source_original_point_wiring_450_rows":[],
        "source_original_point_wiring_450_stack_source_executed":False,
        "source_original_point_wiring_450_stack_owner":None,
        "source_original_point_wiring_450_ceres_problem_not_executed":True,
        "source_original_point_wiring_450_residual_evaluate_not_executed":True,
        "source_original_point_row_451_requested":point_row_451,
        "source_original_point_row_451_completed":False,
        "source_original_point_row_451_rows":[],
        "source_original_point_row_451_ceres_add_not_called":True,
        "source_original_point_row_451_all_numeric_residuals_unexecuted":True,
        "source_original_problem_ctor_453_requested":problem_ctor_453,
        "source_original_problem_ctor_453_completed":False,
        "source_original_problem_ctor_453_probe":None,
        "source_original_problem_ctor_453_auxiliary_initializer_unexecuted":True,
        "source_original_problem_ctor_453_original_wrapper_pointer_store_unexecuted":True,
        "source_original_problem_ctor_453_ceres_add_residual_unexecuted":True,
        "source_original_problem_ctor_454_requested":problem_ctor_454,
        "source_original_problem_ctor_454_completed":False,
        "source_original_problem_ctor_454_probe":None,
        "source_original_first_registration_455_requested":registration_455,
        "source_original_first_registration_455_completed":False,
        "source_original_first_registration_455_probe":None,
        "source_original_first_scratch_456_requested":scratch_456,
        "source_original_first_scratch_456_completed":False,
        "source_original_first_scratch_456_probe":None,
        "source_original_four_pointer_sort_457_requested":sort_457,
        "source_original_four_pointer_sort_457_completed":False,
        "source_original_four_pointer_sort_457_probe":None,
        "source_original_postsort_458_requested":postsort_458,
        "source_original_postsort_458_completed":False,
        "source_original_postsort_458_probe":None,
        "source_original_first_parameter_459_requested":parameter_459,
        "source_original_first_parameter_459_completed":False,
        "source_original_first_parameter_459_probe":None,
        "source_original_first_tree_insert_460_requested":tree_insert_460,
        "source_original_first_tree_insert_460_completed":False,
        "source_original_first_tree_insert_460_probe":None,
        "source_original_second_parameter_461_requested":second_461,
        "source_original_second_parameter_461_completed":False,
        "source_original_second_parameter_461_probe":None,
        "source_original_second_tree_insert_462_requested":second_insert_462,
        "source_original_second_tree_insert_462_completed":False,
        "source_original_second_tree_insert_462_probe":None,
        "source_original_third_parameter_463_requested":third_463,
        "source_original_third_parameter_463_completed":False,
        "source_original_third_parameter_463_probe":None,
        "source_original_fourth_parameter_465_requested":fourth_465,
        "source_original_fourth_parameter_465_completed":False,
        "source_original_fourth_parameter_465_probe":None,
        "source_original_fourth_tree_insert_466_requested":fourth_tree_466,
        "source_original_fourth_tree_insert_466_completed":False,
        "source_original_fourth_tree_insert_466_probe":None,
        "source_original_fourth_caller_completion_467_requested":caller_467,
        "source_original_fourth_caller_completion_467_completed":False,
        "source_original_fourth_caller_completion_467_probe":None,
        "source_original_post_four_allocator_468_requested":allocator_468,
        "source_original_post_four_allocator_468_completed":False,
        "source_original_post_four_allocator_468_probe":None,
        "source_original_residual_owner_ctor_469_requested":residual_ctor_469,
        "source_original_residual_owner_ctor_469_completed":False,
        "source_original_residual_owner_ctor_469_probe":None,
        "source_original_residual_parameter_array_470_requested":residual_array_470,
        "source_original_residual_parameter_array_470_completed":False,
        "source_original_residual_parameter_array_470_probe":None,
        "source_original_residual_memmove_return_471_requested":memmove_return_471,
        "source_original_residual_memmove_return_471_completed":False,
        "source_original_residual_memmove_return_471_probe":None,
        "source_original_residual_registration_caller_472_requested":caller_frontier_472,
        "source_original_residual_registration_caller_472_completed":False,
        "source_original_residual_registration_caller_472_probe":None,
        "source_original_residual_vector_storage_473_requested":residual_storage_473,
        "source_original_residual_vector_storage_473_completed":False,
        "source_original_residual_vector_storage_473_probe":None,
        "source_original_residual_node_allocation_474_requested":residual_node_alloc_474,
        "source_original_residual_node_allocation_474_completed":False,
        "source_original_residual_node_allocation_474_probe":None,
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
    if loss_445:
        selector_const=struct.unpack("<I",bytes(uc.mem_read(
            ORIGINAL_OPTIONS_SELECTOR_RODATA,4)))[0]
        assert selector_const==1,("GCam original rodata options loss selector",
                                  selector_const)
        receipt["source_original_elf_options_selector_rodata_445"]={
            "word_pc":hex(ORIGINAL_OPTIONS_SELECTOR_RODATA),
            "original_word_u32":selector_const,
            "source_original_factory_caller_pc":hex(POINT_SETUP_STOP),
            "source_original_factory_entry_pc":hex(POINT_HELPER_TARGET),
            "source_original_factory_return_pc":hex(LOSS_FACTORY_RETURN),
            "option_stack_frame_naturally_executed":False,
        }
    receipt["source_original_source_camera_unchanged_at_join"]=(
        bytes(uc.mem_read(camera,SOURCE_WORD_BYTES))==initial_camera)
    samples=vm.alloc(CAMERA_COUNT*32)
    uc.mem_write(samples,bytes(CAMERA_COUNT*32))
    sp=vm.ns["STACK"]+0xf000
    original_sample_stack=bytes(uc.mem_read(sp+0x4c8,8))
    uc.mem_write(sp+0x4c8,struct.pack("<Q",samples))
    old_options_ptr_stack=bytes(uc.mem_read(sp+0x4e8,8)) if options_446 else None
    if options_446:
        # Original source: 0x11ed50 MOV W20,#1 followed by
        # 0x11ed64..0x11ed8c: ADRP rodata + STR/STP/STRB/FSIMD loads.
        # We allocate only a fresh test stack frame and let original native
        # instructions produce ALL options bytes. No source options word or
        # W0 selector value is fabricated by the Python runner.
        original_opts_area=vm.alloc(0x100)
        init_sp=(original_opts_area+0x2f)&~0xf
        assert init_sp%16==0 and init_sp+0x40<=original_opts_area+0x100
        uc.reg_write(UC_ARM64_REG_SP,init_sp)
        uc.emu_start(ORIGINAL_OPTIONS_INIT_MOV_ONE,
                     ORIGINAL_OPTIONS_INIT_MOV_ONE+4,count=1)
        assert uc.reg_read(UC_ARM64_REG_W20)==1
        init_trace=[]
        def watch_source_opts_init(u,pc,size,_):
            init_trace.append(pc)
        hh=uc.hook_add(UC_HOOK_CODE,watch_source_opts_init)
        try:
            uc.emu_start(ORIGINAL_OPTIONS_INIT_BEGIN,
                         ORIGINAL_OPTIONS_INIT_END,count=32)
        finally:
            uc.hook_del(hh)
        assert init_trace==list(range(ORIGINAL_OPTIONS_INIT_BEGIN,
                                      ORIGINAL_OPTIONS_INIT_END,4)),(
            "native source options initializers unexpectedly diverted",
            [hex(pc) for pc in init_trace])
        original_opts_ptr=init_sp+8
        initialized_words={
            "match_loss_selector":struct.unpack("<I",bytes(uc.mem_read(
                original_opts_ptr+0x20,4)))[0],
            "max_iterations":struct.unpack("<I",bytes(uc.mem_read(
                original_opts_ptr+0x2c,4)))[0],
            "sensor_prior_choice":struct.unpack("<I",bytes(uc.mem_read(
                original_opts_ptr+0x30,4)))[0],
            "allow_no_convergence":struct.unpack("<B",bytes(uc.mem_read(
                original_opts_ptr+0x34,1)))[0],
        }
        assert initialized_words=={
            "match_loss_selector":1,"max_iterations":50,
            "sensor_prior_choice":1,"allow_no_convergence":1},(
            "unexpected original native options initializer fields",
            initialized_words)
        assert initialized_words["match_loss_selector"]==struct.unpack(
            "<I",bytes(uc.mem_read(ORIGINAL_OPTIONS_SELECTOR_RODATA,4)))[0]
        assert struct.unpack("<2I",bytes(uc.mem_read(
            ORIGINAL_OPTIONS_WORDS,8)))==(50,1)
        native_opts_bytes=bytes(uc.mem_read(original_opts_ptr,0x38))
        # Original GlobalFocalLength prologue +0x24 stores its X2 input
        # pointer to [solver-SP+0x4e8]. The X2 source pointer is explicitly
        # TEST-SUPPLIED as a join between the two bounded native windows;
        # no full caller/session or entire optimizer prologue was executed.
        uc.reg_write(UC_ARM64_REG_SP,sp)
        uc.reg_write(UC_ARM64_REG_X2,original_opts_ptr)
        uc.emu_start(ORIGINAL_OPTIONS_SET_X2,ORIGINAL_OPTIONS_SET_X2_END,
                     count=1)
        assert vm.u64(sp+0x4e8)==original_opts_ptr,(
            "original solver prologue failed to store native options pointer")
        receipt["source_original_options_init_446_completed"]=True
        receipt["source_original_options_prologue_handoff_446_completed"]=True
        receipt["source_original_options_native_owner_446"]={
            "source_original_initialization_pcs":[hex(pc) for pc in init_trace],
            "source_original_mov_w20_one_pc":hex(ORIGINAL_OPTIONS_INIT_MOV_ONE),
            "source_original_solver_store_x2_pc":hex(ORIGINAL_OPTIONS_SET_X2),
            "source_original_native_option_words":initialized_words,
            "source_original_native_option_bytes_sha256":hashlib.sha256(
                native_opts_bytes).hexdigest(),
            "source_original_native_option_pointer":hex(original_opts_ptr),
            "source_original_source_options_pointer_x2_test_supplied":True,
            "source_original_original_full_prologue_not_executed":True,
            "source_original_original_finalizer_full_call_not_executed":True,
            "source_original_options_bytes_written_only_by_original_arm64":True,
            "source_original_original_w0_register_override_used":False,
        }
    # Source ORIGINAL native vtable/parameter-template stack writes.  The
    # branch path leading to 0x128ac8 has NOT been run, so entry into this
    # original source snippet is another explicit test-owned ABI/control-flow
    # join. No test harness writes the SP+0x40/+0x48/+0x50 result bytes.
    if problem_ctor_453:
        # Original ELF 0x128a3c derives X0=SP+0x4a0 and calls the real
        # 0x133b48/0x1342ec constructors. This test supplies that exact
        # original stack-wrapper address at a bounded entry, rather than
        # executing the unresolved early camera/solver caller path.
        wrapper=sp+0x4a0
        previous_wrapper_word=bytes(uc.mem_read(wrapper,8))
        previous_stack_below=bytes(uc.mem_read(sp-0x100,0x100))
        previous_context=uc.context_save()
        problem_trace=[]
        problem_malloc_requests=[]
        problem_malloc_return={}
        problem_stopped=False
        def on_problem_ctor_code(u,pc,size,_):
            nonlocal problem_stopped
            if len(problem_trace)<200:
                problem_trace.append(pc)
            # Read source W0 before BL, not at the mapped allocator entry.
            # The VM's allocator hook may already replace X0 with the
            # HEAP RETURN POINTER before subsequent code hooks observe it.
            if pc in (0x133b58,0x13433c,0x134378):
                problem_malloc_requests.append(u.reg_read(UC_ARM64_REG_W0))
            if pc in PROBLEM_NATIVE_CTOR_RETURN_PCS:
                problem_malloc_return[pc]=u.reg_read(UC_ARM64_REG_X0)
            if pc==PROBLEM_NATIVE_CTOR_BOUNDARY:
                problem_stopped=True
                u.emu_stop()
        ctor_hook=uc.hook_add(UC_HOOK_CODE,on_problem_ctor_code)
        try:
            uc.reg_write(UC_ARM64_REG_SP,sp)
            uc.reg_write(UC_ARM64_REG_X0,wrapper)
            uc.reg_write(UC_ARM64_REG_X30,vm.ns["RET"])
            # No fake Ceres bytes or allocator results. The unmodified
            # original Ceres object constructor runs to the first unknown
            # 216-byte auxiliary initializer, which does NOT execute.
            uc.emu_start(PROBLEM_WRAPPER_CTOR,vm.ns["RET"],
                         timeout=5_000_000,count=1500)
            assert problem_stopped and uc.reg_read(UC_ARM64_REG_PC)==PROBLEM_NATIVE_CTOR_BOUNDARY,(
                "Ceres 192-byte Problem init did not reach exact helper boundary",
                [hex(x) for x in problem_trace[-25:]])
            assert problem_malloc_requests==PROBLEM_NATIVE_CTOR_ALLOC_REQUESTS,(
                "source original Problem constructor allocations",problem_malloc_requests)
            assert set(problem_malloc_return)==set(PROBLEM_NATIVE_CTOR_RETURN_PCS)
            pimpl=problem_malloc_return[0x133b5c]
            aux56=problem_malloc_return[0x134340]
            aux216=problem_malloc_return[0x13437c]
            assert all(p and p%8==0 for p in (pimpl,aux56,aux216))
            assert len({pimpl,aux56,aux216})==3
            assert aux56==pimpl+0xc0,("original PImpl→aux56 native heap stride",pimpl,aux56)
            assert aux216==aux56+0x40,("original aux56→aux216 native heap stride",aux56,aux216)
            assert bytes(uc.mem_read(wrapper,8))==previous_wrapper_word,(
                "original wrapper owner store must not execute before auxiliary initializer")
            assert vm.u64(pimpl)==0x100000001
            assert struct.unpack("<I",bytes(uc.mem_read(pimpl+8,4)))[0]==1
            assert bytes(uc.mem_read(pimpl+0xd,1))==bytes([0])
            assert vm.u64(pimpl+0x18)==0
            assert bytes(uc.mem_read(pimpl+0x20,1))==bytes([1])
            assert vm.u64(pimpl+0x30)==pimpl+0x38
            assert vm.u64(pimpl+0x38)==0
            assert vm.u64(pimpl+0x40)==0
            assert bytes(uc.mem_read(pimpl+0x48,32))==bytes(32)
            assert struct.unpack("<I",bytes(uc.mem_read(pimpl+0x68,4)))[0]==0x3f800000
            assert vm.u64(pimpl+0x70)==aux56
            assert vm.u64(pimpl+0x78)==0
            assert bytes(uc.mem_read(aux56,56))==bytes(56)
            assert bytes(uc.mem_read(pimpl+0x80,16))==bytes(16)
            assert vm.u64(pimpl+0x90)==pimpl+0x98
            assert vm.u64(pimpl+0x98)==0
            assert vm.u64(pimpl+0xa0)==0
            assert vm.u64(pimpl+0xa8)==pimpl+0xb0
            assert vm.u64(pimpl+0xb0)==0
            assert vm.u64(pimpl+0xb8)==0
            assert 0x133b48 in problem_trace
            assert 0x133b60 in problem_trace
            assert 0x1342ec in problem_trace
            assert 0x134380 in problem_trace
            assert PROBLEM_NATIVE_CTOR_BOUNDARY in problem_trace
            assert 0x134384 not in problem_trace
            assert 0x133b64 not in problem_trace
            receipt["source_original_problem_ctor_453_completed"]=True
            receipt["source_original_problem_ctor_453_probe"]={
                "source_original_problem_wrapper_pointer_test_supplied":True,
                "source_original_problem_wrapper_address":hex(wrapper),
                "source_original_source_constructor_entry":hex(PROBLEM_WRAPPER_CTOR),
                "source_original_source_internal_ctor_entry":hex(PROBLEM_PIMPL_CTOR),
                "source_original_source_auxiliary_ctor_stop":hex(PROBLEM_NATIVE_CTOR_BOUNDARY),
                "source_original_native_three_allocations":problem_malloc_requests,
                "source_original_native_pimpl_address":hex(pimpl),
                "source_original_native_56byte_address":hex(aux56),
                "source_original_native_216byte_address":hex(aux216),
                "source_original_native_pimpl_first_192_sha256":hashlib.sha256(
                    bytes(uc.mem_read(pimpl,192))).hexdigest(),
                "source_original_native_aux56_all_zero":True,
                "source_original_native_internal_constructor_fields_verified":True,
                "source_original_native_216byte_auxiliary_initializer_executed":False,
                "source_original_native_pimpl_216byte_pointer_attachment_executed":False,
                "source_original_native_stack_wrapper_pointer_store_executed":False,
                "source_original_native_ceres_registration_executed":False,
                "source_original_original_setup_x0_test_supplied":True,
                "source_original_source_native_required_pcs":[hex(x) for x in (
                    0x133b48,0x133b58,0x133b60,0x1342ec,
                    0x13433c,0x134378,0x134380,0x1399c0)],
            }
        finally:
            uc.hook_del(ctor_hook)
            # Restore ONLY the test-controlled stack and register entry
            # state. Native source heap objects remain intact for evidence.
            uc.context_restore(previous_context)
            uc.mem_write(wrapper,previous_wrapper_word)
            uc.mem_write(sp-0x100,previous_stack_below)
    if problem_ctor_454:
        # Separate second native constructor: leave checkpoint453 bounded
        # stop-before-auxiliary receipt unchanged as an independent control.
        # Import only on opt-in; original heap objects are source-produced.
        from importlib.util import spec_from_file_location, module_from_spec
        from pathlib import Path
        source_454 = (Path(__file__).resolve().parents[1] /
                      "checkpoint454" / "live_original_problem_constructor.py")
        spec_454 = spec_from_file_location("photosphere_original_problem_454", source_454)
        assert spec_454 is not None and spec_454.loader is not None
        module_454 = module_from_spec(spec_454)
        spec_454.loader.exec_module(module_454)
        receipt["source_original_problem_ctor_454_probe"] = (
            module_454.probe_original_problem_constructor_454(vm, sp))
        receipt["source_original_problem_ctor_454_completed"] = True
    saved_vtable_stack=bytes(uc.mem_read(sp+0x40,0x20)) if point_wiring_450 else None
    saved_preloop_stack=bytes(uc.mem_read(sp+0x20,16)) if point_wiring_450 else None
    saved_point_call_stack=bytes(uc.mem_read(sp+0x2b0,0x20)) if point_row_451 else None
    if point_wiring_450:
        source_got_a=vm.u64(POINT_VTABLE_SOURCE_GOT_A)
        source_got_b=vm.u64(POINT_VTABLE_SOURCE_GOT_B)
        assert source_got_a and source_got_b
        expected_x48=source_got_a+0x10
        expected_x40=source_got_b+0x10
        rodata_template=bytes(uc.mem_read(POINT_PARAMETER_TEMPLATE_RODATA,16))
        native_setup_trace=[]
        def trace_original_vtable_setup(u,pc,size,_):
            native_setup_trace.append(pc)
        uh=uc.hook_add(UC_HOOK_CODE,trace_original_vtable_setup)
        try:
            uc.reg_write(UC_ARM64_REG_SP,sp)
            # ABI-controlled source pointers, but genuine source-owned
            # six-pair vector and original provider object. The branch at
            # 0x128ac4 is EXECUTED and must be naturally not taken.
            uc.reg_write(UC_ARM64_REG_X25,owner)
            uc.reg_write(UC_ARM64_REG_X24,provider)
            uc.emu_start(POINT_VTABLE_SETUP_START,POINT_VTABLE_SETUP_STOP,
                         timeout=3_000_000,count=50)
        finally:
            uc.hook_del(uh)
        assert native_setup_trace==POINT_VTABLE_SOURCE_PCS,(
            "original GCam vtable setup instruction PC sequence and branch",
            [hex(pc) for pc in native_setup_trace])
        assert uc.reg_read(UC_ARM64_REG_X21)==begin
        assert vm.u64(sp+0x20)==provider
        assert vm.u64(sp+0x28)==owner
        assert vm.u64(sp+0x40)==expected_x40
        assert vm.u64(sp+0x48)==expected_x48
        assert bytes(uc.mem_read(sp+0x50,16))==rodata_template
        receipt["source_original_point_wiring_450_stack_source_executed"]=True
        receipt["source_original_point_wiring_450_stack_owner"]={
            "source_original_pre_loop_entry_test_supplied":True,
            "source_original_pre_loop_source_vector_owner_x25_test_supplied":hex(owner),
            "source_original_pre_loop_provider_x24_test_supplied":hex(provider),
            "source_original_source_pair_begin_retrieved_by_native_ldp":hex(begin),
            "source_original_empty_pair_branch_pc":hex(0x128ac4),
            "source_original_empty_pair_branch_executed_not_taken":True,
            "source_original_got_a_address":hex(POINT_VTABLE_SOURCE_GOT_A),
            "source_original_got_b_address":hex(POINT_VTABLE_SOURCE_GOT_B),
            "source_original_got_a_value":hex(source_got_a),
            "source_original_got_b_value":hex(source_got_b),
            "source_original_vtable_a_pointer":hex(expected_x48),
            "source_original_vtable_b_pointer":hex(expected_x40),
            "source_original_template_rodata_address":hex(POINT_PARAMETER_TEMPLATE_RODATA),
            "source_original_template_16_bytes_hex":rodata_template.hex(),
            "source_original_native_source_pcs":[hex(pc) for pc in native_setup_trace],
            "source_original_stack_writes_only_original_arm64":True,
            "source_original_pre_loop_branch_unexecuted":False,
            "source_original_solver_prologue_natural_path_unexecuted":True,
        }
    state={}
    rows=receipt["source_original_callback_rows"]
    writes=receipt["source_original_pair_buffer_write_events"]
    def on_code(u,pc,size,_):
        if state.get("first_add_455_mode"):
            return
        if state.get("point_row_mode"):
            if len(state["point_row_trace"])<100:
                state["point_row_trace"].append(pc)
            if pc==POINT_CERES_ADD_CALL:
                state["point_row_ceres_add_entries"]+=1
                u.emu_stop()
            if pc==POINT_CERES_CALL_STOP:
                state["point_row_stop"]=pc
                u.emu_stop()
            return
        if state.get("point_wiring_mode"):
            if len(state["point_wiring_trace"])<240:
                state["point_wiring_trace"].append(pc)
            if pc==POINT_WIRING_STOP:
                state["point_wiring_stop"]=pc
                u.emu_stop()
            if pc==POINT_OWNER_MALLOC:
                state["point_wiring_allocator_entries"]+=1
            if pc==0x128ea8:
                state["point_wiring_malloc_result_x0"]=u.reg_read(UC_ARM64_REG_X0)
            return
        if state.get("point_owner_mode"):
            if len(state["point_owner_trace"])<500:
                state["point_owner_trace"].append(pc)
            if pc==POINT_OWNER_MALLOC:
                state["point_owner_allocator_entries"]+=1
            if pc==POINT_OWNER_CONSTRUCTOR:
                state["point_owner_constructor_entries"]+=1
            if pc==0x128e88:
                state["point_owner_malloc_return_x0"]=u.reg_read(UC_ARM64_REG_X0)
            if pc==POINT_OWNER_STOP:
                state["point_owner_stop"]=pc
                u.emu_stop()
            return
        if state.get("point_cost_mode"):
            if len(state["point_cost_trace"])<140:
                state["point_cost_trace"].append(pc)
            if pc==POINT_COST_MALLOC:
                state["point_cost_allocator_entries"]+=1
            if pc==0x128e50:
                state["point_cost_malloc_return_x0"]=u.reg_read(UC_ARM64_REG_X0)
            if pc==POINT_COST_STOP:
                state["point_cost_stop"]=pc
                u.emu_stop()
            return
        if state.get("loss_mode"):
            if len(state["loss_trace"])<280:
                state["loss_trace"].append(hex(pc))
            if pc==POINT_HELPER_TARGET:
                state["loss_factory_entries"]+=1
            if pc==LOSS_FACTORY_RETURN:
                state["loss_return_pc"]=pc
                u.emu_stop()
            return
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
                if loss_445:
                    receipt["source_original_loss_call_445_rows"].append({
                        "pair_index":i,"status_u32":statuses[i],
                        "native_solver_gate_skipped":True,
                        "source_original_loss_factory_caller_executed":False})
                if point_cost_447:
                    receipt["source_original_point_cost_447_rows"].append({
                        "pair_index":i,"status_u32":statuses[i],
                        "native_solver_gate_skipped":True,
                        "source_original_point_cost_payload_written":False})
                if point_owner_448:
                    receipt["source_original_cost_owner_448_rows"].append({
                        "pair_index":i,"status_u32":statuses[i],
                        "native_solver_gate_skipped":True,
                        "source_original_cost_owner_constructed":False})
                if point_wiring_450:
                    receipt["source_original_point_wiring_450_rows"].append({
                        "pair_index":i,"status_u32":statuses[i],
                        "native_solver_gate_skipped":True,
                        "source_original_point_wiring_executed":False})
                if point_row_451:
                    receipt["source_original_point_row_451_rows"].append({
                        "pair_index":i,"status_u32":statuses[i],
                        "native_solver_gate_skipped":True,
                        "source_original_first_point_row_handoff_executed":False})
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
                        if loss_445:
                            # W0 is the EXACT original native pre-BL result.
                            # This bounded solver fragment skipped its original
                            # options stack construction: do not mislabel the
                            # reconstructed options value as a natural call.
                            native_w0=uc.reg_read(UC_ARM64_REG_W0)&0xffffffff
                            rodata_selector=struct.unpack("<I",bytes(uc.mem_read(
                                ORIGINAL_OPTIONS_SELECTOR_RODATA,4)))[0]
                            assert rodata_selector==1
                            joined=(native_w0!=rodata_selector)
                            if options_446:
                                # No W0 mutation: native 0x128e38..0x128e3c
                                # loads the selector from the SOURCE-EXECUTED
                                # options object via SOURCE-EXECUTED prologue
                                # pointer store; only X2 input was test-supplied.
                                assert native_w0==rodata_selector and not joined,(
                                    "source-native options did not reach W0",
                                    i,native_w0,rodata_selector)
                                assert vm.u64(sp+0x4e8)==original_opts_ptr
                            elif joined:
                                # Original checkpoint445 explicit bounded
                                # W0 test ABI join remains available alone.
                                uc.reg_write(UC_ARM64_REG_W0,rodata_selector)
                            state.update(loss_mode=True,loss_trace=[],
                                         loss_factory_entries=0,loss_return_pc=None)
                            uc.emu_start(POINT_SETUP_STOP,vm.ns["RET"],
                                         timeout=5_000_000,count=1800)
                            assert state["loss_return_pc"]==LOSS_FACTORY_RETURN,(
                                "original BL to loss factory did not return",i,
                                hex(uc.reg_read(UC_ARM64_REG_PC)),
                                state["loss_trace"][-28:])
                            assert state["loss_factory_entries"]==1,(
                                "source native loss factory entry count",i,
                                state["loss_factory_entries"],
                                state["loss_trace"][-28:])
                            assert state["loss_trace"][0]==hex(POINT_SETUP_STOP)
                            assert state["loss_trace"][-1]==hex(LOSS_FACTORY_RETURN)
                            loss_ptr=uc.reg_read(UC_ARM64_REG_X0)
                            assert loss_ptr and loss_ptr%8==0,(
                                "invalid original HuberLoss returned object",i,hex(loss_ptr))
                            native_loss=bytes(uc.mem_read(loss_ptr,16))
                            loss_vptr,delta_bits=struct.unpack("<2Q",native_loss)
                            assert loss_vptr==HUBER_VPTR,(
                                "actual source-native loss vptr is not Huber",
                                i,hex(loss_vptr))
                            assert delta_bits==HUBER_DELTA_BITS,(
                                "original native Huber delta not 35.0",
                                i,hex(delta_bits))
                            assert bytes(uc.mem_read(point_begin,28))==source_first_row
                            assert hashlib.sha256(bytes(uc.mem_read(
                                point_begin,point_count*28))).hexdigest()==original_full_points_sha
                            receipt["source_original_loss_call_445_rows"].append({
                                "pair_index":i,"status_u32":statuses[i],
                                "native_solver_gate_skipped":False,
                                "original_native_caller_w0_before_abi_join":native_w0,
                                "source_original_selector_from_elf_rodata":rodata_selector,
                                "source_original_selector_abi_join_test_controlled":joined,
                                "source_original_source_options_stack_not_executed":not options_446,
                                "source_original_native_option_initializer_executed_446":options_446,
                                "source_original_native_prologue_pointer_store_executed_446":options_446,
                                "source_original_native_w0_no_register_patch_446":options_446 and not joined,
                                "source_original_real_native_bl_entry_pc":hex(POINT_SETUP_STOP),
                                "source_original_native_factory_method_pc":hex(POINT_HELPER_TARGET),
                                "source_original_native_factory_return_pc":hex(LOSS_FACTORY_RETURN),
                                "source_original_loss_factory_entry_count":state["loss_factory_entries"],
                                "source_original_loss_factory_caller_executed":True,
                                "original_returned_loss_object_ptr":hex(loss_ptr),
                                "original_returned_loss_object_16_bytes_hex":native_loss.hex(),
                                "source_original_loss_vtable_ptr":hex(loss_vptr),
                                "source_original_huber_delta_f64_bits":delta_bits,
                                "source_original_loss_object_matches_huber_delta35":True,
                                "source_original_first_28_matcher_row_unchanged":True,
                                "source_original_loss_code_trace_pcs":state["loss_trace"][-50:],
                            })
                            state["loss_mode"]=False
                            receipt["source_original_point_setup_loss_factory_executed_444"]=True
                            if point_cost_447:
                                # Uninterrupted original caller CPU state:
                                # 0x128e44 MOV X26,X0 => original loss ptr;
                                # 0x128e48 MOV W0,#40; original 0x128e4c BL
                                # invokes this fixture's mapped allocator;
                                # 0x128e50..7c widen 4 genuine original
                                # matcher row F32s to F64, preserve F32 scale.
                                assert uc.reg_read(UC_ARM64_REG_PC)==POINT_COST_START
                                assert uc.reg_read(UC_ARM64_REG_X0)==loss_ptr
                                assert uc.reg_read(UC_ARM64_REG_X28)==point_begin
                                assert uc.reg_read(UC_ARM64_REG_X25)==0
                                state.update(point_cost_mode=True,point_cost_trace=[],
                                             point_cost_allocator_entries=0,
                                             point_cost_stop=None,
                                             point_cost_malloc_return_x0=None)
                                uc.emu_start(POINT_COST_START,vm.ns["RET"],
                                             timeout=5_000_000,count=600)
                                assert state["point_cost_stop"]==POINT_COST_STOP,(
                                    "source point cost initialization boundary absent",i,
                                    state["point_cost_trace"][-30:])
                                assert uc.reg_read(UC_ARM64_REG_PC)==POINT_COST_STOP
                                visited=[pc for pc in state["point_cost_trace"]
                                         if pc in POINT_COST_REQUIRED_PCS]
                                assert visited==POINT_COST_REQUIRED_PCS,(
                                    "source native point payload instruction sequence",i,
                                    [hex(v) for v in visited])
                                assert state["point_cost_allocator_entries"]==1,(
                                    "source original 40-byte malloc count",i,
                                    state["point_cost_allocator_entries"])
                                cost_ptr=uc.reg_read(UC_ARM64_REG_X27)
                                assert cost_ptr and cost_ptr%8==0,(
                                    "original cost payload buffer pointer",i,hex(cost_ptr))
                                assert state["point_cost_malloc_return_x0"]==cost_ptr,(
                                    "native X27 does not own malloc return",i)
                                assert uc.reg_read(UC_ARM64_REG_X26)==loss_ptr,(
                                    "original native loss object ownership lost",i)
                                actual_data=bytes(uc.mem_read(
                                    cost_ptr,POINT_COST_DATA_PREFIX))
                                source_coordinates=struct.unpack("<4f",source_first_row[:16])
                                expected_data=(struct.pack("<4d",*source_coordinates)+
                                               source_first_row[24:28])
                                assert actual_data==expected_data,(
                                    "native original point cost differs from F32→F64 source rows",
                                    i,actual_data.hex(),expected_data.hex())
                                assert bytes(uc.mem_read(point_begin,28))==source_first_row
                                assert hashlib.sha256(bytes(uc.mem_read(
                                    point_begin,point_count*28))).hexdigest()==original_full_points_sha
                                receipt["source_original_point_cost_447_rows"].append({
                                    "pair_index":i,"status_u32":statuses[i],
                                    "native_solver_gate_skipped":False,
                                    "source_original_point_cost_payload_written":True,
                                    "source_original_native_cost_payload_allocation_bytes":POINT_COST_DATA_SIZE,
                                    "source_original_native_cost_allocator_pc":hex(POINT_COST_MALLOC),
                                    "source_original_native_cost_allocator_entry_count":1,
                                    "source_original_cost_payload_owner_x27":hex(cost_ptr),
                                    "source_original_loss_ptr_owner_x26":hex(loss_ptr),
                                    "source_original_native_cost_payload_prefix_36_hex":actual_data.hex(),
                                    "source_original_expected_source_28_row_widening_hex":expected_data.hex(),
                                    "source_original_matcher_row_28_hex":source_first_row.hex(),
                                    "source_original_native_4f32_to_4f64_verified":True,
                                    "source_original_native_weight_scale_f32_preserved":True,
                                    "source_original_original_source_rows_unchanged":True,
                                    "source_original_native_cost_payload_source_pcs":[
                                        hex(pc) for pc in visited],
                                    "source_original_native_cost_payload_stop_pc":hex(POINT_COST_STOP),
                                    "source_original_next_cost_functor_allocation_not_executed":True,
                                })
                                state["point_cost_mode"]=False
                                receipt["source_original_point_cost_447_allocator_source_called"]=True
                                if point_owner_448:
                                    # This continues the same GCam CPU state
                                    # after its original 40-byte payload writes.
                                    # It executes original 56-byte allocation,
                                    # native constructor 0x12e2fc and RETURNS
                                    # to 0x128e90; no later Ceres wiring.
                                    assert uc.reg_read(UC_ARM64_REG_PC)==POINT_OWNER_START
                                    cost_bytes_before=bytes(uc.mem_read(
                                        cost_ptr,POINT_COST_DATA_PREFIX))
                                    state.update(point_owner_mode=True,
                                                 point_owner_trace=[],
                                                 point_owner_allocator_entries=0,
                                                 point_owner_constructor_entries=0,
                                                 point_owner_malloc_return_x0=None,
                                                 point_owner_stop=None)
                                    uc.emu_start(POINT_OWNER_START,vm.ns["RET"],
                                                 timeout=5_000_000,count=800)
                                    assert state["point_owner_stop"]==POINT_OWNER_STOP,(
                                        "original native cost owner ctor not returned",i,
                                        [hex(pc) for pc in state["point_owner_trace"][-40:]])
                                    assert uc.reg_read(UC_ARM64_REG_PC)==POINT_OWNER_STOP
                                    assert state["point_owner_allocator_entries"]==1
                                    assert state["point_owner_constructor_entries"]==1
                                    assert [pc for pc in state["point_owner_trace"]
                                            if pc in POINT_OWNER_CONSTRUCTOR_PCS]==POINT_OWNER_CONSTRUCTOR_PCS,(
                                        "native point cost constructor seven original source PCs",i,
                                        [hex(pc) for pc in state["point_owner_trace"][-35:]])
                                    owner_ptr=uc.reg_read(UC_ARM64_REG_X28)
                                    assert owner_ptr and owner_ptr%8==0
                                    assert owner_ptr==state["point_owner_malloc_return_x0"]
                                    expected_owner=struct.pack("<Q",POINT_OWNER_VPTR)+bytes(28)
                                    actual_owner=bytes(uc.mem_read(owner_ptr,36))
                                    assert actual_owner==expected_owner,(
                                        "native source owner initializer bytes",i,
                                        actual_owner.hex(),expected_owner.hex())
                                    assert uc.reg_read(UC_ARM64_REG_X27)==cost_ptr
                                    assert uc.reg_read(UC_ARM64_REG_X26)==loss_ptr
                                    assert bytes(uc.mem_read(
                                        cost_ptr,POINT_COST_DATA_PREFIX))==cost_bytes_before
                                    assert bytes(uc.mem_read(point_begin,28))==source_first_row
                                    assert hashlib.sha256(bytes(uc.mem_read(
                                        point_begin,point_count*28))).hexdigest()==original_full_points_sha
                                    receipt["source_original_cost_owner_448_rows"].append({
                                        "pair_index":i,"status_u32":statuses[i],
                                        "native_solver_gate_skipped":False,
                                        "source_original_cost_owner_constructed":True,
                                        "source_original_native_owner_allocation_bytes":POINT_OWNER_ALLOC_SIZE,
                                        "source_original_native_owner_allocator_pc":hex(POINT_OWNER_MALLOC),
                                        "source_original_native_owner_constructor_pc":hex(POINT_OWNER_CONSTRUCTOR),
                                        "source_original_native_owner_allocator_entries":1,
                                        "source_original_native_owner_constructor_entries":1,
                                        "source_original_native_owner_address":hex(owner_ptr),
                                        "source_original_native_owner_vtable":hex(POINT_OWNER_VPTR),
                                        "source_original_native_owner_initial_36_hex":actual_owner.hex(),
                                        "source_original_native_owner_initial_bytes_verified":True,
                                        "source_original_native_owner_constructor_source_pcs":[
                                            hex(pc) for pc in POINT_OWNER_CONSTRUCTOR_PCS],
                                        "source_original_native_owner_stop_pc":hex(POINT_OWNER_STOP),
                                        "source_original_previous_cost_data_x27":hex(cost_ptr),
                                        "source_original_previous_loss_x26":hex(loss_ptr),
                                        "source_original_cost_data_and_matcher_unchanged":True,
                                        "source_original_cost_registration_not_executed":True,
                                    })
                                    state["point_owner_mode"]=False
                                    if point_wiring_450:
                                        assert uc.reg_read(UC_ARM64_REG_PC)==POINT_WIRING_START
                                        assert vm.u64(sp+0x40)==expected_x40
                                        assert bytes(uc.mem_read(sp+0x50,16))==rodata_template
                                        state.update(point_wiring_mode=True,
                                                     point_wiring_trace=[],
                                                     point_wiring_stop=None,
                                                     point_wiring_allocator_entries=0,
                                                     point_wiring_malloc_result_x0=None)
                                        uc.emu_start(POINT_WIRING_START,vm.ns["RET"],
                                                     timeout=5_000_000,count=500)
                                        assert state["point_wiring_stop"]==POINT_WIRING_STOP,(
                                            "source native point owner vtable/params not wired",
                                            i,[hex(pc) for pc in state["point_wiring_trace"][-40:]])
                                        assert uc.reg_read(UC_ARM64_REG_PC)==POINT_WIRING_STOP
                                        assert state["point_wiring_allocator_entries"]==1
                                        visited=[pc for pc in state["point_wiring_trace"]
                                                 if pc in POINT_WIRING_PCS]
                                        assert visited==POINT_WIRING_PCS,(
                                            "original native cost wiring PC trace",i,
                                            [hex(pc) for pc in visited])
                                        parameter_ptr=uc.reg_read(UC_ARM64_REG_X29)
                                        assert parameter_ptr and parameter_ptr%8==0
                                        assert parameter_ptr==state["point_wiring_malloc_result_x0"]
                                        assert bytes(uc.mem_read(parameter_ptr,16))==rodata_template
                                        actual_owner=bytes(uc.mem_read(owner_ptr,36))
                                        expected_owner=(struct.pack("<Q",expected_x40)+
                                                        bytes(24)+struct.pack("<I",2))
                                        assert actual_owner==expected_owner,(
                                            "original source cost owner vtable/size mismatch",
                                            i,actual_owner.hex(),expected_owner.hex())
                                        assert uc.reg_read(UC_ARM64_REG_X28)==owner_ptr
                                        assert uc.reg_read(UC_ARM64_REG_X27)==cost_ptr
                                        assert uc.reg_read(UC_ARM64_REG_X26)==loss_ptr
                                        assert bytes(uc.mem_read(
                                            cost_ptr,POINT_COST_DATA_PREFIX))==cost_bytes_before
                                        assert bytes(uc.mem_read(point_begin,28))==source_first_row
                                        assert hashlib.sha256(bytes(uc.mem_read(
                                            point_begin,point_count*28))).hexdigest()==original_full_points_sha
                                        receipt["source_original_point_wiring_450_rows"].append({
                                            "pair_index":i,"status_u32":statuses[i],
                                            "native_solver_gate_skipped":False,
                                            "source_original_point_wiring_executed":True,
                                            "source_original_cost_owner_address":hex(owner_ptr),
                                            "source_original_point_parameter_block_address":hex(parameter_ptr),
                                            "source_original_point_parameter_block_16_hex":rodata_template.hex(),
                                            "source_original_native_wired_vtable_address":hex(expected_x40),
                                            "source_original_native_wired_cost_owner_36_hex":actual_owner.hex(),
                                            "source_original_native_residual_dimension":2,
                                            "source_original_parameter_owner_malloc_bytes":16,
                                            "source_original_parameter_owner_allocator_entries":1,
                                            "source_original_point_wiring_source_pcs":[hex(pc) for pc in visited],
                                            "source_original_point_wiring_stop_pc":hex(POINT_WIRING_STOP),
                                            "source_original_point_wiring_stack_source_native":True,
                                            "source_original_data_loss_matcher_unchanged":True,
                                            "source_original_ceres_problem_registration_unexecuted":True,
                                        })
                                        state["point_wiring_mode"]=False
                                        if point_row_451:
                                            # Original 0x128eb8 CBZ must use
                                            # the actual source-created empty
                                            # owner+8 pointer, and THEN execute
                                            # the real 0x128db4..0x128e00
                                            # source cost wrapper ownership.
                                            assert uc.reg_read(UC_ARM64_REG_PC)==POINT_CBZ_START
                                            assert uc.reg_read(UC_ARM64_REG_X0)==0
                                            assert vm.u64(owner_ptr+8)==0
                                            assert bytes(uc.mem_read(parameter_ptr,16))==rodata_template
                                            state.update(point_row_mode=True,
                                                         point_row_trace=[],
                                                         point_row_stop=None,
                                                         point_row_ceres_add_entries=0)
                                            uc.emu_start(POINT_CBZ_START,vm.ns["RET"],
                                                         timeout=5_000_000,count=100)
                                            assert state["point_row_stop"]==POINT_CERES_CALL_STOP,(
                                                "source point row did not reach Ceres BL stop",
                                                i,[hex(pc) for pc in state["point_row_trace"]])
                                            assert state["point_row_trace"]==POINT_ROW_SOURCE_PCS,(
                                                "source original CBZ/numeric row setup PC sequence",
                                                i,[hex(pc) for pc in state["point_row_trace"]])
                                            assert state["point_row_ceres_add_entries"]==0
                                            assert uc.reg_read(UC_ARM64_REG_PC)==POINT_CERES_CALL_STOP
                                            assert uc.reg_read(UC_ARM64_REG_X0)==sp+0x4a0
                                            assert uc.reg_read(UC_ARM64_REG_X1)==owner_ptr
                                            assert uc.reg_read(UC_ARM64_REG_X2)==loss_ptr
                                            assert uc.reg_read(UC_ARM64_REG_X3)==sp+0x2b0
                                            assert uc.reg_read(UC_ARM64_REG_W4)==4
                                            assert uc.reg_read(UC_ARM64_REG_X24)==1
                                            assert uc.reg_read(UC_ARM64_REG_X25)==0
                                            assert uc.reg_read(UC_ARM64_REG_X29)==parameter_ptr
                                            assert uc.reg_read(UC_ARM64_REG_X28)==owner_ptr
                                            assert uc.reg_read(UC_ARM64_REG_X27)==cost_ptr
                                            assert uc.reg_read(UC_ARM64_REG_X26)==loss_ptr
                                            assert vm.u64(owner_ptr)==POINT_ROW_WRAPPER_VPTR
                                            assert vm.u64(owner_ptr+8)==parameter_ptr
                                            assert vm.u64(owner_ptr+16)==parameter_ptr+16
                                            assert vm.u64(owner_ptr+24)==parameter_ptr+16
                                            assert struct.unpack("<I",bytes(uc.mem_read(
                                                owner_ptr+32,4)))[0]==2
                                            assert vm.u64(owner_ptr+40)==cost_ptr
                                            assert struct.unpack("<I",bytes(uc.mem_read(
                                                owner_ptr+48,4)))[0]==1
                                            assert bytes(uc.mem_read(sp+0x2b0,0x20))==struct.pack(
                                                "<4Q",uc.reg_read(UC_ARM64_REG_X23),
                                                uc.reg_read(UC_ARM64_REG_X22),
                                                sp+0x4b0,sp+0x4a8)
                                            assert bytes(uc.mem_read(parameter_ptr,16))==rodata_template
                                            assert bytes(uc.mem_read(cost_ptr,POINT_COST_DATA_PREFIX))==cost_bytes_before
                                            assert bytes(uc.mem_read(point_begin,28))==source_first_row
                                            assert hashlib.sha256(bytes(uc.mem_read(
                                                point_begin,point_count*28))).hexdigest()==original_full_points_sha
                                            receipt["source_original_point_row_451_rows"].append({
                                                "pair_index":i,"status_u32":statuses[i],
                                                "native_solver_gate_skipped":False,
                                                "source_original_first_point_row_handoff_executed":True,
                                                "source_original_native_cbz_null_owner_taken":True,
                                                "source_original_native_cbz_source_pc":hex(POINT_CBZ_START),
                                                "source_original_native_branch_destination":hex(POINT_ROW_SETUP_START),
                                                "source_original_native_row_source_pcs":[hex(v) for v in state["point_row_trace"]],
                                                "source_original_native_handoff_stop_pc":hex(POINT_CERES_CALL_STOP),
                                                "source_original_native_cost_wrapper_vtable":hex(POINT_ROW_WRAPPER_VPTR),
                                                "source_original_native_4_parameter_block_sizes":list(struct.unpack("<4I",rodata_template)),
                                                "source_original_native_4_parameter_pointer_args":[
                                                    hex(uc.reg_read(UC_ARM64_REG_X23)),
                                                    hex(uc.reg_read(UC_ARM64_REG_X22)),
                                                    hex(sp+0x4b0),hex(sp+0x4a8)],
                                                "source_original_cost_owner_ptr":hex(owner_ptr),
                                                "source_original_huber_loss_ptr":hex(loss_ptr),
                                                "source_original_native_point_cost_data_ptr":hex(cost_ptr),
                                                "source_original_native_param_sizes_ptr":hex(parameter_ptr),
                                                "source_original_native_residual_dimension":2,
                                                "source_original_native_wrapper_residual_metadata_one":True,
                                                "source_original_native_add_residual_arg_count":4,
                                                "source_original_native_first_point_observation_unchanged":True,
                                                "source_original_native_add_residual_BL_not_executed":True,
                                            })
                                            state["point_row_mode"]=False
                                            if registration_455 and i == 0:
                                                # First eligible source 0->1 matcher pair.
                                                from importlib.util import spec_from_file_location, module_from_spec
                                                from pathlib import Path
                                                probe_path_455 = (Path(__file__).resolve().parents[1] /
                                                    "checkpoint455" / "live_first_native_registration_entry.py")
                                                spec_455 = spec_from_file_location("photosphere_native_first_add_455", probe_path_455)
                                                assert spec_455 and spec_455.loader
                                                mod_455 = module_from_spec(spec_455)
                                                spec_455.loader.exec_module(mod_455)
                                                state["first_add_455_mode"]=True
                                                try:
                                                    result_455 = mod_455.source_original_first_add_entry_455(
                                                        vm, sp, cost_owner=owner_ptr,
                                                        loss_owner=loss_ptr, point_data=cost_ptr,
                                                        point_source=point_begin,
                                                        scratch_456=scratch_456,
                                                        sort_457=sort_457,
                                                        postsort_458=postsort_458,
                                                        parameter_459=parameter_459,
                                                        tree_insert_460=tree_insert_460,
                                                        second_461=second_461,
                                                        second_insert_462=second_insert_462,
                                                        third_463=third_463)
                                                    receipt["source_original_first_registration_455_probe"]=result_455
                                                    if scratch_456:
                                                        receipt["source_original_first_scratch_456_probe"]=result_455["source_original_456_scratch_probe"]
                                                    if sort_457:
                                                        receipt["source_original_four_pointer_sort_457_probe"]=result_455["source_original_457_sort_probe"]
                                                    if postsort_458:
                                                        receipt["source_original_postsort_458_probe"]=result_455["source_original_458_postsort_probe"]
                                                    if parameter_459:
                                                        receipt["source_original_first_parameter_459_probe"]=result_455["source_original_459_first_parameter_probe"]
                                                    if tree_insert_460:
                                                        receipt["source_original_first_tree_insert_460_probe"]=result_455["source_original_460_first_tree_insert_probe"]
                                                    if second_461:
                                                        receipt["source_original_second_parameter_461_probe"]=result_455["source_original_461_second_parameter_probe"]
                                                    if second_insert_462:
                                                        receipt["source_original_second_tree_insert_462_probe"]=result_455["source_original_462_second_tree_insert_probe"]
                                                    if third_463:
                                                        receipt["source_original_third_parameter_463_probe"]=result_455["source_original_463_third_parameter_probe"]
                                                    if fourth_465:
                                                        third=result_455["source_original_463_third_parameter_probe"]
                                                        assert third is not None
                                                        triple=third["original_source_464_third_tree_insert_probe"]
                                                        assert triple is not None
                                                        receipt["source_original_fourth_parameter_465_probe"]=triple["original_source_465_fourth_parameter_probe"]
                                                        if fourth_tree_466:
                                                            fourth=receipt["source_original_fourth_parameter_465_probe"]
                                                            assert fourth is not None
                                                            receipt["source_original_fourth_tree_insert_466_probe"]=fourth["original_source_466_fourth_tree_insert_probe"]
                                                            if caller_467:
                                                                four_tree=receipt["source_original_fourth_tree_insert_466_probe"]
                                                                assert four_tree is not None
                                                                receipt["source_original_fourth_caller_completion_467_probe"]=four_tree["original_source_467_fourth_caller_completion_probe"]
                                                                if allocator_468:
                                                                    caller=receipt["source_original_fourth_caller_completion_467_probe"]
                                                                    assert caller is not None
                                                                    receipt["source_original_post_four_allocator_468_probe"]=caller["original_source_468_post_four_allocator_probe"]
                                                                    if residual_ctor_469:
                                                                        alloc=receipt["source_original_post_four_allocator_468_probe"]
                                                                        assert alloc is not None
                                                                        receipt["source_original_residual_owner_ctor_469_probe"]=alloc["original_source_469_residual_owner_ctor_probe"]
                                                                        if residual_array_470:
                                                                            ctor=receipt["source_original_residual_owner_ctor_469_probe"]
                                                                            assert ctor is not None
                                                                            receipt["source_original_residual_parameter_array_470_probe"]=ctor["original_source_470_residual_parameter_array_probe"]
                                                                            if memmove_return_471:
                                                                                array=receipt["source_original_residual_parameter_array_470_probe"]
                                                                                assert array is not None
                                                                                receipt["source_original_residual_memmove_return_471_probe"]=array["original_source_471_residual_memmove_return_probe"]
                                                                                if caller_frontier_472:
                                                                                    returned=receipt["source_original_residual_memmove_return_471_probe"]
                                                                                    assert returned is not None
                                                                                    receipt["source_original_residual_registration_caller_472_probe"]=returned["original_source_472_residual_caller_frontier_probe"]
                                                                                    if residual_storage_473:
                                                                                        caller=receipt["source_original_residual_registration_caller_472_probe"]
                                                                                        assert caller is not None
                                                                                        receipt["source_original_residual_vector_storage_473_probe"]=caller["original_source_473_residual_8byte_vector_allocation_probe"]
                                                                                        if residual_node_alloc_474:
                                                                                            storage=receipt["source_original_residual_vector_storage_473_probe"]
                                                                                            assert storage is not None
                                                                                            receipt["source_original_residual_node_allocation_474_probe"]=storage["original_source_474_residual_node_allocation_probe"]
                                                finally:
                                                    state["first_add_455_mode"]=False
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
                    "traceback_tail":traceback.format_exc(limit=-12 if third_463 else 9)[-4000 if third_463 else -2300:],
                    "pc":hex(uc.reg_read(UC_ARM64_REG_PC)),
                    "recent_pcs":state.get("pcs",[])[-30:],
                    "real_bodies":state.get("real_bodies",[]),
                }
                break
    finally:
        uc.hook_del(wh)
        uc.hook_del(h)
        uc.mem_write(sp+0x4c8,original_sample_stack)
        if options_446:
            uc.mem_write(sp+0x4e8,old_options_ptr_stack)
        if point_wiring_450:
            uc.mem_write(sp+0x40,saved_vtable_stack)
            uc.mem_write(sp+0x20,saved_preloop_stack)
        if point_row_451:
            uc.mem_write(sp+0x2b0,saved_point_call_stack)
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
    loss_rows=receipt["source_original_loss_call_445_rows"]
    receipt["source_original_loss_call_445_completed"]=(
        loss_445 and receipt["source_original_first_point_setup_444_completed"]
        and len(loss_rows)==6
        and [r["source_original_loss_factory_caller_executed"] for r in loss_rows]
             ==[True,True,True,True,False,True]
        and all(r["native_solver_gate_skipped"] or (
            r["source_original_loss_factory_entry_count"]==1 and
            r["source_original_loss_vtable_ptr"]==hex(HUBER_VPTR) and
            r["source_original_huber_delta_f64_bits"]==HUBER_DELTA_BITS and
            r["source_original_first_28_matcher_row_unchanged"])
            for r in loss_rows)
        and receipt["source_original_nested_vector_payloads_unchanged_443"]
        and receipt["source_original_pair_buffer_unchanged"]
        and not writes and
        "source_original_callback_execution_error" not in receipt)
    receipt["source_original_options_loss_selector_no_w0_substitution_446"]=(
        options_446 and len(loss_rows)==6 and
        all(r["native_solver_gate_skipped"] or (
            r["original_native_caller_w0_before_abi_join"]==1 and
            not r["source_original_selector_abi_join_test_controlled"] and
            r["source_original_native_option_initializer_executed_446"] and
            r["source_original_native_prologue_pointer_store_executed_446"] and
            r["source_original_native_w0_no_register_patch_446"])
            for r in loss_rows))
    receipt["source_original_loss_call_446_completed"]=(
        options_446 and receipt["source_original_loss_call_445_completed"]
        and receipt["source_original_options_init_446_completed"]
        and receipt["source_original_options_prologue_handoff_446_completed"]
        and receipt["source_original_options_loss_selector_no_w0_substitution_446"]
        and hashlib.sha256(bytes(uc.mem_read(
            original_opts_ptr,0x38))).hexdigest()==hashlib.sha256(
                native_opts_bytes).hexdigest())
    cost_rows=receipt["source_original_point_cost_447_rows"]
    receipt["source_original_point_cost_447_completed"]=(
        point_cost_447 and receipt["source_original_loss_call_446_completed"]
        and len(cost_rows)==6 and
        [r["source_original_point_cost_payload_written"] for r in cost_rows]
            ==[True,True,True,True,False,True]
        and all(r["native_solver_gate_skipped"] or (
            r["source_original_native_cost_payload_allocation_bytes"]==40
            and r["source_original_native_cost_allocator_entry_count"]==1
            and r["source_original_native_4f32_to_4f64_verified"]
            and r["source_original_native_weight_scale_f32_preserved"]
            and r["source_original_original_source_rows_unchanged"]
            and r["source_original_native_cost_payload_source_pcs"]==[
                hex(pc) for pc in POINT_COST_REQUIRED_PCS]
            and r["source_original_next_cost_functor_allocation_not_executed"])
            for r in cost_rows)
        and receipt["source_original_source_camera_unchanged"]
        and receipt["source_original_provider_owned_children_unchanged"]
        and receipt["source_original_nested_vector_payloads_unchanged_443"]
        and receipt["source_original_pair_buffer_unchanged"]
        and not writes and
        "source_original_callback_execution_error" not in receipt)
    owner_rows=receipt["source_original_cost_owner_448_rows"]
    receipt["source_original_cost_owner_448_completed"]=(
        point_owner_448 and receipt["source_original_point_cost_447_completed"]
        and len(owner_rows)==6 and
        [r["source_original_cost_owner_constructed"] for r in owner_rows]
          ==[True,True,True,True,False,True]
        and all(r["native_solver_gate_skipped"] or (
            r["source_original_native_owner_allocation_bytes"]==56 and
            r["source_original_native_owner_allocator_entries"]==1 and
            r["source_original_native_owner_constructor_entries"]==1 and
            r["source_original_native_owner_vtable"]==hex(POINT_OWNER_VPTR) and
            r["source_original_native_owner_initial_bytes_verified"] and
            r["source_original_cost_data_and_matcher_unchanged"] and
            r["source_original_native_owner_constructor_source_pcs"]==[
                hex(pc) for pc in POINT_OWNER_CONSTRUCTOR_PCS] and
            r["source_original_cost_registration_not_executed"])
            for r in owner_rows)
        and receipt["source_original_nested_vector_payloads_unchanged_443"]
        and receipt["source_original_pair_buffer_unchanged"]
        and receipt["source_original_provider_owned_children_unchanged"]
        and not writes and
        "source_original_callback_execution_error" not in receipt)
    wiring_rows=receipt["source_original_point_wiring_450_rows"]
    receipt["source_original_point_wiring_450_completed"]=(
        point_wiring_450 and receipt["source_original_cost_owner_448_completed"]
        and receipt["source_original_point_wiring_450_stack_source_executed"]
        and len(wiring_rows)==6
        and [r["source_original_point_wiring_executed"] for r in wiring_rows]
           ==[True,True,True,True,False,True]
        and all(r["native_solver_gate_skipped"] or (
            r["source_original_native_residual_dimension"]==2
            and r["source_original_parameter_owner_malloc_bytes"]==16
            and r["source_original_parameter_owner_allocator_entries"]==1
            and r["source_original_native_wired_vtable_address"]==hex(expected_x40)
            and r["source_original_point_parameter_block_16_hex"]==rodata_template.hex()
            and r["source_original_point_wiring_source_pcs"]==[
                hex(pc) for pc in POINT_WIRING_PCS]
            and r["source_original_data_loss_matcher_unchanged"]
            and r["source_original_ceres_problem_registration_unexecuted"])
           for r in wiring_rows)
        and receipt["source_original_pair_buffer_unchanged"]
        and receipt["source_original_nested_vector_payloads_unchanged_443"]
        and receipt["source_original_provider_owned_children_unchanged"]
        and not writes and
        "source_original_callback_execution_error" not in receipt)
    row451=receipt["source_original_point_row_451_rows"]
    receipt["source_original_point_row_451_completed"]=(
        point_row_451 and receipt["source_original_point_wiring_450_completed"]
        and len(row451)==6
        and [r["source_original_first_point_row_handoff_executed"] for r in row451]
            ==[True,True,True,True,False,True]
        and all(r["native_solver_gate_skipped"] or (
            r["source_original_native_cbz_null_owner_taken"]
            and r["source_original_native_cost_wrapper_vtable"]==hex(POINT_ROW_WRAPPER_VPTR)
            and r["source_original_native_4_parameter_block_sizes"]==[4,4,2,1]
            and r["source_original_native_add_residual_arg_count"]==4
            and r["source_original_native_residual_dimension"]==2
            and r["source_original_native_row_source_pcs"]==[
                hex(v) for v in POINT_ROW_SOURCE_PCS]
            and r["source_original_native_add_residual_BL_not_executed"]
            and r["source_original_native_first_point_observation_unchanged"])
            for r in row451)
        and receipt["source_original_source_camera_unchanged"]
        and receipt["source_original_provider_owned_children_unchanged"]
        and receipt["source_original_nested_vector_payloads_unchanged_443"]
        and receipt["source_original_pair_buffer_unchanged"]
        and not writes and
        "source_original_callback_execution_error" not in receipt)
    if problem_ctor_453:
        receipt["source_original_problem_ctor_453_completed"]=(
            receipt["source_original_problem_ctor_453_completed"]
            and receipt["source_original_problem_ctor_453_probe"] is not None
            and receipt["source_original_problem_ctor_453_probe"]["source_original_native_three_allocations"]
                ==PROBLEM_NATIVE_CTOR_ALLOC_REQUESTS
            and receipt["source_original_problem_ctor_453_probe"]["source_original_native_internal_constructor_fields_verified"]
            and receipt["source_original_problem_ctor_453_probe"]["source_original_native_216byte_auxiliary_initializer_executed"] is False
            and receipt["source_original_point_row_451_completed"]
            and receipt["source_original_pair_buffer_unchanged"]
            and receipt["source_original_source_camera_unchanged"]
            and receipt["source_original_provider_owned_children_unchanged"]
            and "source_original_callback_execution_error" not in receipt)
    if problem_ctor_454:
        proof_454=receipt["source_original_problem_ctor_454_probe"]
        receipt["source_original_problem_ctor_454_completed"]=(
            receipt["source_original_problem_ctor_454_completed"]
            and receipt["source_original_problem_ctor_453_completed"]
            and proof_454 is not None
            and proof_454["source_original_full_problem_constructor_source_executed"]
            and proof_454["source_original_pimpl_plus28_pointer_native_attached"]
            and proof_454["source_original_sp_plus4a0_wrapper_native_attached"]
            and proof_454["source_original_problem_residual_registration_unexecuted"]
            and receipt["source_original_pair_buffer_unchanged"]
            and receipt["source_original_source_camera_unchanged"]
            and receipt["source_original_provider_owned_children_unchanged"]
            and "source_original_callback_execution_error" not in receipt)
    if registration_455:
        entry_455=receipt["source_original_first_registration_455_probe"]
        receipt["source_original_first_registration_455_completed"]=(
            entry_455 is not None
            and entry_455["original_source_0x128e04_call_executed"]
            and entry_455["original_source_0x133ba0_wrapper_dereference_executed"]
            and entry_455["original_source_0x134720_registration_entry_executed"]
            and entry_455["original_source_native_problem_pimpl_owned"]
            and entry_455["original_source_parameter_count_check_passed"]
            and entry_455["original_source_first_allocator_request_bytes"]==32
            and not entry_455["original_source_first_allocator_called"]
            and entry_455["original_source_first_parameter_lookup_unexecuted"]
            and entry_455["original_source_residual_block_registration_unexecuted"]
            and receipt["source_original_problem_ctor_454_completed"]
            and receipt["source_original_point_row_451_completed"]
            and receipt["source_original_pair_buffer_unchanged"]
            and receipt["source_original_source_camera_unchanged"]
            and receipt["source_original_provider_owned_children_unchanged"]
            and "source_original_callback_execution_error" not in receipt)
    if scratch_456:
        stage_456=receipt["source_original_first_scratch_456_probe"]
        receipt["source_original_first_scratch_456_completed"]=(
            receipt["source_original_first_registration_455_completed"]
            and stage_456 is not None
            and stage_456["source_original_32byte_malloc_BL_executed"]
            and stage_456["source_original_32byte_allocation_returned"]
            and stage_456["source_original_source_memmove_BL_executed"]
            and stage_456["source_original_memmove_import_host_substituted"]
            and stage_456["source_original_parameter_pointer_copy_verified"]
            and stage_456["source_original_first_sort_BL_stop_pc"]=="0x1347b4"
            and not stage_456["source_original_sort_executed"]
            and not stage_456["source_original_first_parameter_lookup_executed"]
            and not stage_456["source_original_residual_registered"]
            and receipt["source_original_pair_buffer_unchanged"]
            and receipt["source_original_source_camera_unchanged"]
            and receipt["source_original_provider_owned_children_unchanged"]
            and "source_original_callback_execution_error" not in receipt)
    if sort_457:
        sorted_probe=receipt["source_original_four_pointer_sort_457_probe"]
        receipt["source_original_four_pointer_sort_457_completed"]=(
            sorted_probe is not None
            and sorted_probe["source_original_four_pointer_sorted_ascending_verified"]
            and sorted_probe["source_original_four_pointer_dispatch_target"]=="0x3cf0e0"
            and sorted_probe["source_original_ceres_native_sort_return_pc"]=="0x1347b8"
            and sorted_probe["source_original_first_parameter_lookup_executed"] is False
            and receipt["source_original_first_scratch_456_completed"]
            and receipt["source_original_point_row_451_completed"]
            and receipt["source_original_source_camera_unchanged"]
            and receipt["source_original_pair_buffer_unchanged"]
            and "source_original_callback_execution_error" not in receipt)
    if postsort_458:
        postsort=receipt["source_original_postsort_458_probe"]
        receipt["source_original_postsort_458_completed"]=(
            postsort is not None
            and postsort["checkpoint"]==458
            and postsort["original_source_3_adjacent_sorted_unique_pointer_checks"]==3
            and postsort["original_source_native_duplicate_rejection_not_taken"]
            and postsort["original_source_postsort_free_BL_executed"]
            and postsort["original_source_free_import_host_substituted"]
            and postsort["original_source_second_32byte_allocation_BL_executed"]
            and postsort["original_source_32byte_zero_memset_BL_executed"]
            and postsort["original_source_memset_import_host_substituted"]
            and postsort["original_source_parameter_result_pointer_buffer_32byte_zero_verified"]
            and postsort["original_source_first_parameter_lookup_callsite_reached"]=="0x134854"
            and postsort["original_source_first_parameter_lookup_unexecuted"]
            and postsort["original_source_problem_owner_heap_unchanged"]
            and receipt["source_original_four_pointer_sort_457_completed"]
            and receipt["source_original_first_scratch_456_completed"]
            and receipt["source_original_pair_buffer_unchanged"]
            and receipt["source_original_source_camera_unchanged"]
            and receipt["source_original_provider_owned_children_unchanged"]
            and "source_original_callback_execution_error" not in receipt)
    if parameter_459:
        param=receipt["source_original_first_parameter_459_probe"]
        receipt["source_original_first_parameter_459_completed"]=(
            param is not None
            and param["checkpoint"]==459
            and param["original_first_parameter_ceres_callsite_executed"]
            and param["original_source_native_parameter_tree_empty_confirmed"]
            and param["original_first_parameter_80byte_malloc_BL_executed"]
            and param["original_first_parameter_object_byte_size"]==80
            and param["original_first_parameter_object_parameter_size"]==4
            and param["original_first_parameter_native_metadata_writes_executed"]
            and param["original_first_parameter_lookup_native_tree_insert_stop_pc"]=="0x133ddc"
            and param["original_first_parameter_native_tree_insertion_unexecuted"]
            and param["original_first_parameter_lookup_return_unexecuted"]
            and param["original_residual_registration_unexecuted"]
            and param["original_native_problem_owner_unchanged"]
            and receipt["source_original_postsort_458_completed"]
            and receipt["source_original_pair_buffer_unchanged"]
            and receipt["source_original_source_camera_unchanged"]
            and receipt["source_original_provider_owned_children_unchanged"]
            and "source_original_callback_execution_error" not in receipt)
    if tree_insert_460:
        tree=receipt["source_original_first_tree_insert_460_probe"]
        receipt["source_original_first_tree_insert_460_completed"]=(
            tree is not None
            and tree["checkpoint"]==460
            and tree["source_original_first_tree_48byte_malloc_BL_executed"]
            and tree["source_original_first_tree_native_rebalance_call_executed"]
            and tree["source_original_first_tree_native_rebalance_root_color_verified"]
            and tree["source_original_first_tree_root_and_header_source_written"]
            and tree["source_original_first_parameter_tree_count"]==1
            and tree["source_original_native_parameter_first_vector_malloc_BL_executed"]
            and tree["source_original_native_first_parameter_aux_vector_append_verified"]
            and tree["source_original_first_parameter_lookup_return_pc"]=="0x134858"
            and tree["source_original_first_parameter_lookup_native_return_executed"]
            and tree["source_original_first_parameter_object_unchanged"]
            and tree["source_original_original_pimpl_tree_invariants_verified"]
            and tree["source_original_source_28byte_point_unchanged"]
            and tree["source_original_first_result_buffer_unchanged"]
            and tree["source_original_second_parameter_lookup_unexecuted"]
            and receipt["source_original_first_parameter_459_completed"]
            and receipt["source_original_postsort_458_completed"]
            and receipt["source_original_pair_buffer_unchanged"]
            and receipt["source_original_source_camera_unchanged"]
            and receipt["source_original_provider_owned_children_unchanged"]
            and "source_original_callback_execution_error" not in receipt)
    if second_461:
        second=receipt["source_original_second_parameter_461_probe"]
        receipt["source_original_second_parameter_461_completed"]=(
            second is not None
            and second["checkpoint"]==461
            and second["original_second_parameter_caller_loop_executed"]
            and second["original_second_parameter_Ceres_lookup_BL_executed"]
            and second["original_second_parameter_nonempty_tree_traversal_executed"]
            and second["original_second_parameter_source_overlap_helper_executed"]
            and second["original_second_parameter_source_nonoverlap_verified"]
            and second["original_second_parameter_source_overlap_helper_return_verified"]
            and second["original_second_parameter_80byte_malloc_BL_executed"]
            and second["original_second_parameter_allocator_host_mapped"]
            and second["original_second_parameter_dimension"]==4
            and second["original_second_parameter_source_object_initialized"]
            and second["original_first_parameter_result_pointer_source_written"]
            and second["original_first_parameter_tree_and_object_unchanged"]
            and second["original_source_native_Ceres_PImpl_first_tree_unchanged"]
            and second["original_second_parameter_native_tree_insert_stop_pc"]=="0x133ddc"
            and second["original_second_parameter_tree_insertion_unexecuted"]
            and second["original_remaining_parameter_blocks_unexecuted"]
            and second["original_residual_block_registration_unexecuted"]
            and receipt["source_original_first_tree_insert_460_completed"]
            and receipt["source_original_first_parameter_459_completed"]
            and receipt["source_original_postsort_458_completed"]
            and receipt["source_original_pair_buffer_unchanged"]
            and receipt["source_original_source_camera_unchanged"]
            and receipt["source_original_provider_owned_children_unchanged"]
            and "source_original_callback_execution_error" not in receipt)
    if second_insert_462:
        t=receipt["source_original_second_tree_insert_462_probe"]
        receipt["source_original_second_tree_insert_462_completed"]=(
            t is not None
            and t["checkpoint"]==462
            and t["original_second_tree_source_native_48byte_allocation_executed"]
            and t["original_second_tree_source_native_right_child_inserted"]
            and t["original_second_tree_native_rebalance_helper_executed"]
            and t["original_second_tree_root_black_child_red_verified"]
            and t["original_second_tree_node_count"]==2
            and t["original_second_tree_16byte_vector_growth_source_executed"]
            and t["original_second_tree_8byte_imported_memmove_host_substituted"]
            and t["original_second_tree_old_vector_imported_free_host_substituted"]
            and t["original_second_tree_auxiliary_parameter_vector_two_owners_verified"]
            and t["original_second_tree_source_original_lookup_native_return_executed"]
            and t["original_second_tree_native_return_pc"]=="0x134858"
            and t["original_second_tree_first_and_second_80byte_objects_unchanged"]
            and t["original_second_tree_first_observation_cost_loss_unchanged"]
            and t["original_second_tree_four_parameter_pointer_words_unchanged"]
            and t["original_second_tree_32byte_result_array_first_only"]
            and t["original_third_parameter_lookup_unexecuted"]
            and t["original_ceres_residual_registration_unexecuted"]
            and receipt["source_original_second_parameter_461_completed"]
            and receipt["source_original_first_tree_insert_460_completed"]
            and receipt["source_original_first_parameter_459_completed"]
            and receipt["source_original_pair_buffer_unchanged"]
            and receipt["source_original_source_camera_unchanged"]
            and receipt["source_original_provider_owned_children_unchanged"]
            and "source_original_callback_execution_error" not in receipt)
    if third_463:
        third=receipt["source_original_third_parameter_463_probe"]
        receipt["source_original_third_parameter_463_completed"]=(
            third is not None
            and third["checkpoint"]==463
            and third["original_third_parameter_caller_advance_executed"]
            and third["original_third_parameter_native_lookup_executed"]
            and third["original_third_parameter_nonempty_two_node_tree_traversed"]
            and third["original_third_parameter_original_overlap_helper_executed"]
            and third["original_third_parameter_original_overlap_nonthrow_verified"]
            and third["original_third_parameter_source_size_two"]
            and third["original_third_parameter_original_80byte_allocator_BL_executed"]
            and third["original_third_parameter_native_80byte_metadata_initialized"]
            and third["original_third_parameter_tree_count_still_two"]
            and third["original_third_parameter_existing_two_tree_nodes_unchanged"]
            and third["original_third_parameter_existing_two_80byte_objects_unchanged"]
            and third["original_third_parameter_existing_two_owner_vector_unchanged"]
            and third["original_third_parameter_native_result_array_two_pointers"]
            and third["original_third_parameter_input_point_cost_loss_unchanged"]
            and third["original_third_parameter_native_tree_insertion_stop_pc"]=="0x133ddc"
            and third["original_third_parameter_native_tree_insertion_unexecuted"]
            and third["original_fourth_parameter_lookup_unexecuted"]
            and third["original_ceres_residual_registration_unexecuted"]
            and third["original_ceres_optimizer_unexecuted"]
            and receipt["source_original_second_tree_insert_462_completed"]
            and receipt["source_original_second_parameter_461_completed"]
            and receipt["source_original_first_tree_insert_460_completed"]
            and receipt["source_original_first_parameter_459_completed"]
            and receipt["source_original_pair_buffer_unchanged"]
            and receipt["source_original_source_camera_unchanged"]
            and receipt["source_original_provider_owned_children_unchanged"]
            and "source_original_callback_execution_error" not in receipt)
    if fourth_465:
        fourth=receipt["source_original_fourth_parameter_465_probe"]
        receipt["source_original_fourth_parameter_465_completed"]=(
            fourth is not None
            and fourth["checkpoint"]==465
            and fourth["original_fourth_parameter_caller_advance_executed"]
            and fourth["original_fourth_parameter_native_lookup_executed"]
            and fourth["original_fourth_parameter_three_node_tree_traversed"]
            and fourth["original_fourth_parameter_original_overlap_helper_executed"]
            and fourth["original_fourth_parameter_adjacent_third_nonoverlap_verified"]
            and fourth["original_fourth_parameter_dimension_one"]
            and fourth["original_fourth_parameter_original_80byte_allocator_BL_executed"]
            and fourth["original_fourth_parameter_native_80byte_metadata_initialized"]
            and fourth["original_fourth_parameter_tree_count_still_three"]
            and fourth["original_fourth_parameter_existing_three_tree_nodes_unchanged"]
            and fourth["original_fourth_parameter_existing_three_80byte_objects_unchanged"]
            and fourth["original_fourth_parameter_existing_three_owner_vector_unchanged"]
            and fourth["original_fourth_parameter_native_result_array_three_pointers"]
            and fourth["original_fourth_parameter_input_point_cost_loss_unchanged"]
            and fourth["original_fourth_parameter_native_insertion_stop_pc"]=="0x133ddc"
            and fourth["original_fourth_parameter_native_tree_insertion_unexecuted"]
            and fourth["original_ceres_residual_registration_unexecuted"]
            and fourth["original_ceres_optimizer_unexecuted"]
            and receipt["source_original_third_parameter_463_completed"]
            and receipt["source_original_second_tree_insert_462_completed"]
            and receipt["source_original_first_tree_insert_460_completed"]
            and receipt["source_original_pair_buffer_unchanged"]
            and receipt["source_original_source_camera_unchanged"]
            and receipt["source_original_provider_owned_children_unchanged"]
            and "source_original_callback_execution_error" not in receipt)
    if fourth_tree_466:
        fourth_tree=receipt["source_original_fourth_tree_insert_466_probe"]
        receipt["source_original_fourth_tree_insert_466_completed"]=(
            fourth_tree is not None
            and fourth_tree["checkpoint"]==466
            and fourth_tree["original_fourth_tree_source_native_48byte_allocation_executed"]
            and fourth_tree["original_fourth_tree_source_native_left_child_inserted"]
            and fourth_tree["original_fourth_tree_native_rebalance_helper_executed"]
            and fourth_tree["original_fourth_tree_red_uncle_recolor_verified"]
            and fourth_tree["original_fourth_tree_root_remains_black"]
            and fourth_tree["original_fourth_tree_node_count"]==4
            and fourth_tree["original_fourth_tree_source_native_4entry_vector_append_verified"]
            and fourth_tree["original_fourth_tree_no_vector_reallocation"]
            and fourth_tree["original_fourth_tree_native_lookup_return_executed"]
            and fourth_tree["original_fourth_tree_original_caller_stop_pc"]=="0x134858"
            and fourth_tree["original_fourth_tree_all_four_80byte_objects_unchanged"]
            and fourth_tree["original_fourth_tree_source_parameters_point_cost_loss_unchanged"]
            and fourth_tree["original_fourth_tree_result_array_first_three_only"]
            and fourth_tree["original_ceres_residual_registration_unexecuted"]
            and fourth_tree["original_ceres_optimizer_unexecuted"]
            and receipt["source_original_fourth_parameter_465_completed"]
            and receipt["source_original_third_parameter_463_completed"]
            and receipt["source_original_second_tree_insert_462_completed"]
            and receipt["source_original_pair_buffer_unchanged"]
            and receipt["source_original_source_camera_unchanged"]
            and receipt["source_original_provider_owned_children_unchanged"]
            and "source_original_callback_execution_error" not in receipt)
    if caller_467:
        caller=receipt["source_original_fourth_caller_completion_467_probe"]
        receipt["source_original_fourth_caller_completion_467_completed"]=(
            caller is not None
            and caller["checkpoint"]==467
            and caller["original_fourth_parameter_final_result_store_source_executed"]
            and caller["original_four_parameter_native_loop_exited"]
            and caller["original_four_parameter_result_array_all_four_owners"]
            and caller["original_fourth_parameter_native_tree_count_four_unchanged"]
            and caller["original_fourth_parameter_native_tree_colors_unchanged"]
            and caller["original_fourth_parameter_four_80byte_owners_unchanged"]
            and caller["original_fourth_parameter_source_owner_vector_unchanged"]
            and caller["original_fourth_parameter_point_cost_loss_unchanged"]
            and caller["original_fourth_parameter_original_input_pointers_unchanged"]
            and caller["original_next_native_call_not_executed"]
            and caller["original_ceres_residual_registration_not_verified"]
            and caller["original_ceres_optimizer_unexecuted"]
            and receipt["source_original_fourth_tree_insert_466_completed"]
            and receipt["source_original_fourth_parameter_465_completed"]
            and receipt["source_original_third_parameter_463_completed"]
            and receipt["source_original_pair_buffer_unchanged"]
            and receipt["source_original_source_camera_unchanged"]
            and receipt["source_original_provider_owned_children_unchanged"]
            and "source_original_callback_execution_error" not in receipt)
    if allocator_468:
        original_alloc=receipt["source_original_post_four_allocator_468_probe"]
        receipt["source_original_post_four_allocator_468_completed"]=(
            original_alloc is not None
            and original_alloc["checkpoint"]==468
            and original_alloc["original_post_four_parameter_32byte_source_malloc_BL_executed"]
            and original_alloc["original_post_four_parameter_host_malloc_import_substituted"]
            and original_alloc["original_post_four_parameter_next_call_not_executed"]
            and original_alloc["original_post_four_parameter_caller_unchanged_sp"]
            and original_alloc["original_post_four_parameter_all_four_registered_owner_nodes_unchanged"]
            and original_alloc["original_post_four_parameter_all_four_owner_metadata_unchanged"]
            and original_alloc["original_post_four_parameter_owner_vector_unchanged"]
            and original_alloc["original_post_four_parameter_source_four_result_pointers_unchanged"]
            and original_alloc["original_post_four_parameter_source_point_cost_loss_unchanged"]
            and original_alloc["original_post_four_parameter_source_input_pointers_unchanged"]
            and original_alloc["original_ceres_residual_registration_not_verified"]
            and original_alloc["original_ceres_optimizer_unexecuted"]
            and receipt["source_original_fourth_caller_completion_467_completed"]
            and receipt["source_original_fourth_tree_insert_466_completed"]
            and receipt["source_original_pair_buffer_unchanged"]
            and receipt["source_original_source_camera_unchanged"]
            and receipt["source_original_provider_owned_children_unchanged"]
            and "source_original_callback_execution_error" not in receipt)
    if residual_ctor_469:
        residual_ctor=receipt["source_original_residual_owner_ctor_469_probe"]
        receipt["source_original_residual_owner_ctor_469_completed"]=(
            residual_ctor is not None
            and residual_ctor["checkpoint"]==469
            and residual_ctor["original_residual_owner_source_ctor_BL_executed"]
            and residual_ctor["original_residual_owner_native_entry_executed"]
            and residual_ctor["original_residual_owner_original_32byte_allocation_reused"]
            and residual_ctor["original_residual_owner_source_cost_and_huber_loss_passed"]
            and residual_ctor["original_residual_owner_stop_reason"] in (
                "nested_call_boundary","constructor_return")
            and residual_ctor["original_residual_owner_all_four_ceres_map_nodes_unchanged"]
            and residual_ctor["original_residual_owner_all_four_80byte_parameter_owners_unchanged"]
            and residual_ctor["original_residual_owner_parameter_vector_unchanged"]
            and residual_ctor["original_residual_owner_original_result_array_unchanged"]
            and residual_ctor["original_residual_owner_input_point_cost_loss_unchanged"]
            and residual_ctor["original_ceres_residual_registration_not_verified"]
            and residual_ctor["original_ceres_optimizer_unexecuted"]
            and receipt["source_original_post_four_allocator_468_completed"]
            and receipt["source_original_fourth_caller_completion_467_completed"]
            and receipt["source_original_fourth_tree_insert_466_completed"]
            and receipt["source_original_pair_buffer_unchanged"]
            and receipt["source_original_source_camera_unchanged"]
            and receipt["source_original_provider_owned_children_unchanged"]
            and "source_original_callback_execution_error" not in receipt)
    if residual_array_470:
        residual_array=receipt["source_original_residual_parameter_array_470_probe"]
        receipt["source_original_residual_parameter_array_470_completed"]=(
            residual_array is not None
            and residual_array["checkpoint"]==470
            and residual_array["original_residual_parameter_array_source_32byte_allocator_BL_executed"]
            and residual_array["original_residual_parameter_array_host_allocator_substituted"]
            and residual_array["original_residual_parameter_array_native_return_observed"]
            and residual_array["original_residual_owner_cost_loss_first_two_words_preserved"]
            and residual_array["original_residual_owner_ctor_stop_reason"] in (
                "next_call","constructor_return","imported_memmove_boundary")
            and residual_array["original_residual_parameter_owners_and_tree_unchanged"]
            and residual_array["original_residual_owner_vector_and_result_unchanged"]
            and residual_array["original_residual_cost_loss_point_and_sources_unchanged"]
            and residual_array["original_ceres_residual_registration_not_verified"]
            and residual_array["original_ceres_optimizer_unexecuted"]
            and receipt["source_original_residual_owner_ctor_469_completed"]
            and receipt["source_original_post_four_allocator_468_completed"]
            and receipt["source_original_pair_buffer_unchanged"]
            and receipt["source_original_source_camera_unchanged"]
            and receipt["source_original_provider_owned_children_unchanged"]
            and "source_original_callback_execution_error" not in receipt)
    if memmove_return_471:
        return_copy=receipt["source_original_residual_memmove_return_471_probe"]
        receipt["source_original_residual_memmove_return_471_completed"]=(
            return_copy is not None
            and return_copy["checkpoint"]==471
            and return_copy["original_residual_native_tail_branch_executed"]
            and return_copy["original_residual_host_memmove_existing_override_executed_once"]
            and return_copy["original_residual_host_memmove_byte_count"]==32
            and return_copy["original_residual_native_constructor_return_reached"]
            and return_copy["original_residual_constructor_caller_return_pc"]=="0x1348e0"
            and return_copy["original_residual_parameter_array_all_four_source_owner_pointers_verified"]
            and return_copy["original_residual_object_cost_loss_and_array_metadata_unchanged"]
            and return_copy["original_residual_192byte_pimpl_four_nodes_owners_unchanged"]
            and return_copy["original_residual_56byte_owner_vector_unchanged"]
            and return_copy["original_residual_input_point_cost_loss_unchanged"]
            and return_copy["original_residual_source_result_array_unchanged"]
            and return_copy["original_residual_original_caller_not_executed"]
            and return_copy["original_residual_imported_bionic_unverified"]
            and return_copy["original_residual_registration_unexecuted"]
            and return_copy["original_ceres_optimizer_unexecuted"]
            and receipt["source_original_residual_parameter_array_470_completed"]
            and receipt["source_original_residual_owner_ctor_469_completed"]
            and receipt["source_original_pair_buffer_unchanged"]
            and receipt["source_original_source_camera_unchanged"]
            and receipt["source_original_provider_owned_children_unchanged"]
            and "source_original_callback_execution_error" not in receipt)
    if caller_frontier_472:
        frontier=receipt["source_original_residual_registration_caller_472_probe"]
        receipt["source_original_residual_registration_caller_472_completed"]=(
            frontier is not None
            and frontier["checkpoint"]==472
            and frontier["original_residual_first_caller_return_source_executed"]
            and frontier["original_residual_source_caller_entry_pc"]=="0x1348e0"
            and frontier["original_residual_source_caller_next_dependency_not_executed"]
            and frontier["original_residual_source_caller_stop_reason"] in (
                "next_call_not_executed","next_return_or_indirect_not_executed")
            and frontier["original_residual_source_four_parameter_tree_owners_unchanged"]
            and frontier["original_residual_source_four_parameter_vectors_unchanged"]
            and frontier["original_residual_source_registered_owner_metadata_unchanged"]
            and frontier["original_residual_source_point_cost_loss_inputs_unchanged"]
            and frontier["original_residual_source_constructor_32byte_object_unchanged"]
            and frontier["original_residual_source_constructor_owner_copy_unchanged"]
            and frontier["original_ceres_full_residual_registration_not_verified"]
            and frontier["original_ceres_optimizer_unexecuted"]
            and receipt["source_original_residual_memmove_return_471_completed"]
            and receipt["source_original_residual_parameter_array_470_completed"]
            and receipt["source_original_pair_buffer_unchanged"]
            and receipt["source_original_source_camera_unchanged"]
            and receipt["source_original_provider_owned_children_unchanged"]
            and "source_original_callback_execution_error" not in receipt)
    if residual_storage_473:
        storage=receipt["source_original_residual_vector_storage_473_probe"]
        receipt["source_original_residual_vector_storage_473_completed"]=(
            storage is not None
            and storage["checkpoint"]==473
            and storage["original_residual_source_8byte_allocation_BL_executed"]
            and storage["original_residual_source_malloc_host_substituted"]
            and storage["original_residual_source_8byte_allocator_returned"]
            and storage["original_residual_source_next_dependency_not_executed"]
            and storage["original_residual_source_next_dependency_stop_reason"] in (
                "next_native_dependency_unexecuted","next_external_branch_unexecuted")
            and storage["original_residual_source_pimpl_four_registered_parameter_owners_unchanged"]
            and storage["original_residual_source_four_parameter_vector_unchanged"]
            and storage["original_residual_source_cost_loss_point_inputs_unchanged"]
            and storage["original_residual_source_constructor_owner_and_copy_unchanged"]
            and storage["original_ceres_all_residuals_registered_unverified"]
            and storage["original_ceres_optimizer_unexecuted"]
            and receipt["source_original_residual_registration_caller_472_completed"]
            and receipt["source_original_residual_memmove_return_471_completed"]
            and receipt["source_original_pair_buffer_unchanged"]
            and receipt["source_original_source_camera_unchanged"]
            and receipt["source_original_provider_owned_children_unchanged"]
            and "source_original_callback_execution_error" not in receipt)
    if residual_node_alloc_474:
        node_alloc=receipt["source_original_residual_node_allocation_474_probe"]
        receipt["source_original_residual_node_allocation_474_completed"]=(
            node_alloc is not None
            and node_alloc["checkpoint"]==474
            and node_alloc["original_residual_source_48byte_allocation_BL_executed"]
            and node_alloc["original_residual_source_48byte_host_malloc_substituted"]
            and node_alloc["original_residual_source_48byte_allocator_returned"]
            and node_alloc["original_residual_source_next_dependency_not_executed"]
            and node_alloc["original_residual_source_next_dependency_reason"] in (
                "next_source_call_or_return_unexecuted",
                "next_source_external_branch_unexecuted")
            and node_alloc["original_residual_source_first_vector_append_retained"]
            and node_alloc["original_residual_source_auxiliary_residual_vector_unchanged"]
            and node_alloc["original_residual_source_four_parameter_owners_unchanged"]
            and node_alloc["original_residual_source_four_parameter_tree_nodes_unchanged"]
            and node_alloc["original_residual_source_four_pointer_arrays_unchanged"]
            and node_alloc["original_residual_source_first_constructed_owner_unchanged"]
            and node_alloc["original_residual_source_point_cost_huber_loss_unchanged"]
            and node_alloc["original_ceres_all_residuals_registered_unverified"]
            and node_alloc["original_ceres_optimizer_unexecuted"]
            and receipt["source_original_residual_vector_storage_473_completed"]
            and receipt["source_original_residual_registration_caller_472_completed"]
            and receipt["source_original_pair_buffer_unchanged"]
            and receipt["source_original_source_camera_unchanged"]
            and receipt["source_original_provider_owned_children_unchanged"]
            and "source_original_callback_execution_error" not in receipt)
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
