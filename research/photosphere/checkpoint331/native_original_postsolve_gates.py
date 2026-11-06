#!/usr/bin/env python3
"""Checkpoint331: execute original ARM64 GlobalFocalLength post-solve gates.

Original GCam8.8.225 liblightcycle.so instructions 0x129620..0x12975c
execute unmodified in Unicorn, stopping at the native rejection-cleanup
entry 0x1299ac or the normal quaternion-writeback entry 0x12975c.

The earlier Ceres solve and external camera/rosette vtable methods
are NOT executed. Test-only vtable methods return controlled dimensions
and scalar values. At an accepted zero-count branch, original
0x12999c..0x1299a8 copies the f64 center into f32 and sets w21=1
before reaching the shared cleanup entry. The genuine success-bit
return at 0x1299d4 is NOT executed.

The source corpus distinguishes early rejection, accepted zero-count,
and passage to quaternion writeback (NOT end-to-end solver success).
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm64_const import (
    UC_ARM64_REG_SP, UC_ARM64_REG_X0, UC_ARM64_REG_X19,
    UC_ARM64_REG_X21, UC_ARM64_REG_S0,
)

EXPECTED_SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ENTRY=0x129620
REJECTION_OR_ZERO_COUNT_STOP=0x1299ac
READY_WRITEBACK_STOP=0x12975c
STACK=0x250800
OPTIONS=0x241000
ROSETTE=0x242000
ROSETTE_VTABLE=0x243000
CAMERA=0x244000
CAMERA_VTABLE=0x245000
NESTED=0x246000
NESTED_VTABLE=0x247000
STUB_ROSETTE_INDEXED=0x230100
STUB_DIM_WIDTH=0x230200
STUB_DIM_HEIGHT=0x230300
STUB_NESTED=0x230400
STUB_FOCAL_SETTER=0x230500
STUB_MODEL_SCALAR=0x230600
STUB_NESTED_DTOR=0x230700
RET=bytes.fromhex("c0035fd6")

# (name, termination_enum, options+0x34, focal, center_xy, width_height,
#  native_rosette_count, model_scalar_f32, expected_boundary)
CASES=[
    ("converged_nonzero_count",0,1,600.,(320.,240.),(640,480),2,72.5,"ready"),
    ("converged_zero_count",0,1,600.,(320.,240.),(640,480),0,72.5,"zero_count"),
    ("failed_termination",2,1,600.,(320.,240.),(640,480),1,72.5,"rejected"),
    ("failed_even_when_no_convergence_allowed",2,0,600.,(320.,240.),(640,480),2,72.5,"rejected"),
    ("no_convergence_rejected_without_flag",1,0,600.,(320.,240.),(640,480),2,72.5,"rejected"),
    ("no_convergence_allowed",1,1,600.,(320.,240.),(640,480),1,72.5,"ready"),
    ("nonconvergence_flag_nonzero",1,2,600.,(320.,240.),(640,480),1,72.5,"ready"),
    ("unknown_termination_continues",3,0,600.,(320.,240.),(640,480),1,72.5,"ready"),
    ("negative_termination_continues",0xffffffff,0,600.,(320.,240.),(640,480),1,72.5,"ready"),
    ("zero_focal_rejected",0,1,0.,(320.,240.),(640,480),1,72.5,"rejected"),
    ("negative_focal_rejected",0,1,-1.,(320.,240.),(640,480),1,72.5,"rejected"),
    ("center_x_negative_rejected",0,1,600.,(-0.01,240.),(640,480),1,72.5,"rejected"),
    ("center_x_equal_width_rejected",0,1,600.,(640.,240.),(640,480),1,72.5,"rejected"),
    ("center_y_negative_rejected",0,1,600.,(320.,-0.01),(640,480),1,72.5,"rejected"),
    ("center_y_equal_height_rejected",0,1,600.,(320.,480.),(640,480),1,72.5,"rejected"),
    ("zero_center_accepted",0,1,600.,(0.,0.),(640,480),1,72.5,"ready"),
    ("near_upper_center_accepted",0,1,600.,(639.999,479.999),(640,480),1,72.5,"ready"),
    ("scalar_below_ten_rejected",0,1,600.,(320.,240.),(640,480),1,9.5,"rejected"),
    ("scalar_equal_ten_allowed",0,1,600.,(320.,240.),(640,480),1,10.,"ready"),
    ("scalar_equal_150_allowed",0,1,600.,(320.,240.),(640,480),1,150.,"ready"),
    ("scalar_above_150_rejected",0,1,600.,(320.,240.),(640,480),1,150.01,"rejected"),
    ("zero_count_skips_model_scalar",0,1,600.,(320.,240.),(640,480),0,3.,"zero_count"),
    ("negative_count_takes_zero_count_branch",0,1,600.,(320.,240.),(640,480),-1,3.,"zero_count"),
    ("invalid_center_rejects_before_zero_count",0,1,600.,(640.,240.),(640,480),0,3.,"rejected"),
]

def run_case(binary,case):
    name,term,flag,focal,center,dims,count,angle,boundary=case
    vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
    vm.mem_map(0x129000,0x1000)
    vm.mem_write(0x129000,binary[0x129000:0x12a000])
    vm.mem_map(0x230000,0x1000)
    vm.mem_map(0x240000,0x10000)
    vm.mem_map(0x250000,0x3000)
    for addr in [STUB_ROSETTE_INDEXED,STUB_DIM_WIDTH,STUB_DIM_HEIGHT,
                 STUB_NESTED,STUB_FOCAL_SETTER,STUB_MODEL_SCALAR,STUB_NESTED_DTOR]:
        vm.mem_write(addr,RET)
    vm.mem_write(ROSETTE,struct.pack("<Q",ROSETTE_VTABLE))
    vm.mem_write(ROSETTE_VTABLE+0x20,struct.pack("<Q",STUB_ROSETTE_INDEXED))
    vm.mem_write(CAMERA,struct.pack("<Q",CAMERA_VTABLE))
    vm.mem_write(CAMERA_VTABLE+0x18,struct.pack("<Q",STUB_DIM_WIDTH))
    vm.mem_write(CAMERA_VTABLE+0x20,struct.pack("<Q",STUB_DIM_HEIGHT))
    vm.mem_write(CAMERA_VTABLE+0x10,struct.pack("<Q",STUB_NESTED))
    vm.mem_write(NESTED,struct.pack("<Q",NESTED_VTABLE))
    vm.mem_write(NESTED_VTABLE+0x58,struct.pack("<Q",STUB_FOCAL_SETTER))
    vm.mem_write(NESTED_VTABLE+0x40,struct.pack("<Q",STUB_MODEL_SCALAR))
    vm.mem_write(NESTED_VTABLE+0x08,struct.pack("<Q",STUB_NESTED_DTOR))
    vm.mem_write(OPTIONS+0x34,bytes([flag]))
    vm.mem_write(STACK+0x4e8,struct.pack("<Q",OPTIONS))
    vm.mem_write(STACK+0xb4,struct.pack("<I",term))
    vm.mem_write(STACK+0x4a8,struct.pack("<d",focal))
    vm.mem_write(STACK+0x4b0,struct.pack("<dd",*center))
    vm.mem_write(STACK+0x20,struct.pack("<Q",ROSETTE))
    vm.mem_write(STACK+0x18,struct.pack("<q",count))
    vm.reg_write(UC_ARM64_REG_SP,STACK)
    # 0x12999c success zero-count case uses existing d0,d1
    # from original center validation (fmoves before count check).
    calls=[]
    pcs=[]
    details={}
    def hook(u,pc,size,userdata):
        pcs.append(pc)
        if pc in (REJECTION_OR_ZERO_COUNT_STOP,READY_WRITEBACK_STOP):
            details.update({"stop_pc":hex(pc),
                            "w21":u.reg_read(UC_ARM64_REG_X21)&0xffffffff,
                            "stack_center_f32_words":[
                                struct.unpack("<I",bytes(u.mem_read(STACK+0x98+i*4,4)))[0]
                                for i in range(2)]})
            u.emu_stop()
            return
        if pc==STUB_ROSETTE_INDEXED:
            calls.append("rosette_indexed_camera")
            u.reg_write(UC_ARM64_REG_X0,CAMERA)
        elif pc==STUB_DIM_WIDTH:
            calls.append("dimension_width")
            u.reg_write(UC_ARM64_REG_X0,dims[0])
        elif pc==STUB_DIM_HEIGHT:
            calls.append("dimension_height")
            u.reg_write(UC_ARM64_REG_X0,dims[1])
        elif pc==STUB_NESTED:
            calls.append("nested_camera")
            u.reg_write(UC_ARM64_REG_X0,NESTED)
        elif pc==STUB_FOCAL_SETTER:
            calls.append("temporary_focal_set")
        elif pc==STUB_MODEL_SCALAR:
            calls.append("model_scalar")
            u.reg_write(UC_ARM64_REG_S0,struct.unpack("<I",struct.pack("<f",angle))[0])
        elif pc==STUB_NESTED_DTOR:
            calls.append("nested_camera_cleanup")
    vm.hook_add(UC_HOOK_CODE,hook)
    vm.emu_start(ENTRY,READY_WRITEBACK_STOP+4,timeout=1000000,count=500)
    assert details, (name,[hex(p) for p in pcs[-20:]])
    if boundary=="ready":
        assert details["stop_pc"]==hex(READY_WRITEBACK_STOP),(name,details,calls)
        assert calls[-3:]==["temporary_focal_set","model_scalar","nested_camera_cleanup"],(name,calls)
    elif boundary=="zero_count":
        assert details["stop_pc"]==hex(REJECTION_OR_ZERO_COUNT_STOP) and details["w21"]==1,(name,details,calls)
        expected_center_words=[struct.unpack("<I",struct.pack("<f",v))[0] for v in center]
        assert details["stack_center_f32_words"]==expected_center_words,(name,details,expected_center_words)
        assert "model_scalar" not in calls,(name,calls)
    else:
        assert details["stop_pc"]==hex(REJECTION_OR_ZERO_COUNT_STOP) and details["w21"]==0,(name,details,calls)
    if term==1 and not flag or term==2:
        assert "rosette_indexed_camera" not in calls,(name,calls)
    assert vm.reg_read(UC_ARM64_REG_SP)==STACK,(name,"SP was changed")
    return {
        "name":name,"termination_type_u32":term,"allow_no_convergence_byte":flag,
        "focal_f64":focal,"center_f64":list(center),
        "width_height_i32":list(dims),"indexed_model_count_i64":count,
        "native_model_scalar_f32":angle,
        "original_branch":boundary,"original_stop_pc":details["stop_pc"],
        "original_w21_at_stop":details["w21"],
        "original_center_f32_words_at_stop":details["stack_center_f32_words"],
        "stubbed_vtable_calls":calls,
        "original_executed_instruction_count":len(pcs),
    }


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("elf",type=Path)
    ap.add_argument("--output",type=Path,default=Path("checkpoint331-original-postsolve.json"))
    args=ap.parse_args()
    raw=args.elf.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==EXPECTED_SHA
    decoder=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    pins={
        0x129620:("ldr","x9, [sp, #0x4e8]"),
        0x129628:("ldr","w8, [sp, #0xb4]"),
        0x12962c:("ldrb","w9, [x9, #0x34]"),
        0x129638:("b.eq","#0x1299ac"),
        0x129640:("b.eq","#0x1299ac"),
        0x129648:("fcmp","d0, #0.0"),
        0x12964c:("b.ls","#0x1299ac"),
        0x1296a8:("b.ge","#0x1299ac"),
        0x1296b0:("b.mi","#0x1299ac"),
        0x1296bc:("b.mi","#0x1299ac"),
        0x1296c8:("b.ge","#0x1299ac"),
        0x1296d4:("b.lt","#0x12999c"),
        0x129748:("b.mi","#0x1299ac"),
        0x129758:("b.gt","#0x1299ac"),
        0x1299a4:("stp","s0, s1, [sp, #0x98]"),
        0x1299a8:("mov","w21, #1"),
    }
    for pc,expected in pins.items():
        found=list(decoder.disasm(raw[pc:pc+4],pc))
        assert len(found)==1 and (found[0].mnemonic,found[0].op_str)==expected,(hex(pc),expected,found)
    rows=[run_case(raw,c) for c in CASES]
    for r in rows:print("CHECKPOINT331_CASE_PASS",r["name"],r["original_branch"],r["original_stop_pc"],r["original_executed_instruction_count"])
    report={
        "checkpoint":331,"elf_sha256":EXPECTED_SHA,"opcode_pins":len(pins),
        "source_executed_postsolve_gates":True,
        "source_executed_ceres_solve":False,
        "source_executed_real_camera_virtual_methods":False,
        "source_executed_quaternion_writeback":False,
        "source_executed_full_original_solver":False,
        "source_executed_device_pipeline":False,
        "synthetic_camera_virtual_methods":True,"case_count":len(rows),
        "cases":rows,
    }
    args.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print("CHECKPOINT331_ORIGINAL_POSTSOLVE_PASS",len(rows),len(pins))


if __name__=="__main__":main()
