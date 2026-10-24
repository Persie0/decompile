from pathlib import Path
exec(open(Path(__file__).with_name('trace.py')).read().split(" for off in range")[0])
for start,end in [(0x31a680,0x31a7c0),(0x3440a0,0x344180),(0x331118,0x331250),(0x331344,0x331368)]:
 print('\nREGION',hex(start),hex(end))
 for x in md.disasm(data[start-base:end-base],start): print(f'{x.address:08x}: {x.mnemonic:8s} {x.op_str}')
