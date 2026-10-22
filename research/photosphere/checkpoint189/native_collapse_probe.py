#!/usr/bin/env python3
"""Bounded native source-pyramid collapse probe using the checkpoint188 builder."""
from pathlib import Path
import runpy

base = Path(__file__).resolve().parents[1] / "checkpoint188" / "native_builder_probe.py"
source = base.read_text()
source = source.replace(
    "call_log=[]; pc_log=[]; insn_log=[]; tail_log=[]; bad=[]; milestones=[]; joins=[]",
    "call_log=[]; pc_log=[]; insn_log=[]; tail_log=[]; bad=[]; milestones=[]; joins=[]; collapse_log=[]; phase_result_log=[]; active_upsample={}",
)
source = source.replace(
    "    def hook(emu,addr,size,user):\n        nonlocal image_cursor",
    """    def image_snapshot(emu,wrap):
        v=view_desc(emu,wrap)
        if 'data' in v and v.get('w',0)*max(v.get('stride',0),0)<=65536:
            v['bytes']=bytes(emu.mem_read(int(v['data'],16),max(v.get('stride',0),0)*v.get('h',0))).hex()
        return v
    def hook(emu,addr,size,user):
        nonlocal image_cursor, active_upsample""",
)
source = source.replace(
    "        if len(insn_log)<200: insn_log.append(hex(addr))",
    """        if len(insn_log)<200: insn_log.append(hex(addr))
        if addr == 0x32bf50:
            active_upsample={'destination_wrapper':emu.reg_read(UC_ARM64_REG_X2),'return_pc':emu.reg_read(UC_ARM64_REG_X30)}
        if addr in (0x32b348,0x32bf50,0x32b438,0x32cb18,0x32cc34,0x325c40):
            collapse_log.append({'pc':hex(addr),'lr':hex(emu.reg_read(UC_ARM64_REG_X30)),'x0':hex(emu.reg_read(UC_ARM64_REG_X0)),'x1':hex(emu.reg_read(UC_ARM64_REG_X1)),'x2':hex(emu.reg_read(UC_ARM64_REG_X2)),'x3':hex(emu.reg_read(UC_ARM64_REG_X3)),'x4':hex(emu.reg_read(UC_ARM64_REG_X4)),'x5':hex(emu.reg_read(UC_ARM64_REG_X5)),'x2_view':view_desc(emu,emu.reg_read(UC_ARM64_REG_X2)) if addr==0x32cc34 else None,'x1_image':image_snapshot(emu,emu.reg_read(UC_ARM64_REG_X1)) if addr==0x32bf50 else None,'x2_image':image_snapshot(emu,emu.reg_read(UC_ARM64_REG_X2)) if addr==0x32bf50 else None})
        if addr in (0x32b3b4,0x32cbac):
            phase_result_log.append({'pc':hex(addr),'view':image_snapshot(emu,emu.reg_read(UC_ARM64_REG_SP)+8),'destination':image_snapshot(emu,active_upsample['destination_wrapper'])})
        if addr == 0x32b42c:
            call_log.append({'kind':'collapse_destructor_stub','callsite':'0x32b42c'})
            emu.reg_write(UC_ARM64_REG_PC, 0x32b430); return
        if addr == 0x32cc28:
            call_log.append({'kind':'collapse_destructor_stub','callsite':'0x32cc28'})
            emu.reg_write(UC_ARM64_REG_PC, 0x32cc2c); return""",
)
source = source.replace(
    "    direct=None\n    if error is None:",
    """    collapse_runs=[]
    if error is None:
        entry=0x32b348 if mode==0 else 0x32cb18
        uc.reg_write(UC_ARM64_REG_SP,STACK+0xf000); uc.reg_write(UC_ARM64_REG_X30,RET); uc.reg_write(UC_ARM64_REG_X0,OWNER); uc.reg_write(UC_ARM64_REG_X1,1)
        try:
            uc.emu_start(entry,RET,count=500_000)
            collapse_runs.append({'mode':'normal' if mode==0 else 'special','entry':hex(entry),'return_pc':hex(uc.reg_read(UC_ARM64_REG_PC)),'error':None,'trace':collapse_log.copy(),'phase_results':phase_result_log.copy(),'owner_snapshot':bytes(uc.mem_read(OWNER,0x90)).hex()})
        except Exception as e:
            collapse_runs.append({'mode':'normal' if mode==0 else 'special','entry':hex(entry),'error':f'{type(e).__name__}: {e}','pc':hex(uc.reg_read(UC_ARM64_REG_PC)),'lr':hex(uc.reg_read(UC_ARM64_REG_X30)),'trace':collapse_log.copy()})
    direct=None
    if error is None:""",
)
source = source.replace(
    "'component_direct':direct,'scaffolding_calls':call_log",
    "'component_direct':direct,'collapse_runs':collapse_runs,'scaffolding_calls':call_log",
)
source = source.replace(
    "if __name__=='__main__': print(json.dumps(run(),indent=2))",
    "if __name__=='__main__': print(json.dumps([run(w,h,n,mode=m) for w,h,n in ((5,4,2),(9,7,3),(17,16,4),(33,34,4)) for m in (0,1)],indent=2))",
)
out = Path(__file__).with_name("_native_collapse_probe_generated.py")
out.write_text(source)
try:
    runpy.run_path(str(out), run_name="__main__")
finally:
    out.unlink(missing_ok=True)
