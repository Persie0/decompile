from pathlib import Path
exec(open(Path(__file__).with_name('trace.py')).read().split(" for off in range")[0])
for start,end in [(0x3440ec,0x344400),(0x31a7c0,0x31a860)]:
 print('\nREGION',hex(start),hex(end))
 for x in md.disasm(data[start-base:end-base],start): print(f'{x.address:08x}: {x.mnemonic:8s} {x.op_str}')
