ELF: research/native/liblightcycle.so
Machine: EM_AARCH64
Type: ET_DYN
Address mode: raw ELF VA

## global_flow_solver VA=0xffc30 size=0x600
000ffc30: sub sp, sp, #0x90
000ffc34: str d8, [sp, #0x20]
000ffc38: stp x29, x30, [sp, #0x30]
000ffc3c: stp x28, x27, [sp, #0x40]
000ffc40: stp x26, x25, [sp, #0x50]
000ffc44: stp x24, x23, [sp, #0x60]
000ffc48: stp x22, x21, [sp, #0x70]
000ffc4c: stp x20, x19, [sp, #0x80]
000ffc50: ldr x8, [x0]
000ffc54: stp x3, x4, [sp]
000ffc58: cbz x8, #0xffeec
000ffc5c: ldp x25, x21, [x2]
000ffc60: mov x19, x5
000ffc64: mov x20, x0
000ffc68: ldr x8, [x5, #8]
000ffc6c: mov x23, x1
000ffc70: ldr x24, [x2, #0x10]
000ffc74: cmp x8, x21
000ffc78: b.ne #0xffc88
000ffc7c: ldr x8, [x19, #0x10]
000ffc80: cmp x8, x24
000ffc84: b.eq #0xffcc0
000ffc88: cbz x21, #0xffca8
000ffc8c: cbz x24, #0xffca8
000ffc90: mov x8, #0x7fffffffffffffff
000ffc94: sdiv x8, x8, x24
000ffc98: cmp x8, x21
000ffc9c: b.ge #0xffca8
000ffca0: mov x0, #-1
000ffca4: bl #0x3f19f4
000ffca8: mul x1, x24, x21
000ffcac: mov x0, x19
000ffcb0: mov x2, x21
000ffcb4: mov x3, x24
000ffcb8: bl #0xf5f00
000ffcbc: ldp x21, x24, [x19, #8]
000ffcc0: mul x9, x21, x24
000ffcc4: add x8, x9, #3
000ffcc8: cmp x9, #0
000ffccc: csel x10, x8, x9, lt
000ffcd0: ldr x8, [x19]
000ffcd4: and x10, x10, #0xfffffffffffffffc
000ffcd8: cmp x9, #4
000ffcdc: b.lt #0xffd00
000ffce0: mov x11, xzr
000ffce4: mov x12, x8
000ffce8: mov x13, x25
000ffcec: ldr q0, [x13], #0x10
000ffcf0: add x11, x11, #4
000ffcf4: cmp x11, x10
000ffcf8: str q0, [x12], #0x10
000ffcfc: b.lt #0xffcec
000ffd00: subs x11, x9, x10
000ffd04: b.le #0xffd90
000ffd08: cmp x11, #8
000ffd0c: b.lo #0xffd70
000ffd10: lsl x13, x10, #2
000ffd14: lsl x12, x9, #2
000ffd18: add x14, x8, x13
000ffd1c: add x15, x25, x12
000ffd20: cmp x14, x15
000ffd24: b.hs #0xffd38
000ffd28: add x12, x8, x12
000ffd2c: add x14, x25, x13
000ffd30: cmp x14, x12
000ffd34: b.lo #0xffd70
000ffd38: and x12, x11, #0xfffffffffffffff8
000ffd3c: add x14, x13, #0x10
000ffd40: add x10, x10, x12
000ffd44: add x13, x8, x14
000ffd48: add x14, x25, x14
000ffd4c: mov x15, x12
000ffd50: ldp q0, q1, [x14, #-0x10]
000ffd54: subs x15, x15, #8
000ffd58: add x14, x14, #0x20
000ffd5c: stp q0, q1, [x13, #-0x10]
000ffd60: add x13, x13, #0x20
000ffd64: b.ne #0xffd50
000ffd68: cmp x11, x12
000ffd6c: b.eq #0xffd90
000ffd70: lsl x11, x10, #2
000ffd74: sub x9, x9, x10
000ffd78: add x10, x25, x11
000ffd7c: add x8, x8, x11
000ffd80: ldr s0, [x10], #4
000ffd84: subs x9, x9, #1
000ffd88: str s0, [x8], #4
000ffd8c: b.ne #0xffd80
000ffd90: ldr w8, [x20, #0xc]
000ffd94: cmp w8, #1
000ffd98: b.lt #0xffeb4
000ffd9c: mov w22, wzr
000ffda0: add x24, x20, #0x18
000ffda4: add x25, x20, #0x60
000ffda8: add x26, x20, #0x30
000ffdac: add x27, x20, #0xc0
000ffdb0: add x28, x20, #0xd8
000ffdb4: add x29, x20, #0xf0
000ffdb8: add x21, x20, #0x108
000ffdbc: b #0xffdd0
000ffdc0: ldr w8, [x20, #0xc]
000ffdc4: add w22, w22, #1
000ffdc8: cmp w22, w8
000ffdcc: b.ge #0xffeb8
000ffdd0: ldr x0, [x20]
000ffdd4: mov x1, x19
000ffdd8: mov x2, x23
000ffddc: mov x3, x24
000ffde0: ldr x8, [x0]
000ffde4: ldr x8, [x8, #0x10]
000ffde8: blr x8
000ffdec: ldp x1, x3, [sp]
000ffdf0: mov x0, x20
000ffdf4: mov x2, x24
000ffdf8: mov x4, x23
000ffdfc: mov x5, x25
000ffe00: mov x6, x26
000ffe04: bl #0xffab0
000ffe08: tbz w0, #0, #0xffec4
000ffe0c: ldr x0, [x20]
000ffe10: mov x1, x25
000ffe14: mov x2, x26
000ffe18: mov x3, x27
000ffe1c: mov x4, x28
000ffe20: ldr x8, [x0]
000ffe24: ldr x8, [x8, #0x18]
000ffe28: blr x8
000ffe2c: mov x0, x20
000ffe30: mov x1, x27
000ffe34: mov x2, x28
000ffe38: mov x3, x29
000ffe3c: bl #0xfff14
000ffe40: ldr x0, [x20]
000ffe44: mov x1, x29
000ffe48: mov x2, x21
000ffe4c: ldr x8, [x0]
000ffe50: ldr x8, [x8, #0x20]
000ffe54: blr x8
000ffe58: add x1, sp, #0x10
000ffe5c: add x2, sp, #0x28
000ffe60: mov x0, x19
000ffe64: mov x3, xzr
000ffe68: stp x21, x19, [sp, #0x10]
000ffe6c: bl #0xfdf50
000ffe70: ldr x0, [x20]
000ffe74: mov x1, x29
000ffe78: ldr x8, [x0]
000ffe7c: ldr x8, [x8, #0x28]
000ffe80: blr x8
000ffe84: ldr x0, [x20]
000ffe88: fmov s8, s0
000ffe8c: ldr x8, [x0]
000ffe90: ldr x8, [x8, #0x30]
000ffe94: blr x8
000ffe98: fcmp s8, s0
000ffe9c: b.pl #0xffdc0
000ffea0: ldr w8, [x20, #0x10]
000ffea4: cmp w22, w8
000ffea8: b.le #0xffdc0
000ffeac: ldr w8, [x20, #0xc]
000ffeb0: b #0xffeb8
000ffeb4: mov w22, wzr
000ffeb8: cmp w22, w8
000ffebc: cset w0, lt
000ffec0: b #0xffec8
000ffec4: mov w0, wzr
000ffec8: ldp x20, x19, [sp, #0x80]
000ffecc: ldp x22, x21, [sp, #0x70]
000ffed0: ldp x24, x23, [sp, #0x60]
000ffed4: ldp x26, x25, [sp, #0x50]
000ffed8: ldp x28, x27, [sp, #0x40]
000ffedc: ldp x29, x30, [sp, #0x30]
000ffee0: ldr d8, [sp, #0x20]
000ffee4: add sp, sp, #0x90
000ffee8: ret
000ffeec: adrp x1, #0x5f000
000ffef0: adrp x3, #0x52000
000ffef4: add x1, x1, #0xd81
000ffef8: add x3, x3, #0xc83
000ffefc: add x0, sp, #0x10
000fff00: mov w2, #0x7b
000fff04: mov w4, #0x18
000fff08: bl #0x3b7378
000fff0c: add x0, sp, #0x10
000fff10: bl #0x3b73e0
000fff14: sub sp, sp, #0xa0
000fff18: str x30, [sp, #0x70]
000fff1c: stp x22, x21, [sp, #0x80]
000fff20: stp x20, x19, [sp, #0x90]
000fff24: ldr x8, [x2, #8]
000fff28: ldr x9, [x1, #8]
000fff2c: cmp x9, x8
000fff30: b.ne #0x100040
000fff34: mov x19, x3
000fff38: mov x20, x2
000fff3c: ldr w8, [x0, #8]
000fff40: cbz w8, #0xfff6c
000fff44: cmp w8, #1
000fff48: b.ne #0x100100
000fff4c: stp x1, x1, [sp, #0x20]
000fff50: add x2, sp, #0x78
000fff54: stp x1, x20, [sp, #0x30]
000fff58: add x1, sp, #0x20
000fff5c: mov x0, x19
000fff60: mov x3, xzr
000fff64: bl #0x1092cc
000fff68: b #0x100014
000fff6c: add x0, sp, #0x20
000fff70: bl #0x10012c
000fff74: ldr x21, [sp, #0x30]
000fff78: ldr x8, [x19, #8]
000fff7c: ldr x22, [x20, #0x10]
000fff80: cmp x8, x21
000fff84: b.ne #0xfff94
000fff88: ldr x8, [x19, #0x10]
000fff8c: cmp x8, x22
000fff90: b.eq #0xfffc8
000fff94: cbz x21, #0xfffb4
000fff98: cbz x22, #0xfffb4
000fff9c: mov x8, #0x7fffffffffffffff
000fffa0: sdiv x8, x8, x22
000fffa4: cmp x8, x21
000fffa8: b.ge #0xfffb4
000fffac: mov x0, #-1
000fffb0: bl #0x3f19f4
000fffb4: mul x1, x22, x21
000fffb8: mov x0, x19
000fffbc: mov x2, x21
000fffc0: mov x3, x22
000fffc4: bl #0xf5f00
000fffc8: add x0, sp, #0x20
000fffcc: mov x1, x20
000fffd0: mov x2, x19
000fffd4: bl #0x106280
000fffd8: ldr x8, [sp, #0x48]
000fffdc: cbz x8, #0xfffec
000fffe0: ldurb w9, [x8, #-1]
000fffe4: sub x0, x8, x9
000fffe8: bl #0x3fbbf0
000fffec: ldr x8, [sp, #0x38]
000ffff0: cbz x8, #0x100000
000ffff4: ldurb w9, [x8, #-1]
000ffff8: sub x0, x8, x9
000ffffc: bl #0x3fbbf0
00100000: ldr x8, [sp, #0x20]
00100004: cbz x8, #0x100014
00100008: ldurb w9, [x8, #-1]
0010000c: sub x0, x8, x9
00100010: bl #0x3fbbf0
00100014: ldr x0, [x19, #8]
00100018: cmp x0, #3
0010001c: b.ne #0x100080
00100020: ldr x0, [x19, #0x10]
00100024: cmp x0, #1
00100028: b.ne #0x1000b4
0010002c: ldp x20, x19, [sp, #0x90]
00100030: ldp x22, x21, [sp, #0x80]
00100034: ldr x30, [sp, #0x70]
00100038: add sp, sp, #0xa0
0010003c: ret
00100040: adrp x2, #0x50000
00100044: mov x0, x9
00100048: add x2, x2, #0x8e2
0010004c: mov x1, x8
00100050: bl #0x3b57fc
00100054: mov x1, x0
00100058: add x0, sp, #0x60
0010005c: bl #0xf27d8
00100060: ldp x3, x4, [sp, #0x60]
00100064: adrp x1, #0x5f000
00100068: add x0, sp, #0x20
0010006c: add x1, x1, #0xd81
00100070: mov w2, #0xa3
00100074: bl #0x3b7378
00100078: add x0, sp, #0x20
0010007c: bl #0x3b73e0
00100080: adrp x2, #0x54000
00100084: mov w1, #3
00100088: add x2, x2, #0x201
0010008c: bl #0x3b57fc
00100090: mov x1, x0
00100094: add x0, sp, #0x10
00100098: bl #0xf27d8
0010009c: ldp x3, x4, [sp, #0x10]
001000a0: adrp x1, #0x5f000
001000a4: add x0, sp, #0x20
001000a8: add x1, x1, #0xd81
001000ac: mov w2, #0xb1
001000b0: b #0x1000e4
001000b4: adrp x2, #0x5f000
001000b8: mov w1, #1
001000bc: add x2, x2, #0xdc0
001000c0: bl #0x3b57fc
001000c4: mov x1, x0
001000c8: mov x0, sp
001000cc: bl #0xf27d8
001000d0: ldp x3, x4, [sp]
001000d4: adrp x1, #0x5f000
001000d8: add x0, sp, #0x20
001000dc: add x1, x1, #0xd81
001000e0: mov w2, #0xb2
001000e4: bl #0x3b7378
001000e8: adrp x1, #0x5f000
001000ec: add x0, sp, #0x20
001000f0: add x1, x1, #0x1f3
001000f4: bl #0xed9c8
001000f8: add x0, sp, #0x20
001000fc: bl #0x3b73e0
00100100: adrp x1, #0x5f000
00100104: add x0, sp, #0x20
00100108: add x1, x1, #0xd81
0010010c: mov w2, #0xaf
00100110: bl #0x3b7370
00100114: adrp x1, #0x5c000
00100118: add x0, sp, #0x20
0010011c: add x1, x1, #0xa6f
00100120: bl #0xed9c8
00100124: add x0, sp, #0x20
00100128: bl #0x3b73e0
0010012c: stp x30, x23, [sp, #-0x30]!
00100130: stp x22, x21, [sp, #0x10]
00100134: stp x20, x19, [sp, #0x20]
00100138: ldp x21, x22, [x1, #8]
0010013c: mov x19, x1
00100140: mov x20, x0
00100144: stp xzr, xzr, [x0]
00100148: str xzr, [x0, #0x10]
0010014c: cbz x21, #0x10016c
00100150: cbz x22, #0x10016c
00100154: mov x8, #0x7fffffffffffffff
00100158: sdiv x8, x8, x22
0010015c: cmp x8, x21
00100160: b.ge #0x10016c
00100164: mov x0, #-1
00100168: bl #0x3f19f4
0010016c: mul x1, x22, x21
00100170: mov x0, x20
00100174: mov x2, x21
00100178: mov x3, x22
0010017c: bl #0xf5f00
00100180: ldp x8, x9, [x19, #8]
00100184: mov x21, x20
00100188: stp xzr, xzr, [x21, #0x18]!
0010018c: cmp x9, x8
00100190: csel x22, x9, x8, lt
00100194: cbz x22, #0x1001f4
00100198: cmp x22, #1
0010019c: b.lt #0x1001ec
001001a0: lsr x8, x22, #0x3e
001001a4: cbz x8, #0x1001b0
001001a8: mov x0, #-1
001001ac: bl #0x3f19f4
001001b0: lsl x23, x22, #2
001001b4: add x0, x23, #0x10
001001b8: bl #0x3fbc00
001001bc: cbz x0, #0x1001e0
001001c0: mov w8, #0x10f
001001c4: mov w9, #0x10
001001c8: and x8, x0, x8
001001cc: sub x9, x9, x8
001001d0: and x8, x9, #0x1f
001001d4: add x8, x0, x8
001001d8: sturb w9, [x8, #-1]
001001dc: b #0x1001f0
001001e0: cbz x23, #0x1001ec
001001e4: mov x0, #-1
001001e8: bl #0x3f19f4
001001ec: mov x8, xzr
001001f0: str x8, [x21]
001001f4: mov x23, x20
001001f8: ldr x21, [x19, #0x10]
001001fc: str xzr, [x23, #0x28]!
00100200: stur x22, [x23, #-8]
00100204: str xzr, [x23, #8]
00100208: cbz x21, #0x100268
0010020c: cmp x21, #1
00100210: b.lt #0x100260
00100214: lsr x8, x21, #0x3e
00100218: cbz x8, #0x100224
0010021c: mov x0, #-1
00100220: bl #0x3f19f4
00100224: lsl x22, x21, #2
00100228: add x0, x22, #0x10
0010022c: bl #0x3fbc00

## sample_and_compact VA=0xffab0 size=0x220
000ffab0: str x30, [sp, #-0x50]!
000ffab4: stp x26, x25, [sp, #0x10]
000ffab8: stp x24, x23, [sp, #0x20]
000ffabc: stp x22, x21, [sp, #0x30]
000ffac0: stp x20, x19, [sp, #0x40]
000ffac4: add x25, x0, #0xa8
000ffac8: add x21, x0, #0x48
000ffacc: mov x19, x6
000ffad0: mov x24, x5
000ffad4: mov x20, x4
000ffad8: add x6, sp, #0xc
000ffadc: mov x4, x25
000ffae0: mov x5, x21
000ffae4: mov x26, x2
000ffae8: bl #0xff7dc
000ffaec: ldr w22, [sp, #0xc]
000ffaf0: cmp w22, #1
000ffaf4: b.lt #0xffc10
000ffaf8: add x1, x22, x22, lsl #1
000ffafc: mov x0, x24
000ffb00: mov w2, #3
000ffb04: mov x3, x22
000ffb08: bl #0xf5f00
000ffb0c: mov x23, x24
000ffb10: ldp x8, x9, [x23, #0x18]!
000ffb14: sub x9, x9, x8
000ffb18: asr x9, x9, #3
000ffb1c: cmp x9, x22
000ffb20: b.hs #0xffb34
000ffb24: sub x1, x22, x9
000ffb28: mov x0, x23
000ffb2c: bl #0xf51c4
000ffb30: b #0xffb40
000ffb34: b.ls #0xffb40
000ffb38: add x8, x8, x22, lsl #3
000ffb3c: str x8, [x24, #0x20]
000ffb40: ldp x8, x9, [x19]
000ffb44: sub x9, x9, x8
000ffb48: asr x9, x9, #2
000ffb4c: cmp x9, x22
000ffb50: b.hs #0xffb64
000ffb54: sub x1, x22, x9
000ffb58: mov x0, x19
000ffb5c: bl #0xff6bc
000ffb60: b #0xffb70
000ffb64: b.ls #0xffb70
000ffb68: add x8, x8, x22, lsl #2
000ffb6c: str x8, [x19, #8]
000ffb70: ldp x9, x8, [x26]
000ffb74: sub x12, x8, x9
000ffb78: lsr x8, x12, #3
000ffb7c: cmp w8, #1
000ffb80: b.lt #0xffc10
000ffb84: ldr x13, [x20]
000ffb88: mov x8, xzr
000ffb8c: mov w9, wzr
000ffb90: ldr x10, [x25]
000ffb94: ldr x11, [x24]
000ffb98: ubfx x12, x12, #3, #0x20
000ffb9c: add x13, x13, #4
000ffba0: b #0xffbb4
000ffba4: add x8, x8, #1
000ffba8: add x13, x13, #0xc
000ffbac: cmp x12, x8
000ffbb0: b.eq #0xffc10
000ffbb4: ldr x14, [x21]
000ffbb8: ldr w14, [x14, x8, lsl #2]
000ffbbc: cbz w14, #0xffba4
000ffbc0: ldr x14, [x20, #0x18]
000ffbc4: ldr x15, [x23]
000ffbc8: ldr x14, [x14, x8, lsl #3]
000ffbcc: str x14, [x15, w9, sxtw #3]
000ffbd0: lsl x14, x8, #2
000ffbd4: ldur s0, [x13, #-4]
000ffbd8: ldr x15, [x20, #0x30]
000ffbdc: str s0, [x11]
000ffbe0: ldr s0, [x13]
000ffbe4: str s0, [x11, #4]
000ffbe8: ldr s0, [x13, #4]
000ffbec: str s0, [x11, #8]
000ffbf0: add x11, x11, #0xc
000ffbf4: ldr s0, [x10, x14]
000ffbf8: ldr s1, [x15, x14]
000ffbfc: ldr x14, [x19]
000ffc00: fsub s0, s0, s1
000ffc04: str s0, [x14, w9, sxtw #2]
000ffc08: add w9, w9, #1
000ffc0c: b #0xffba4
000ffc10: cmp w22, #0
000ffc14: ldp x20, x19, [sp, #0x40]
000ffc18: cset w0, gt
000ffc1c: ldp x22, x21, [sp, #0x30]
000ffc20: ldp x24, x23, [sp, #0x20]
000ffc24: ldp x26, x25, [sp, #0x10]
000ffc28: ldr x30, [sp], #0x50
000ffc2c: ret
000ffc30: sub sp, sp, #0x90
000ffc34: str d8, [sp, #0x20]
000ffc38: stp x29, x30, [sp, #0x30]
000ffc3c: stp x28, x27, [sp, #0x40]
000ffc40: stp x26, x25, [sp, #0x50]
000ffc44: stp x24, x23, [sp, #0x60]
000ffc48: stp x22, x21, [sp, #0x70]
000ffc4c: stp x20, x19, [sp, #0x80]
000ffc50: ldr x8, [x0]
000ffc54: stp x3, x4, [sp]
000ffc58: cbz x8, #0xffeec
000ffc5c: ldp x25, x21, [x2]
000ffc60: mov x19, x5
000ffc64: mov x20, x0
000ffc68: ldr x8, [x5, #8]
000ffc6c: mov x23, x1
000ffc70: ldr x24, [x2, #0x10]
000ffc74: cmp x8, x21
000ffc78: b.ne #0xffc88
000ffc7c: ldr x8, [x19, #0x10]
000ffc80: cmp x8, x24
000ffc84: b.eq #0xffcc0
000ffc88: cbz x21, #0xffca8
000ffc8c: cbz x24, #0xffca8
000ffc90: mov x8, #0x7fffffffffffffff
000ffc94: sdiv x8, x8, x24
000ffc98: cmp x8, x21
000ffc9c: b.ge #0xffca8
000ffca0: mov x0, #-1
000ffca4: bl #0x3f19f4
000ffca8: mul x1, x24, x21
000ffcac: mov x0, x19
000ffcb0: mov x2, x21
000ffcb4: mov x3, x24
000ffcb8: bl #0xf5f00
000ffcbc: ldp x21, x24, [x19, #8]
000ffcc0: mul x9, x21, x24
000ffcc4: add x8, x9, #3
000ffcc8: cmp x9, #0
000ffccc: csel x10, x8, x9, lt

## CameraRotationModel.project VA=0xfd76c size=0x120
000fd76c: sub sp, sp, #0x80
000fd770: stp x30, x23, [sp, #0x50]
000fd774: stp x22, x21, [sp, #0x60]
000fd778: stp x20, x19, [sp, #0x70]
000fd77c: ldr x8, [x1, #8]
000fd780: cmp x8, #3
000fd784: b.ne #0xfd8dc
000fd788: mov x20, x0
000fd78c: ldr x0, [x1, #0x10]
000fd790: mov x22, x1
000fd794: cmp x0, #3
000fd798: b.ne #0xfd914
000fd79c: ldr x0, [x2, #8]
000fd7a0: mov x21, x2
000fd7a4: cmp x0, #3
000fd7a8: b.ne #0xfd960
000fd7ac: ldp x8, x10, [x3]
000fd7b0: mov x19, x3
000fd7b4: ldr x9, [x21, #0x10]
000fd7b8: sub x10, x10, x8
000fd7bc: asr x10, x10, #3
000fd7c0: subs x1, x9, x10
000fd7c4: b.ls #0xfd7d4
000fd7c8: mov x0, x19
000fd7cc: bl #0xf51c4
000fd7d0: b #0xfd7e0
000fd7d4: b.hs #0xfd7e0
000fd7d8: add x8, x8, x9, lsl #3
000fd7dc: str x8, [x19, #8]
000fd7e0: add x23, x20, #8
000fd7e4: add x1, sp, #0x38
000fd7e8: add x2, sp, #0x48
000fd7ec: mov x0, x23
000fd7f0: mov x3, xzr
000fd7f4: stp x22, x21, [sp, #0x38]
000fd7f8: bl #0xfdf50
000fd7fc: ldr x8, [x20, #0x18]
000fd800: cmp w8, #1
000fd804: b.lt #0xfd8c8
000fd808: ldr x9, [x23]
000fd80c: and x8, x8, #0xffffffff
000fd810: ldr x10, [x19]
000fd814: cmp x8, #4
000fd818: b.ls #0xfd838
000fd81c: mov w11, #0xc
000fd820: madd x11, x8, x11, x9
000fd824: cmp x10, x11
000fd828: b.hs #0xfd840
000fd82c: add x11, x10, x8, lsl #3
000fd830: cmp x9, x11
000fd834: b.hs #0xfd840
000fd838: mov x11, xzr
000fd83c: b #0xfd890
000fd840: and x11, x8, #3
000fd844: tst x8, #3
000fd848: mov w12, #4
000fd84c: mov x14, x10
000fd850: csel x11, x12, x11, eq
000fd854: mov w12, #0xc
000fd858: sub x11, x8, x11
000fd85c: mov x13, x11
000fd860: madd x12, x11, x12, x9
000fd864: add x9, x9, #8
000fd868: sub x15, x9, #8
000fd86c: subs x13, x13, #4
000fd870: ld3 {v0.4s, v1.4s, v2.4s}, [x15]
000fd874: ld3 {v3.4s, v4.4s, v5.4s}, [x9], #48
000fd878: fneg v3.4s, v3.4s
000fd87c: fdiv v3.4s, v0.4s, v3.4s
000fd880: fdiv v4.4s, v1.4s, v2.4s
000fd884: st2 {v3.4s, v4.4s}, [x14], #32
000fd888: b.ne #0xfd868

## CameraRotationModel.solve_rows VA=0xfdcc0 size=0x120
000fdcc0: sub sp, sp, #0x90
000fdcc4: str x30, [sp, #0x40]
000fdcc8: stp x26, x25, [sp, #0x50]
000fdccc: stp x24, x23, [sp, #0x60]
000fdcd0: stp x22, x21, [sp, #0x70]
000fdcd4: stp x20, x19, [sp, #0x80]
000fdcd8: ldr x0, [x1, #8]
000fdcdc: cmp x0, #3
000fdce0: b.ne #0xfde44
000fdce4: ldp x9, x8, [x2]
000fdce8: mov x19, x1
000fdcec: mov x21, x2
000fdcf0: ldr x25, [x1, #0x10]
000fdcf4: sub x8, x8, x9
000fdcf8: and x24, x25, #0xffffffff
000fdcfc: lsr x9, x8, #2
000fdd00: cmp w9, w25
000fdd04: b.ne #0xfde78
000fdd08: ldp x9, x8, [x19, #0x18]
000fdd0c: sub x8, x8, x9
000fdd10: lsr x9, x8, #3
000fdd14: cmp w9, w25
000fdd18: b.ne #0xfdeb0
000fdd1c: ldr x8, [x3, #8]
000fdd20: mov x20, x4
000fdd24: mov x22, x3
000fdd28: lsl x26, x24, #0x20
000fdd2c: sxtw x23, w24
000fdd30: cmp x8, x23
000fdd34: b.ne #0xfdd44
000fdd38: ldr x8, [x22, #0x10]
000fdd3c: cmp x8, #3
000fdd40: b.eq #0xfdd58
000fdd44: add x1, x23, x23, lsl #1
000fdd48: mov x0, x22
000fdd4c: mov x2, x23
000fdd50: mov w3, #3
000fdd54: bl #0xf5f00
000fdd58: mov x8, #0x100000000
000fdd5c: cmp x26, x8
000fdd60: b.ne #0xfdd70
000fdd64: ldr x8, [x20, #8]
000fdd68: cmp x8, #1
000fdd6c: b.eq #0xfdd84
000fdd70: mov x0, x20
000fdd74: mov x1, x23
000fdd78: mov x2, x23
000fdd7c: mov w3, #1
000fdd80: bl #0xf5f00
000fdd84: cmp w25, #1
000fdd88: b.lt #0xfde28
000fdd8c: ldp x8, x9, [x22]
000fdd90: fmov s0, #-1.00000000
000fdd94: fmov s1, #1.00000000
000fdd98: ldr x13, [x19, #0x18]
000fdd9c: ldr x10, [x21]
000fdda0: ldr x12, [x20]
000fdda4: lsl x11, x9, #3
000fdda8: add x13, x13, #4
000fddac: ldr x14, [x19]
000fddb0: ldp s3, s2, [x14], #0xc
000fddb4: subs x24, x24, #1
000fddb8: ldp s5, s7, [x13, #-4]
000fddbc: add x13, x13, #8
000fddc0: fmul s4, s2, s2
000fddc4: fmul s6, s3, s3
000fddc8: fmul s16, s3, s5
000fddcc: fmul s17, s3, s7
000fddd0: fsub s4, s0, s4
000fddd4: fadd s6, s6, s1
000fddd8: fmul s16, s2, s16
000fdddc: fmul s18, s2, s17

## CameraRotationModel.update_rotation VA=0xfd9ac size=0x120
000fd9ac: sub sp, sp, #0x80
000fd9b0: str d12, [sp, #0x40]
000fd9b4: stp d11, d10, [sp, #0x48]
000fd9b8: stp d9, d8, [sp, #0x58]
000fd9bc: str x30, [sp, #0x68]
000fd9c0: stp x20, x19, [sp, #0x70]
000fd9c4: ldr x0, [x1, #8]
000fd9c8: cmp x0, #3
000fd9cc: b.ne #0xfdb80
000fd9d0: ldr x0, [x1, #0x10]
000fd9d4: mov x20, x1
000fd9d8: cmp x0, #1
000fd9dc: b.ne #0xfdbb4
000fd9e0: ldp x8, x9, [x2, #8]
000fd9e4: mov x19, x2
000fd9e8: cmp x8, #3
000fd9ec: b.ne #0xfd9f8
000fd9f0: cmp x9, #3
000fd9f4: b.eq #0xfda60
000fd9f8: mul x8, x9, x8
000fd9fc: cmp x8, #9
000fda00: b.eq #0xfda54
000fda04: ldr x8, [x19]
000fda08: cbz x8, #0xfda18
000fda0c: ldurb w9, [x8, #-1]
000fda10: sub x0, x8, x9
000fda14: bl #0x3fbbf0
000fda18: mov w0, #0x34
000fda1c: bl #0x3fbc00
000fda20: cbz x0, #0xfda44
000fda24: mov w8, #0x10f
000fda28: mov w9, #0x10
000fda2c: and x8, x0, x8
000fda30: sub x9, x9, x8
000fda34: and x8, x9, #0x1f
000fda38: add x8, x0, x8
000fda3c: sturb w9, [x8, #-1]
000fda40: b #0xfda50
000fda44: mov x0, #-1
000fda48: bl #0x3f19f4
000fda4c: mov x8, xzr
000fda50: str x8, [x19]
000fda54: mov w8, #3
000fda58: dup v0.2d, x8
000fda5c: stur q0, [x19, #8]
000fda60: ldr x8, [x20]
000fda64: movi d9, #0000000000000000
000fda68: add x0, sp, #0xc
000fda6c: add x1, sp, #8
000fda70: ldp s10, s11, [x8]
000fda74: ldr s12, [x8, #8]
000fda78: fmul s0, s10, s10
000fda7c: fmul s1, s11, s11
000fda80: fadd s0, s0, s9
000fda84: fadd s0, s0, s1
000fda88: fmul s1, s12, s12
000fda8c: fadd s0, s0, s1
000fda90: fsqrt s8, s0
000fda94: fmov s0, s8
000fda98: bl #0x3fbbc0
000fda9c: fcmp s8, #0.0
000fdaa0: fmov s0, #1.00000000
000fdaa4: b.ne #0xfdac8
000fdaa8: movi d1, #0000000000000000
000fdaac: movi d4, #0000000000000000
000fdab0: movi d3, #0000000000000000
000fdab4: movi d7, #0000000000000000
000fdab8: movi d6, #0000000000000000
000fdabc: fmov s5, #1.00000000
000fdac0: fmov s2, #1.00000000
000fdac4: b #0xfdb4c
000fdac8: fmov s1, #1.00000000

## CameraRotationModel.other_28 VA=0xfdbf0 size=0x100
000fdbf0: sub sp, sp, #0x40
000fdbf4: str x30, [sp, #0x30]
000fdbf8: ldr x0, [x1, #8]
000fdbfc: cmp x0, #3
000fdc00: b.ne #0xfdc40
000fdc04: ldr x0, [x1, #0x10]
000fdc08: cmp x0, #1
000fdc0c: b.ne #0xfdc74
000fdc10: ldr x8, [x1]
000fdc14: ldr x30, [sp, #0x30]
000fdc18: ldp s0, s1, [x8]
000fdc1c: ldr s2, [x8, #8]
000fdc20: fmul s0, s0, s0
000fdc24: fmul s1, s1, s1
000fdc28: fadd s0, s0, s1
000fdc2c: fmul s1, s2, s2
000fdc30: fadd s0, s0, s1
000fdc34: fsqrt s0, s0
000fdc38: add sp, sp, #0x40
000fdc3c: ret
000fdc40: adrp x2, #0x5d000
000fdc44: mov w1, #3
000fdc48: add x2, x2, #0x783
000fdc4c: bl #0x3b57fc
000fdc50: mov x1, x0
000fdc54: add x0, sp, #0x10
000fdc58: bl #0xf27d8
000fdc5c: ldp x3, x4, [sp, #0x10]
000fdc60: adrp x1, #0x52000
000fdc64: add x0, sp, #0x20
000fdc68: add x1, x1, #0xc41
000fdc6c: mov w2, #0x45
000fdc70: b #0xfdca4
000fdc74: adrp x2, #0x5d000
000fdc78: mov w1, #1
000fdc7c: add x2, x2, #0x79a
000fdc80: bl #0x3b57fc
000fdc84: mov x1, x0
000fdc88: mov x0, sp
000fdc8c: bl #0xf27d8
000fdc90: ldp x3, x4, [sp]
000fdc94: adrp x1, #0x52000
000fdc98: add x0, sp, #0x20
000fdc9c: add x1, x1, #0xc41
000fdca0: mov w2, #0x46
000fdca4: bl #0x3b7378
000fdca8: add x0, sp, #0x20
000fdcac: bl #0x3b73e0
000fdcb0: mov w8, #0x126f
000fdcb4: movk w8, #0x3a83, lsl #16
000fdcb8: fmov s0, w8
000fdcbc: ret
000fdcc0: sub sp, sp, #0x90
000fdcc4: str x30, [sp, #0x40]
000fdcc8: stp x26, x25, [sp, #0x50]
000fdccc: stp x24, x23, [sp, #0x60]
000fdcd0: stp x22, x21, [sp, #0x70]
000fdcd4: stp x20, x19, [sp, #0x80]
000fdcd8: ldr x0, [x1, #8]
000fdcdc: cmp x0, #3
000fdce0: b.ne #0xfde44
000fdce4: ldp x9, x8, [x2]
000fdce8: mov x19, x1
000fdcec: mov x21, x2

## CameraRotationModel.other_30 VA=0xfdcb0 size=0x100
000fdcb0: mov w8, #0x126f
000fdcb4: movk w8, #0x3a83, lsl #16
000fdcb8: fmov s0, w8
000fdcbc: ret
000fdcc0: sub sp, sp, #0x90
000fdcc4: str x30, [sp, #0x40]
000fdcc8: stp x26, x25, [sp, #0x50]
000fdccc: stp x24, x23, [sp, #0x60]
000fdcd0: stp x22, x21, [sp, #0x70]
000fdcd4: stp x20, x19, [sp, #0x80]
000fdcd8: ldr x0, [x1, #8]
000fdcdc: cmp x0, #3
000fdce0: b.ne #0xfde44
000fdce4: ldp x9, x8, [x2]
000fdce8: mov x19, x1
000fdcec: mov x21, x2
000fdcf0: ldr x25, [x1, #0x10]
000fdcf4: sub x8, x8, x9
000fdcf8: and x24, x25, #0xffffffff
000fdcfc: lsr x9, x8, #2
000fdd00: cmp w9, w25
000fdd04: b.ne #0xfde78
000fdd08: ldp x9, x8, [x19, #0x18]
000fdd0c: sub x8, x8, x9
000fdd10: lsr x9, x8, #3
000fdd14: cmp w9, w25
000fdd18: b.ne #0xfdeb0
000fdd1c: ldr x8, [x3, #8]
000fdd20: mov x20, x4
000fdd24: mov x22, x3
000fdd28: lsl x26, x24, #0x20
000fdd2c: sxtw x23, w24
000fdd30: cmp x8, x23
000fdd34: b.ne #0xfdd44
000fdd38: ldr x8, [x22, #0x10]
000fdd3c: cmp x8, #3
000fdd40: b.eq #0xfdd58
000fdd44: add x1, x23, x23, lsl #1
000fdd48: mov x0, x22
000fdd4c: mov x2, x23
000fdd50: mov w3, #3
000fdd54: bl #0xf5f00
000fdd58: mov x8, #0x100000000
000fdd5c: cmp x26, x8
000fdd60: b.ne #0xfdd70
000fdd64: ldr x8, [x20, #8]
000fdd68: cmp x8, #1
000fdd6c: b.eq #0xfdd84
000fdd70: mov x0, x20
000fdd74: mov x1, x23
000fdd78: mov x2, x23
000fdd7c: mov w3, #1
000fdd80: bl #0xf5f00
000fdd84: cmp w25, #1
000fdd88: b.lt #0xfde28
000fdd8c: ldp x8, x9, [x22]
000fdd90: fmov s0, #-1.00000000
000fdd94: fmov s1, #1.00000000
000fdd98: ldr x13, [x19, #0x18]
000fdd9c: ldr x10, [x21]
000fdda0: ldr x12, [x20]
000fdda4: lsl x11, x9, #3
000fdda8: add x13, x13, #4
000fddac: ldr x14, [x19]

## raw_f1c8 VA=0xff1c8 size=0x500
000ff1c8: sub sp, sp, #0x120
000ff1cc: stp d11, d10, [sp, #0xa0]
000ff1d0: stp d9, d8, [sp, #0xb0]
000ff1d4: stp x29, x30, [sp, #0xc0]
000ff1d8: stp x28, x27, [sp, #0xd0]
000ff1dc: stp x26, x25, [sp, #0xe0]
000ff1e0: stp x24, x23, [sp, #0xf0]
000ff1e4: stp x22, x21, [sp, #0x100]
000ff1e8: stp x20, x19, [sp, #0x110]
000ff1ec: ldr x9, [x1, #8]
000ff1f0: mov x24, x1
000ff1f4: ldr x8, [x2, #8]
000ff1f8: str x2, [sp, #0x40]
000ff1fc: ldrsw x12, [x9, #8]
000ff200: ldrsw x1, [x8, #8]
000ff204: cmp w12, w1
000ff208: b.ne #0xff5e0
000ff20c: ldr x10, [x3, #8]
000ff210: mov x27, x3
000ff214: ldrsw x1, [x10, #8]
000ff218: cmp w12, w1
000ff21c: b.ne #0xff614
000ff220: mov x25, x0
000ff224: ldrsw x0, [x9, #0xc]
000ff228: ldrsw x1, [x8, #0xc]
000ff22c: cmp w0, w1
000ff230: b.ne #0xff648
000ff234: ldrsw x1, [x10, #0xc]
000ff238: cmp w0, w1
000ff23c: b.ne #0xff678
000ff240: mov x11, x25
000ff244: fmov s8, s1
000ff248: mov x19, x6
000ff24c: mov x28, x5
000ff250: ldr x9, [x11, #8]!
000ff254: str x11, [sp, #0x48]
000ff258: ldr x11, [x11, #8]
000ff25c: cmp x11, x9
000ff260: b.eq #0xff26c
000ff264: mov x11, x9
000ff268: str x9, [x25, #0x10]
000ff26c: cmp w0, #3
000ff270: b.lt #0xff3e4
000ff274: fmul s9, s0, s8
000ff278: sub w22, w12, #1
000ff27c: sub w9, w0, #1
000ff280: mov w20, #1
000ff284: str w4, [sp, #0xc]
000ff288: stp x19, x28, [sp, #0x10]
000ff28c: stp x24, x12, [sp, #0x20]
000ff290: stp x27, x9, [sp, #0x30]
000ff294: cmp w12, #3
000ff298: b.lt #0xff3a4
000ff29c: ldr x9, [x8]
000ff2a0: scvtf s10, w20
000ff2a4: ldr x11, [x10]
000ff2a8: mov w24, #1
000ff2ac: ldrsw x10, [x10, #0x14]
000ff2b0: ldrsw x8, [x8, #0x14]
000ff2b4: nop
000ff2b8: madd x23, x20, x10, x11
000ff2bc: madd x21, x20, x8, x9
000ff2c0: b #0xff2e0
000ff2c4: add x9, x8, #8
000ff2c8: str s11, [x8]
000ff2cc: str s10, [x8, #4]
000ff2d0: str x9, [x25, #0x10]
000ff2d4: add x24, x24, #1
000ff2d8: cmp x22, x24
000ff2dc: b.eq #0xff3a4
000ff2e0: lsl x8, x24, #2
000ff2e4: ldr s0, [x21, x8]
000ff2e8: ldr s1, [x23, x8]
000ff2ec: fabs s0, s0
000ff2f0: fabs s1, s1
000ff2f4: fadd s0, s0, s1
000ff2f8: fcmp s0, s9
000ff2fc: b.le #0xff2d4
000ff300: ldp x8, x9, [x25, #0x10]
000ff304: scvtf s11, w24
000ff308: cmp x8, x9
000ff30c: b.ne #0xff2c4
000ff310: ldr x9, [sp, #0x48]
000ff314: ldr x28, [x9]
000ff318: sub x29, x8, x28
000ff31c: asr x27, x29, #3
000ff320: add x8, x27, #1
000ff324: lsr x9, x8, #0x3d
000ff328: cbnz x9, #0xff6b0
000ff32c: asr x9, x29, #2
000ff330: cmp x9, x8
000ff334: csel x8, x8, x9, lo
000ff338: mov x9, #0x7ffffffffffffff8
000ff33c: cmp x29, x9
000ff340: mov x9, #0x1fffffffffffffff
000ff344: csel x8, x8, x9, lo
000ff348: lsr x9, x8, #0x3d
000ff34c: cbnz x9, #0xff6b8
000ff350: lsl x19, x8, #3
000ff354: mov x0, x19
000ff358: bl #0x3f19f4
000ff35c: mov x26, x0
000ff360: add x27, x0, x27, lsl #3
000ff364: cmp x29, #1
000ff368: str s11, [x27]
000ff36c: str s10, [x27, #4]
000ff370: b.lt #0xff384
000ff374: mov x0, x26
000ff378: mov x1, x28
000ff37c: mov x2, x29
000ff380: bl #0x3fbb60
000ff384: add x8, x27, #8
000ff388: add x9, x26, x19
000ff38c: stp x26, x8, [x25, #8]
000ff390: str x9, [x25, #0x18]
000ff394: cbz x28, #0xff2d4
000ff398: mov x0, x28
000ff39c: bl #0x3f1a98
000ff3a0: b #0xff2d4
000ff3a4: ldr x8, [sp, #0x38]
000ff3a8: add x20, x20, #1
000ff3ac: cmp x20, x8
000ff3b0: b.eq #0xff3d0
000ff3b4: ldp x12, x9, [sp, #0x28]
000ff3b8: ldr x8, [sp, #0x40]
000ff3bc: ldr x8, [x8, #8]
000ff3c0: ldr x10, [x9, #8]
000ff3c4: cmp w12, #3
000ff3c8: b.ge #0xff29c
000ff3cc: b #0xff3a4
000ff3d0: ldp x9, x11, [x25, #8]
000ff3d4: ldp x28, x24, [sp, #0x18]
000ff3d8: ldr x27, [sp, #0x30]
000ff3dc: ldr x19, [sp, #0x10]
000ff3e0: ldr w4, [sp, #0xc]
000ff3e4: sub x8, x11, x9
000ff3e8: lsr x10, x8, #3
000ff3ec: cmp w10, w4
000ff3f0: b.le #0xff478
000ff3f4: cmp w10, #2
000ff3f8: b.lt #0xff450
000ff3fc: sub w8, w10, #1
000ff400: sub w10, w4, #1
000ff404: fmov s2, #0.50000000
000ff408: scvtf s0, w8
000ff40c: scvtf s1, w10
000ff410: mov w10, #1
000ff414: fdiv s0, s0, s1
000ff418: movi d1, #0000000000000000
000ff41c: fadd s1, s0, s1
000ff420: add x11, x10, #1
000ff424: fadd s3, s1, s2
000ff428: fcvtzs w12, s3
000ff42c: ldr x13, [x9, w12, sxtw #3]
000ff430: cmp w8, w12
000ff434: str x13, [x9, x10, lsl #3]
000ff438: mov x10, x11
000ff43c: b.gt #0xff41c
000ff440: ldp x9, x8, [x25, #8]
000ff444: and x10, x11, #0xffffffff
000ff448: sub x8, x8, x9
000ff44c: b #0xff454
000ff450: mov w10, #1
000ff454: asr x8, x8, #3
000ff458: subs x1, x10, x8
000ff45c: b.ls #0xff46c
000ff460: ldr x0, [sp, #0x48]
000ff464: bl #0xf51c4
000ff468: b #0xff478
000ff46c: b.hs #0xff478
000ff470: add x8, x9, x10, lsl #3
000ff474: str x8, [x25, #0x10]
000ff478: mov x0, x25
000ff47c: ldr x1, [sp, #0x48]
000ff480: mov x2, x28
000ff484: mov x3, x19
000ff488: bl #0xfefdc
000ff48c: mov x26, x19
000ff490: ldp x10, x9, [x25, #8]
000ff494: ldp x8, x11, [x26, #0x18]!
000ff498: sub x21, x9, x10
000ff49c: sbfx x23, x21, #3, #0x20
000ff4a0: lsr x22, x21, #3
000ff4a4: sub x9, x11, x8
000ff4a8: asr x9, x9, #3
000ff4ac: subs x1, x23, x9
000ff4b0: b.ls #0xff4c0
000ff4b4: mov x0, x26
000ff4b8: bl #0xf51c4
000ff4bc: b #0xff4cc
000ff4c0: b.hs #0xff4cc
000ff4c4: add x8, x8, x23, lsl #3
000ff4c8: str x8, [x19, #0x20]
000ff4cc: mov x9, x19
000ff4d0: ldp x20, x8, [x19, #0x30]!
000ff4d4: sub x8, x8, x20
000ff4d8: asr x8, x8, #2
000ff4dc: subs x1, x23, x8
000ff4e0: b.ls #0xff4f4
000ff4e4: mov x0, x19
000ff4e8: bl #0xff6bc
000ff4ec: ldr x20, [x19]
000ff4f0: b #0xff500
000ff4f4: b.hs #0xff500
000ff4f8: add x8, x20, x23, lsl #2
000ff4fc: str x8, [x9, #0x38]
000ff500: ldr x8, [x28]
000ff504: mov x0, x28
000ff508: ldr x9, [sp, #0x48]
000ff50c: ldr x19, [x26]
000ff510: ldr x8, [x8, #0x28]
000ff514: ldr x23, [x9]
000ff518: blr x8
000ff51c: cmp w22, #1
000ff520: b.lt #0xff5b8
000ff524: ldr x8, [sp, #0x40]
000ff528: ubfx x13, x21, #3, #0x20
000ff52c: ldr x11, [x27, #8]
000ff530: add x14, x23, #4
000ff534: ldr x16, [x24, #8]
000ff538: add x15, x19, #4
000ff53c: ldr x9, [x8, #8]
000ff540: ldr x10, [x11]
000ff544: ldrsw x11, [x11, #0x14]
000ff548: ldr x8, [x9]
000ff54c: ldrsw x9, [x9, #0x14]
000ff550: ldr x12, [x16]
000ff554: ldrsw x16, [x16, #0x14]
000ff558: ldp s3, s2, [x14, #-4]
000ff55c: add x14, x14, #8
000ff560: subs x13, x13, #1
000ff564: fcvtzs w17, s2
000ff568: fcvtzs w0, s3
000ff56c: sxtw x17, w17
000ff570: sbfiz x2, x0, #2, #0x20
000ff574: sxtw x0, w0
000ff578: madd x1, x9, x17, x8
000ff57c: ldr s2, [x1, x2]
000ff580: nop
000ff584: madd x1, x11, x17, x10
000ff588: madd x17, x16, x17, x12
000ff58c: fdiv s2, s2, s8
000ff590: fmul s2, s0, s2
000ff594: stur s2, [x15, #-4]
000ff598: ldr s2, [x1, x2]
000ff59c: fdiv s2, s2, s8
000ff5a0: fmul s2, s1, s2
000ff5a4: str s2, [x15], #8
000ff5a8: ldr b2, [x17, x0]
000ff5ac: ucvtf s2, s2
000ff5b0: str s2, [x20], #4
000ff5b4: b.ne #0xff558
000ff5b8: ldp x20, x19, [sp, #0x110]
000ff5bc: ldp x22, x21, [sp, #0x100]
000ff5c0: ldp x24, x23, [sp, #0xf0]
000ff5c4: ldp x26, x25, [sp, #0xe0]
000ff5c8: ldp x28, x27, [sp, #0xd0]
000ff5cc: ldp x29, x30, [sp, #0xc0]
000ff5d0: ldp d9, d8, [sp, #0xb0]
000ff5d4: ldp d11, d10, [sp, #0xa0]
000ff5d8: add sp, sp, #0x120
000ff5dc: ret
000ff5e0: adrp x2, #0x4f000
000ff5e4: mov x0, x12
000ff5e8: add x2, x2, #0x2be
000ff5ec: bl #0x3b57fc
000ff5f0: mov x1, x0
000ff5f4: add x0, sp, #0x80
000ff5f8: bl #0xf27d8
000ff5fc: ldp x3, x4, [sp, #0x80]
000ff600: adrp x1, #0x4a000
000ff604: add x0, sp, #0x90
000ff608: add x1, x1, #0x698
000ff60c: mov w2, #0x51
000ff610: b #0xff6a4
000ff614: adrp x2, #0x51000
000ff618: mov x0, x12
000ff61c: add x2, x2, #0xfd2
000ff620: bl #0x3b57fc
000ff624: mov x1, x0
000ff628: add x0, sp, #0x70
000ff62c: bl #0xf27d8
000ff630: ldp x3, x4, [sp, #0x70]
000ff634: adrp x1, #0x4a000
000ff638: add x0, sp, #0x90
000ff63c: add x1, x1, #0x698
000ff640: mov w2, #0x52
000ff644: b #0xff6a4
000ff648: adrp x2, #0x5d000
000ff64c: add x2, x2, #0x7b1
000ff650: bl #0x3b57fc
000ff654: mov x1, x0
000ff658: add x0, sp, #0x60
000ff65c: bl #0xf27d8
000ff660: ldp x3, x4, [sp, #0x60]
000ff664: adrp x1, #0x4a000
000ff668: add x0, sp, #0x90
000ff66c: add x1, x1, #0x698
000ff670: mov w2, #0x53
000ff674: b #0xff6a4
000ff678: adrp x2, #0x51000
000ff67c: add x2, x2, #0xff6
000ff680: bl #0x3b57fc
000ff684: mov x1, x0
000ff688: add x0, sp, #0x50
000ff68c: bl #0xf27d8
000ff690: ldp x3, x4, [sp, #0x50]
000ff694: adrp x1, #0x4a000
000ff698: add x0, sp, #0x90
000ff69c: add x1, x1, #0x698
000ff6a0: mov w2, #0x54
000ff6a4: bl #0x3b7378
000ff6a8: add x0, sp, #0x90
000ff6ac: bl #0x3b73e0
000ff6b0: ldr x0, [sp, #0x48]
000ff6b4: bl #0x3f40fc
000ff6b8: bl #0x3fbbb0
000ff6bc: stp x30, x25, [sp, #-0x40]!
000ff6c0: stp x24, x23, [sp, #0x10]
000ff6c4: stp x22, x21, [sp, #0x20]

## raw_ff1c8_follow VA=0xff4c0 size=0x340
000ff4c0: b.hs #0xff4cc
000ff4c4: add x8, x8, x23, lsl #3
000ff4c8: str x8, [x19, #0x20]
000ff4cc: mov x9, x19
000ff4d0: ldp x20, x8, [x19, #0x30]!
000ff4d4: sub x8, x8, x20
000ff4d8: asr x8, x8, #2
000ff4dc: subs x1, x23, x8
000ff4e0: b.ls #0xff4f4
000ff4e4: mov x0, x19
000ff4e8: bl #0xff6bc
000ff4ec: ldr x20, [x19]
000ff4f0: b #0xff500
000ff4f4: b.hs #0xff500
000ff4f8: add x8, x20, x23, lsl #2
000ff4fc: str x8, [x9, #0x38]
000ff500: ldr x8, [x28]
000ff504: mov x0, x28
000ff508: ldr x9, [sp, #0x48]
000ff50c: ldr x19, [x26]
000ff510: ldr x8, [x8, #0x28]
000ff514: ldr x23, [x9]
000ff518: blr x8
000ff51c: cmp w22, #1
000ff520: b.lt #0xff5b8
000ff524: ldr x8, [sp, #0x40]
000ff528: ubfx x13, x21, #3, #0x20
000ff52c: ldr x11, [x27, #8]
000ff530: add x14, x23, #4
000ff534: ldr x16, [x24, #8]
000ff538: add x15, x19, #4
000ff53c: ldr x9, [x8, #8]
000ff540: ldr x10, [x11]
000ff544: ldrsw x11, [x11, #0x14]
000ff548: ldr x8, [x9]
000ff54c: ldrsw x9, [x9, #0x14]
000ff550: ldr x12, [x16]
000ff554: ldrsw x16, [x16, #0x14]
000ff558: ldp s3, s2, [x14, #-4]
000ff55c: add x14, x14, #8
000ff560: subs x13, x13, #1
000ff564: fcvtzs w17, s2
000ff568: fcvtzs w0, s3
000ff56c: sxtw x17, w17
000ff570: sbfiz x2, x0, #2, #0x20
000ff574: sxtw x0, w0
000ff578: madd x1, x9, x17, x8
000ff57c: ldr s2, [x1, x2]
000ff580: nop
000ff584: madd x1, x11, x17, x10
000ff588: madd x17, x16, x17, x12
000ff58c: fdiv s2, s2, s8
000ff590: fmul s2, s0, s2
000ff594: stur s2, [x15, #-4]
000ff598: ldr s2, [x1, x2]
000ff59c: fdiv s2, s2, s8
000ff5a0: fmul s2, s1, s2
000ff5a4: str s2, [x15], #8
000ff5a8: ldr b2, [x17, x0]
000ff5ac: ucvtf s2, s2
000ff5b0: str s2, [x20], #4
000ff5b4: b.ne #0xff558
000ff5b8: ldp x20, x19, [sp, #0x110]
000ff5bc: ldp x22, x21, [sp, #0x100]
000ff5c0: ldp x24, x23, [sp, #0xf0]
000ff5c4: ldp x26, x25, [sp, #0xe0]
000ff5c8: ldp x28, x27, [sp, #0xd0]
000ff5cc: ldp x29, x30, [sp, #0xc0]
000ff5d0: ldp d9, d8, [sp, #0xb0]
000ff5d4: ldp d11, d10, [sp, #0xa0]
000ff5d8: add sp, sp, #0x120
000ff5dc: ret
000ff5e0: adrp x2, #0x4f000
000ff5e4: mov x0, x12
000ff5e8: add x2, x2, #0x2be
000ff5ec: bl #0x3b57fc
000ff5f0: mov x1, x0
000ff5f4: add x0, sp, #0x80
000ff5f8: bl #0xf27d8
000ff5fc: ldp x3, x4, [sp, #0x80]
000ff600: adrp x1, #0x4a000
000ff604: add x0, sp, #0x90
000ff608: add x1, x1, #0x698
000ff60c: mov w2, #0x51
000ff610: b #0xff6a4
000ff614: adrp x2, #0x51000
000ff618: mov x0, x12
000ff61c: add x2, x2, #0xfd2
000ff620: bl #0x3b57fc
000ff624: mov x1, x0
000ff628: add x0, sp, #0x70
000ff62c: bl #0xf27d8
000ff630: ldp x3, x4, [sp, #0x70]
000ff634: adrp x1, #0x4a000
000ff638: add x0, sp, #0x90
000ff63c: add x1, x1, #0x698
000ff640: mov w2, #0x52
000ff644: b #0xff6a4
000ff648: adrp x2, #0x5d000
000ff64c: add x2, x2, #0x7b1
000ff650: bl #0x3b57fc
000ff654: mov x1, x0
000ff658: add x0, sp, #0x60
000ff65c: bl #0xf27d8
000ff660: ldp x3, x4, [sp, #0x60]
000ff664: adrp x1, #0x4a000
000ff668: add x0, sp, #0x90
000ff66c: add x1, x1, #0x698
000ff670: mov w2, #0x53
000ff674: b #0xff6a4
000ff678: adrp x2, #0x51000
000ff67c: add x2, x2, #0xff6
000ff680: bl #0x3b57fc
000ff684: mov x1, x0
000ff688: add x0, sp, #0x50
000ff68c: bl #0xf27d8
000ff690: ldp x3, x4, [sp, #0x50]
000ff694: adrp x1, #0x4a000
000ff698: add x0, sp, #0x90
000ff69c: add x1, x1, #0x698
000ff6a0: mov w2, #0x54
000ff6a4: bl #0x3b7378
000ff6a8: add x0, sp, #0x90
000ff6ac: bl #0x3b73e0
000ff6b0: ldr x0, [sp, #0x48]
000ff6b4: bl #0x3f40fc
000ff6b8: bl #0x3fbbb0
000ff6bc: stp x30, x25, [sp, #-0x40]!
000ff6c0: stp x24, x23, [sp, #0x10]
000ff6c4: stp x22, x21, [sp, #0x20]
000ff6c8: stp x20, x19, [sp, #0x30]
000ff6cc: ldp x21, x8, [x0, #8]
000ff6d0: mov x19, x0
000ff6d4: mov x22, x1
000ff6d8: sub x9, x8, x21
000ff6dc: cmp x1, x9, asr #2
000ff6e0: b.ls #0xff738
000ff6e4: ldr x20, [x19]
000ff6e8: sub x21, x21, x20
000ff6ec: asr x24, x21, #2
000ff6f0: add x9, x24, x22
000ff6f4: lsr x10, x9, #0x3e
000ff6f8: cbnz x10, #0xff7d0
000ff6fc: sub x8, x8, x20
000ff700: mov x11, #0x7ffffffffffffffc
000ff704: asr x10, x8, #1
000ff708: cmp x10, x9
000ff70c: csel x9, x9, x10, lo
000ff710: cmp x8, x11
000ff714: mov x8, #0x3fffffffffffffff
000ff718: csel x25, x9, x8, lo
000ff71c: cbz x25, #0xff75c
000ff720: lsr x8, x25, #0x3e
000ff724: cbnz x8, #0xff7d8
000ff728: lsl x0, x25, #2
000ff72c: bl #0x3f19f4
000ff730: mov x23, x0
000ff734: b #0xff760
000ff738: cbz x22, #0xff754
000ff73c: lsl x20, x22, #2
000ff740: mov x0, x21
000ff744: mov w1, wzr
000ff748: mov x2, x20
000ff74c: bl #0x3fbba0
000ff750: add x21, x21, x20
000ff754: str x21, [x19, #8]
000ff758: b #0xff7bc
000ff75c: mov x23, xzr
000ff760: add x24, x23, x24, lsl #2
000ff764: lsl x22, x22, #2
000ff768: mov x0, x24
000ff76c: mov w1, wzr
000ff770: mov x2, x22
000ff774: add x25, x23, x25, lsl #2
000ff778: bl #0x3fbba0
000ff77c: add x22, x24, x22
000ff780: cmp x21, #1
000ff784: b.lt #0xff798
000ff788: mov x0, x23
000ff78c: mov x1, x20
000ff790: mov x2, x21
000ff794: bl #0x3fbb60
000ff798: stp x23, x22, [x19]
000ff79c: str x25, [x19, #0x10]
000ff7a0: cbz x20, #0xff7bc
000ff7a4: mov x0, x20
000ff7a8: ldp x20, x19, [sp, #0x30]
000ff7ac: ldp x22, x21, [sp, #0x20]
000ff7b0: ldp x24, x23, [sp, #0x10]
000ff7b4: ldp x30, x25, [sp], #0x40
000ff7b8: b #0x3f1a98
000ff7bc: ldp x20, x19, [sp, #0x30]
000ff7c0: ldp x22, x21, [sp, #0x20]
000ff7c4: ldp x24, x23, [sp, #0x10]
000ff7c8: ldp x30, x25, [sp], #0x40
000ff7cc: ret
000ff7d0: mov x0, x19
000ff7d4: bl #0x3f40fc
000ff7d8: bl #0x3fbbb0
000ff7dc: sub sp, sp, #0xa0
000ff7e0: str d14, [sp, #0x10]
000ff7e4: stp d13, d12, [sp, #0x20]
000ff7e8: stp d11, d10, [sp, #0x30]
000ff7ec: stp d9, d8, [sp, #0x40]
000ff7f0: stp x30, x27, [sp, #0x50]
000ff7f4: stp x26, x25, [sp, #0x60]
000ff7f8: stp x24, x23, [sp, #0x70]
000ff7fc: stp x22, x21, [sp, #0x80]

## registration_call VA=0xf3b10 size=0x280
000f3b10: fmov s0, w8
000f3b14: bl #0xf5710
000f3b18: ldr x25, [sp, #0x58]
000f3b1c: str x21, [sp, #0x50]
000f3b20: cbz x25, #0xf3944
000f3b24: ldr x0, [x25]
000f3b28: bl #0x3f1a98
000f3b2c: mov x0, x25
000f3b30: bl #0x3f1a98
000f3b34: b #0xf3944
000f3b38: adrp x1, #0x57000
000f3b3c: adrp x3, #0x4d000
000f3b40: add x1, x1, #0xa9b
000f3b44: add x3, x3, #0xcd7
000f3b48: add x0, sp, #0x50
000f3b4c: mov w2, #0x43f
000f3b50: mov w4, #0x42
000f3b54: b #0xf3b74
000f3b58: adrp x1, #0x57000
000f3b5c: adrp x3, #0x4d000
000f3b60: add x1, x1, #0xa9b
000f3b64: add x3, x3, #0xd1a
000f3b68: add x0, sp, #0x50
000f3b6c: mov w2, #0x440
000f3b70: mov w4, #0x17
000f3b74: bl #0x3b7378
000f3b78: add x0, sp, #0x50
000f3b7c: bl #0x3b73e0
000f3b80: adrp x1, #0x5f000
000f3b84: adrp x3, #0x59000
000f3b88: add x1, x1, #0x18c
000f3b8c: add x3, x3, #0x9ae
000f3b90: add x0, sp, #0x50
000f3b94: mov w2, #0x6d
000f3b98: mov w4, #0x18
000f3b9c: b #0xf3b74
000f3ba0: adrp x1, #0x5f000
000f3ba4: adrp x3, #0x5a000
000f3ba8: add x1, x1, #0x18c
000f3bac: add x3, x3, #0x5ec
000f3bb0: add x0, sp, #0x50
000f3bb4: mov w2, #0x6e
000f3bb8: mov w4, #0x40
000f3bbc: b #0xf3b74
000f3bc0: str x30, [sp, #-0x30]!
000f3bc4: stp x22, x21, [sp, #0x10]
000f3bc8: stp x20, x19, [sp, #0x20]
000f3bcc: ldp x8, x21, [x0]
000f3bd0: mov x9, #0x8e39
000f3bd4: mov x19, x0
000f3bd8: movk x9, #0x38e3, lsl #16
000f3bdc: movk x9, #0xe38e, lsl #32
000f3be0: movk x9, #0x8e38, lsl #48
000f3be4: sub x10, x21, x8
000f3be8: asr x10, x10, #3
000f3bec: mul x9, x10, x9
000f3bf0: cmp x9, x1
000f3bf4: b.hs #0xf3c10
000f3bf8: mov x0, x19
000f3bfc: sub x1, x1, x9
000f3c00: ldp x20, x19, [sp, #0x20]
000f3c04: ldp x22, x21, [sp, #0x10]
000f3c08: ldr x30, [sp], #0x30
000f3c0c: b #0xf52e4
000f3c10: b.ls #0xf3c28
000f3c14: mov w9, #0x48
000f3c18: madd x20, x1, x9, x8
000f3c1c: cmp x21, x20
000f3c20: b.ne #0xf3c44
000f3c24: str x20, [x19, #8]
000f3c28: ldp x20, x19, [sp, #0x20]
000f3c2c: ldp x22, x21, [sp, #0x10]
000f3c30: ldr x30, [sp], #0x30
000f3c34: ret
000f3c38: mov x21, x22
000f3c3c: cmp x22, x20
000f3c40: b.eq #0xf3c24
000f3c44: ldur x0, [x21, #-0x18]
000f3c48: cbz x0, #0xf3c54
000f3c4c: stur x0, [x21, #-0x10]
000f3c50: bl #0x3f1a98
000f3c54: ldur x0, [x21, #-0x30]
000f3c58: cbz x0, #0xf3c64
000f3c5c: stur x0, [x21, #-0x28]
000f3c60: bl #0x3f1a98
000f3c64: ldur x8, [x21, #-0x48]
000f3c68: sub x22, x21, #0x48
000f3c6c: cbz x8, #0xf3c38
000f3c70: ldurb w9, [x8, #-1]
000f3c74: sub x0, x8, x9
000f3c78: bl #0x3fbbf0
000f3c7c: b #0xf3c38
000f3c80: sub sp, sp, #0x60
000f3c84: str d8, [sp, #0x20]
000f3c88: stp x30, x23, [sp, #0x30]
000f3c8c: stp x22, x21, [sp, #0x40]
000f3c90: stp x20, x19, [sp, #0x50]
000f3c94: ldp x8, x10, [x2, #8]
000f3c98: ldrsw x9, [x0, #8]
000f3c9c: sub x10, x10, x8
000f3ca0: lsr x11, x10, #3
000f3ca4: cmp w9, w11
000f3ca8: b.ge #0xf3d24
000f3cac: ldrsw x22, [x0, #0xc]
000f3cb0: mov x21, x0
000f3cb4: cmp w22, w9
000f3cb8: b.gt #0xf3d0c
000f3cbc: mov w20, w1
000f3cc0: ldr x1, [x8, x22, lsl #3]
000f3cc4: mov w0, w20
000f3cc8: mov x19, x2
000f3ccc: fmov s8, s0
000f3cd0: bl #0x10ec2c
000f3cd4: ldr w8, [x21, #8]
000f3cd8: cmp w22, w8
000f3cdc: b.ge #0xf3d0c
000f3ce0: ldr x8, [x19, #8]
000f3ce4: fmov s0, s8
000f3ce8: mov w0, w20
000f3cec: add x23, x22, #1
000f3cf0: add x8, x8, x22, lsl #3
000f3cf4: ldr x1, [x8, #8]
000f3cf8: bl #0x10ec2c
000f3cfc: ldrsw x8, [x21, #8]
000f3d00: mov x22, x23
000f3d04: cmp x23, x8
000f3d08: b.lt #0xf3ce0
000f3d0c: ldp x20, x19, [sp, #0x50]
000f3d10: ldp x22, x21, [sp, #0x40]
000f3d14: ldp x30, x23, [sp, #0x30]
000f3d18: ldr d8, [sp, #0x20]
000f3d1c: add sp, sp, #0x60
000f3d20: ret
000f3d24: adrp x2, #0x4b000
000f3d28: add x1, x9, #1
000f3d2c: sbfx x0, x10, #3, #0x20
000f3d30: add x2, x2, #0x828
000f3d34: bl #0x3b57fc
000f3d38: mov x1, x0
000f3d3c: mov x0, sp
000f3d40: bl #0xf27d8
000f3d44: ldp x3, x4, [sp]
000f3d48: adrp x1, #0x5f000
000f3d4c: add x0, sp, #0x10
000f3d50: add x1, x1, #0x18c
000f3d54: mov w2, #0x91
000f3d58: bl #0x3b7378
000f3d5c: add x0, sp, #0x10
000f3d60: bl #0x3b73e0
000f3d64: sub sp, sp, #0x50
000f3d68: stp x30, x21, [sp, #0x30]
000f3d6c: stp x20, x19, [sp, #0x40]
000f3d70: adrp x9, #0x412000
000f3d74: str xzr, [sp, #0x10]
000f3d78: mov x8, x1
000f3d7c: mov x19, x2
000f3d80: mov x20, x0
000f3d84: add x2, sp, #8
000f3d88: ldr x9, [x9, #0xb8]
000f3d8c: stp xzr, xzr, [sp, #0x18]
