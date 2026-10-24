#!/usr/bin/env python3
"""Record original constructor fields and the serial/parallel dispatch boundary."""
from pathlib import Path
import json
import struct
import sys
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/'research/photosphere/checkpoint211'))
from native_worker_probe import VM, SHA
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM

if __name__ == '__main__':
    observations = []
    for args in [(1, 4, 0, 2), (10, 4, 0, 0)]:
        vm = VM()
        obj = vm.call(0x31f140, *args)
        value = lambda off: struct.unpack('<i', vm.uc.mem_read(obj+off, 4))[0]
        observed = dict(threads=value(0x200), levels=value(0xc), contrast=value(0x10), wrap=vm.uc.mem_read(obj+0xb, 1)[0])
        assert observed == dict(threads=args[0], levels=args[1], wrap=args[2], contrast=args[3])
        observations.append(dict(arguments=list(args), observed=observed))
    md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    ranges = [(0x31f140, 0x28), (0x31f194, 0xc), (0x31f250, 4), (0x3234b4, 0x38), (0x33ec44, 0x58)]
    instructions = [dict(address=f'0x{i.address:x}', mnemonic=i.mnemonic, operands=i.op_str) for address, length in ranges for i in md.disasm(vm.uc.mem_read(address, length), address)]
    data = dict(elf_sha256=SHA, constructor='0x31f140', argument_order=['thread_count', 'levels', 'wrap', 'contrast'], observations=observations, instructions=instructions, correction='Checkpoint215 passed 10 as thread_count. Its pthread/futex failure was a ten-thread harness request; the native serial path is selected with thread_count <= 1. The composed worker probe uses exactly 1, with no synchronization replacements.')
    Path(__file__).with_name('native-thread-contract.json').write_text(json.dumps(data, indent=2)+'\n')
    print(json.dumps(dict(constructor_cases=len(observations), instructions=len(instructions), observations=observations)))
