"""Checkpoint439: explicitly labeled host-libm bridge for original postgraph.

Use the pinned ELF's relocation table to identify the exact symbol. Calls
only original ARM64 through Unicorn except for this IMPORTED libm function.
This is a test-controlled host approximation, NOT Android Bionic float parity.
"""
import math
import struct
from elftools.elf.elffile import ELFFile
from unicorn.arm64_const import UC_ARM64_REG_D0, UC_ARM64_REG_D1

PLT_PC=0x3fbcb0
PINNED_ELF_SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
UNARY={
    "acos":math.acos, "asin":math.asin,"atan":math.atan,
    "cos":math.cos,"sin":math.sin,"tan":math.tan,
    "exp":math.exp,"log":math.log,"log10":math.log10,
    "sqrt":math.sqrt,"fabs":math.fabs,"floor":math.floor,
    "ceil":math.ceil,
}
BINARY={"pow":math.pow,"atan2":math.atan2,"hypot":math.hypot}

def imported_symbol(path):
    import hashlib
    raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=PINNED_ELF_SHA:
        raise ValueError("original ELF hash mismatch")
    with path.open("rb") as handle:
        elf=ELFFile(handle)
        plt=elf.get_section_by_name(".plt")
        rela=elf.get_section_by_name(".rela.plt")
        if plt is None or rela is None:
            raise ValueError("original ELF missing PLT relocations")
        offset=PLT_PC-int(plt["sh_addr"])-0x20
        if offset<0 or offset%16:
            raise ValueError("source imported function has unexpected PLT ABI")
        index=offset//16
        if not 0<=index<rela.num_relocations():
            raise ValueError("original ELF PLT index outside relocation table")
        rel=rela.get_relocation(index)
        name=elf.get_section(int(rela["sh_link"])).get_symbol(
            rel["r_info_sym"]).name
        if name not in UNARY and name not in BINARY:
            raise ValueError("unsupported pinned source libm import: "+name)
        return name

def dbl(bits):
    return struct.unpack("<d",struct.pack("<Q",bits&0xffffffffffffffff))[0]

def bits(value):
    return struct.unpack("<Q",struct.pack("<d",float(value)))[0]

def install_host_approximation(vm, receipt):
    """Install a shim for precisely one dynamic import; no other callbacks."""
    import_path=vm.ns["ELF_PATH"]
    name=imported_symbol(import_path)
    if PLT_PC in vm.overrides:
        raise ValueError("import already overridden; refusing stacked host shims")
    calls=[]
    def substitute(v):
        uc=v.uc
        a_bits=uc.reg_read(UC_ARM64_REG_D0)
        a=dbl(a_bits)
        args=[a]
        raw_args=[a_bits]
        if name in BINARY:
            b_bits=uc.reg_read(UC_ARM64_REG_D1)
            args.append(dbl(b_bits))
            raw_args.append(b_bits)
        try:
            val=(BINARY[name](*args) if name in BINARY else UNARY[name](a))
        except OverflowError:
            val=float("inf") if name not in ("pow",) or a>=0 else float("nan")
        except ValueError:
            val=float("nan")
        result=bits(val)
        if len(calls)>=64:
            raise RuntimeError("host math invocation count limit")
        calls.append({
            "symbol":name,"import_pc":hex(PLT_PC),
            "abi":"AAPCS64 scalar double in D0/D1; double result D0",
            "argument_f64_u64":raw_args,"result_f64_u64":result,
            "host_math_not_bit_exact_bionic":True,
        })
        uc.reg_write(UC_ARM64_REG_D0,result)
        v.ret()
    vm.overrides[PLT_PC]=substitute
    receipt.update({
        "source_original_import_symbol_verified_from_pinned_elf":name,
        "source_original_imported_postgraph_libm_not_host_supplied":False,
        "source_original_postgraph_test_controlled_host_math":True,
        "source_original_bionic_libm_parity_proven":False,
        "source_original_import_calls":calls,
    })
    return name
