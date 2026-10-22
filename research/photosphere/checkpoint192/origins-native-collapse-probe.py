#!/usr/bin/env python3
"""Run complete native builder and collapse with signed even base origins.

This imports source text from the pinned earlier probes, modifies only their
origin argument plumbing, and removes the generated combined script afterward.
"""
from pathlib import Path
import hashlib
import json
import struct

HERE = Path(__file__).resolve().parent
COLLAPSE = HERE.parent / "checkpoint189" / "native_collapse_probe.py"
BUILDER = HERE.parent / "checkpoint188" / "native_builder_probe.py"
ELF = HERE.parents[1] / "native" / "liblightcycle.so"
EXPECTED_SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"


def load_runner():
    assert hashlib.sha256(ELF.read_bytes()).hexdigest() == EXPECTED_SHA
    source = BUILDER.read_text()
    source = source.replace("import hashlib, json, struct", "import hashlib, json, struct, random")
    assert source.count("import hashlib, json, struct, random") == 1
    # Apply the existing bounded collapse instrumentation from checkpoint189.
    collapse_source = COLLAPSE.read_text()
    # Extract the literal source.replace calls by executing the probe's setup
    # with runpy disabled is unnecessary; these are the established patches.
    patches = [
        ("call_log=[]; pc_log=[]; insn_log=[]; tail_log=[]; bad=[]; milestones=[]; joins=[]",
         "call_log=[]; pc_log=[]; insn_log=[]; tail_log=[]; bad=[]; milestones=[]; joins=[]; collapse_log=[]; phase_result_log=[]; active_upsample={}; reducer_calls=[]"),
        ("    def hook(emu,addr,size,user):\n        nonlocal image_cursor",
         "    def image_snapshot(emu,wrap):\n        v=view_desc(emu,wrap)\n        if 'data' in v and v.get('w',0)*max(v.get('stride',0),0)<=65536:\n            v['bytes']=bytes(emu.mem_read(int(v['data'],16),max(v.get('stride',0),0)*v.get('h',0))).hex()\n        return v\n    def hook(emu,addr,size,user):\n        nonlocal image_cursor, active_upsample"),
    ]
    # Remaining instrumentation transformations copied as exact source edits.
    patches += [
        ("        if len(insn_log)<200: insn_log.append(hex(addr))",
         "        if len(insn_log)<200: insn_log.append(hex(addr))\n        if addr in (0x3a3a8c,0x3a3d48,0x3a3b48,0x3a4740):\n            reducer_calls.append({'pc':hex(addr),'lr':hex(emu.reg_read(UC_ARM64_REG_X30)),'x0':hex(emu.reg_read(UC_ARM64_REG_X0)),'x1':hex(emu.reg_read(UC_ARM64_REG_X1)),'x2':hex(emu.reg_read(UC_ARM64_REG_X2)),'x3':hex(emu.reg_read(UC_ARM64_REG_X3)),'x4':hex(emu.reg_read(UC_ARM64_REG_X4)),'x5':hex(emu.reg_read(UC_ARM64_REG_X5)),'x0_view':view_desc(emu,emu.reg_read(UC_ARM64_REG_X0)),'x1_view':view_desc(emu,emu.reg_read(UC_ARM64_REG_X1))})\n        if addr == 0x32bf50:\n            active_upsample={'destination_wrapper':emu.reg_read(UC_ARM64_REG_X2),'return_pc':emu.reg_read(UC_ARM64_REG_X30)}\n        if addr in (0x32b348,0x32bf50,0x32b438,0x32cb18,0x32cc34,0x325c40):\n            collapse_log.append({'pc':hex(addr),'lr':hex(emu.reg_read(UC_ARM64_REG_X30)),'x0':hex(emu.reg_read(UC_ARM64_REG_X0)),'x1':hex(emu.reg_read(UC_ARM64_REG_X1)),'x2':hex(emu.reg_read(UC_ARM64_REG_X2)),'x3':hex(emu.reg_read(UC_ARM64_REG_X3)),'x4':hex(emu.reg_read(UC_ARM64_REG_X4)),'x5':hex(emu.reg_read(UC_ARM64_REG_X5)),'x2_view':view_desc(emu,emu.reg_read(UC_ARM64_REG_X2)) if addr==0x32cc34 else None,'x1_image':image_snapshot(emu,emu.reg_read(UC_ARM64_REG_X1)) if addr==0x32bf50 else None,'x2_image':image_snapshot(emu,emu.reg_read(UC_ARM64_REG_X2)) if addr==0x32bf50 else None})\n        if addr in (0x32b3b4,0x32cbac):\n            phase_result_log.append({'pc':hex(addr),'view':image_snapshot(emu,emu.reg_read(UC_ARM64_REG_SP)+8),'destination':image_snapshot(emu,active_upsample['destination_wrapper'])})\n        if addr == 0x32b42c:\n            call_log.append({'kind':'collapse_destructor_stub','callsite':'0x32b42c'})\n            emu.reg_write(UC_ARM64_REG_PC, 0x32b430); return\n        if addr == 0x32cc28:\n            call_log.append({'kind':'collapse_destructor_stub','callsite':'0x32cc28'})\n            emu.reg_write(UC_ARM64_REG_PC, 0x32cc2c); return"),
        ("    direct=None\n    if error is None:", "    direct=None\n    if error is None:"),
        ("'component_direct':direct,'scaffolding_calls':call_log",
         "'component_direct':direct,'collapse_runs':collapse_runs,'reducer_calls':reducer_calls,'scaffolding_calls':call_log"),
    ]
    for old, new in patches:
        assert source.count(old) == 1, old[:80]
        source = source.replace(old, new)
    # The legacy direct component probe reuses unrelated zero-origin wrappers;
    # skip it because this checkpoint measures complete owner/collapse joins.
    source = source.replace("    direct=None\n    if error is None:", "    direct=None\n    if False:")
    source = source.replace("def run(w=9,h=7,levels=3,mode=0):", "def run(w=9,h=7,levels=3,mode=0,origin=(0,0)):")
    source = source.replace("def run(w=9,h=7,levels=3,mode=0,origin=(0,0)):",
                            "def run(w=9,h=7,levels=3,mode=0,origin=(0,0),source_kind='ramp',source_stride=None,seed=0):")
    old_source = """    # Source plane with a unique nonconstant byte ramp and padded rows.
    src_stride=w+5; src=bytearray([0xee]*(src_stride*h)); pixels=[]
    for y in range(h):
        row=[]
        for x in range(w):
            v=(x*37+y*59+13)&255; row.append(v); src[y*src_stride+x]=v
        pixels.append(row)
"""
    new_source = """    # Configurable deterministic source patterns for independent holdouts.
    src_stride=(w+5) if source_stride is None else source_stride
    if src_stride < w: raise ValueError('source stride must be at least width')
    src=bytearray([0xee]*(src_stride*h)); pixels=[]
    rng=random.Random(seed)
    for y in range(h):
        row=[]
        for x in range(w):
            if source_kind == 'ramp': v=(x*37+y*59+13)&255
            elif source_kind == 'zero': v=0
            elif source_kind == 'all255': v=255
            elif source_kind == 'checker': v=255 if (x+y)&1 else 0
            elif source_kind == 'impulse': v=255 if (x,y)==(w//2,h//2) else 0
            elif source_kind == 'random': v=rng.randrange(256)
            else: raise ValueError('unknown source pattern '+source_kind)
            row.append(v); src[y*src_stride+x]=v
        pixels.append(row)
"""
    assert source.count(old_source) == 1
    source = source.replace(old_source, new_source)
    assert source.count("opts=ARENA+0x100; uc.mem_write(opts,bytes(8))") == 1
    source = source.replace("opts=ARENA+0x100; uc.mem_write(opts,bytes(8))",
                            "opts=ARENA+0x100; uc.mem_write(opts,struct.pack('<ii',*origin))")
    source = source.replace("if ptr and st==8:", "if ptr and st==8 and off in (0x10,0x28):")
    collapse_block = """    collapse_runs=[]
    base_plane_before=plane(base_desc) if base_desc else None
    if error is None:
        entry=0x32b348 if mode==0 else 0x32cb18
        uc.reg_write(UC_ARM64_REG_SP,STACK+0xf000); uc.reg_write(UC_ARM64_REG_X30,RET); uc.reg_write(UC_ARM64_REG_X0,OWNER); uc.reg_write(UC_ARM64_REG_X1,1)
        try:
            uc.emu_start(entry,RET,count=500_000)
            bview=base_plane_before
            if bview is None: raise RuntimeError('base descriptor was not readable before collapse')
            bview_after={k:bview[k] for k in ('w','h','stride','data')}
            bview_after['bytes']=bytes(uc.mem_read(int(bview['data'],16),bview['stride']*bview['h'])).hex()
            collapse_runs.append({'mode':'normal' if mode==0 else 'special','entry':hex(entry),'return_pc':hex(uc.reg_read(UC_ARM64_REG_PC)),'error':None,'trace':collapse_log.copy(),'phase_results':phase_result_log.copy(),'owner_snapshot':bytes(uc.mem_read(OWNER,0x90)).hex(),'base_plane_after':bview_after})
        except Exception as e:
            collapse_runs.append({'mode':'normal' if mode==0 else 'special','entry':hex(entry),'error':f'{type(e).__name__}: {e}','pc':hex(uc.reg_read(UC_ARM64_REG_PC)),'lr':hex(uc.reg_read(UC_ARM64_REG_X30)),'trace':collapse_log.copy()})
"""
    old = "    base_obj=u64(OWNER+8); base_desc=u64(base_obj+8) if base_obj else 0\n    return {'source':"
    assert source.count(old) == 1
    safe_extract = "    base_obj=u64(OWNER+8)\n    try: base_desc=u64(base_obj+8) if base_obj else 0\n    except Exception: base_desc=0\n"
    source = source.replace(old, safe_extract + collapse_block + "    return {'source':")
    source = source.replace("'component_direct':direct,'collapse_runs':collapse_runs,'reducer_calls':reducer_calls,'scaffolding_calls':call_log", "'component_direct':direct,'collapse_runs':collapse_runs,'reducer_calls':reducer_calls,'base_plane_before':base_plane_before,'scaffolding_calls':call_log")
    source = source.replace("'base_descriptor':plane(base_desc)", "'base_descriptor':(collapse_runs[0].get('base_plane_after') if collapse_runs and collapse_runs[0].get('base_plane_after') else base_plane_before),'input_pixels':pixels,'source_stride':src_stride,'source_kind':source_kind,'seed':seed")
    ns = {"__file__": str(BUILDER), "__name__": "native_origin_collapse_probe"}
    exec(compile(source, str(BUILDER), "exec"), ns)
    return ns["run"]


def main():
    run = load_runner()
    cases = []
    for w, h, n in [(9, 7, 3), (18, 17, 3), (33, 34, 4)]:
        for origin in [(0, 0), (2, 0), (0, 2), (2, 2), (4, 6), (-2, 0), (0, -2), (-2, -2)]:
            for mode in (0, 1):
                result = run(w, h, n, mode, origin)
                collapse = result["collapse_runs"][0]
                cases.append({"size": [w, h], "levels": n, "origin": list(origin),
                              "mode": mode, "builder_error": result["error"],
                              "bad_memory": result["bad_memory"],
                              "builder_joins": result["joins"],
                              "reducer_calls": result["reducer_calls"],
                              "collapse": {"return_pc": collapse.get("return_pc"),
                                           "error": collapse.get("error"),
                                           "trace": collapse.get("trace"),
                                           "phase_results": collapse.get("phase_results")},
                              "vectors": result["vectors"],
                              "base_plane_before": result["base_plane_before"],
                              "base_plane_after": result["base_descriptor"]})
    report = {"elf_sha256": EXPECTED_SHA, "builder_entry": "0x3297ec",
              "collapse_entries": {"normal": "0x32b348", "special": "0x32cb18"},
              "case_count": len(cases), "cases": cases}
    out = HERE / "origins-native-collapse-cases.json"
    out.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"case_count": len(cases), "output": out.name,
                      "all_builder_returned": all(c["builder_error"] is None for c in cases),
                      "all_collapse_returned": all(c["collapse"]["return_pc"] == "0x70000000" for c in cases)}, indent=2))


if __name__ == "__main__":
    main()
