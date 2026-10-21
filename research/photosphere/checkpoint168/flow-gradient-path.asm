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

## raw_f1c8 VA=0xff1c8 size=0x300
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

## caller_f399c VA=0xf399c size=0x180
000f399c: bl #0xff1c8
000f39a0: ldr x8, [x25]
000f39a4: mov x0, x25
000f39a8: ldr x8, [x8, #8]
000f39ac: blr x8
000f39b0: ldrsw x8, [x20, #8]
000f39b4: add x9, x27, #1
000f39b8: add x29, x29, #0x48
000f39bc: ldr x21, [sp, #0x10]
000f39c0: cmp x27, x8
000f39c4: mov x27, x9
000f39c8: b.ge #0xf38e0
000f39cc: lsl x22, x27, #3
000f39d0: ldr x8, [x21, #8]
000f39d4: mov w2, #1
000f39d8: mov w3, #0x20
000f39dc: ldr x24, [x8, x22]
000f39e0: ldr x8, [x20, #0x1b8]
000f39e4: ldr x8, [x8, x22]
000f39e8: ldr x9, [x24, #8]
000f39ec: ldp w0, w1, [x9, #8]
000f39f0: add x25, x8, #8
000f39f4: mov x4, x25
000f39f8: bl #0xf0b28
000f39fc: tbz w0, #0, #0xf3b38
000f3a00: ldr x8, [x25]
000f3a04: ldr x8, [x8]
000f3a08: cbz x8, #0xf3b58
000f3a0c: ldr x8, [x20, #0x1d0]
000f3a10: mov w2, #1
000f3a14: ldr x9, [x24, #8]
000f3a18: mov w3, #0x20
000f3a1c: ldr x8, [x8, x27, lsl #3]
000f3a20: ldp w0, w1, [x9, #8]
000f3a24: add x25, x8, #8
000f3a28: mov x4, x25
000f3a2c: bl #0xf0b28
000f3a30: tbz w0, #0, #0xf3b38
000f3a34: ldr x8, [x25]
000f3a38: ldr x8, [x8]
000f3a3c: cbz x8, #0xf3b58
000f3a40: ldr x8, [x20, #0x1b8]
000f3a44: adrp x9, #0x62000
000f3a48: add x9, x9, #0x854
000f3a4c: add x1, sp, #0x40
000f3a50: ldr x25, [x8, x27, lsl #3]
000f3a54: adrp x8, #0x62000
000f3a58: add x8, x8, #0x860
000f3a5c: add x2, sp, #0x50
000f3a60: ldr x21, [x9]
000f3a64: mov x0, x24
000f3a68: ldr w26, [x9, #8]
000f3a6c: stp x19, xzr, [sp, #0x50]
000f3a70: ldr x23, [x8]
000f3a74: ldr w28, [x8, #8]
000f3a78: str x21, [sp, #0x40]
000f3a7c: str w26, [sp, #0x48]
000f3a80: str x23, [sp, #0x30]
000f3a84: str w28, [sp, #0x38]
000f3a88: bl #0xf5564
000f3a8c: mov w8, #0x42000000
000f3a90: add x0, sp, #0x50
000f3a94: add x1, sp, #0x30
000f3a98: mov w2, wzr
000f3a9c: mov x3, x25
000f3aa0: fmov s0, w8
000f3aa4: bl #0xf5710
000f3aa8: ldr x25, [sp, #0x58]
000f3aac: str x19, [sp, #0x50]
000f3ab0: cbz x25, #0xf3ac4
000f3ab4: ldr x0, [x25]
000f3ab8: bl #0x3f1a98
000f3abc: mov x0, x25
000f3ac0: bl #0x3f1a98
000f3ac4: ldr x8, [x20, #0x1d0]
000f3ac8: add x1, sp, #0x30
000f3acc: add x2, sp, #0x50
000f3ad0: mov x0, x24
000f3ad4: ldr x25, [x8, x27, lsl #3]
000f3ad8: adrp x8, #0x412000
000f3adc: str x21, [sp, #0x40]
000f3ae0: str w26, [sp, #0x48]
000f3ae4: str x23, [sp, #0x30]
000f3ae8: ldr x8, [x8, #0xd8]
000f3aec: str w28, [sp, #0x38]
000f3af0: add x21, x8, #0x10
000f3af4: stp x21, xzr, [sp, #0x50]
000f3af8: bl #0xf5564
000f3afc: mov w8, #0x42000000
000f3b00: add x0, sp, #0x50
000f3b04: add x1, sp, #0x40
000f3b08: mov w2, wzr
000f3b0c: mov x3, x25
000f3b10: fmov s0, w8
000f3b14: bl #0xf5710
000f3b18: ldr x25, [sp, #0x58]

## coord_fefdc VA=0xfefdc size=0x180
000fefdc: sub sp, sp, #0x80
000fefe0: stp x30, x25, [sp, #0x40]
000fefe4: stp x24, x23, [sp, #0x50]
000fefe8: stp x22, x21, [sp, #0x60]
000fefec: stp x20, x19, [sp, #0x70]
000feff0: ldp x9, x8, [x1]
000feff4: mov x22, x3
000feff8: mov x19, x2
000feffc: mov x20, x1
000ff000: mov x21, x0
000ff004: sub x24, x8, x9
000ff008: lsl x8, x24, #0x1d
000ff00c: lsr x25, x24, #3
000ff010: sbfx x23, x24, #3, #0x20
000ff014: cbz x8, #0xff030
000ff018: mov x8, #0x7fffffffffffffff
000ff01c: sdiv x8, x8, x23
000ff020: cmp x8, #2
000ff024: b.gt #0xff030
000ff028: mov x0, #-1
000ff02c: bl #0x3f19f4
000ff030: add x1, x23, x23, lsl #1
000ff034: mov x0, x22
000ff038: mov w2, #3
000ff03c: mov x3, x23
000ff040: bl #0xf5f00
000ff044: ldr x8, [x19]
000ff048: mov x0, x19
000ff04c: ldr x8, [x8, #0x28]
000ff050: blr x8
000ff054: ldr x8, [x19]
000ff058: mov x0, x19
000ff05c: str d0, [sp, #0x10]
000ff060: str d1, [sp]
000ff064: ldr x8, [x8, #0x30]
000ff068: blr x8
000ff06c: ldr x22, [x22]
000ff070: ldrb w8, [x21]
000ff074: ldr x20, [x20]
000ff078: cbz w8, #0xff0d8
000ff07c: cmp w25, #1
000ff080: str wzr, [sp, #0x38]
000ff084: str xzr, [sp, #0x30]
000ff088: b.lt #0xff158
000ff08c: ubfx x21, x24, #3, #0x20
000ff090: ldr x8, [x19]
000ff094: add x1, sp, #0x28
000ff098: ldr d0, [x20], #8
000ff09c: add x2, sp, #0x30
000ff0a0: mov x0, x19
000ff0a4: ldr x8, [x8, #0x88]
000ff0a8: str d0, [sp, #0x28]
000ff0ac: blr x8
000ff0b0: ldr s0, [sp, #0x30]
000ff0b4: subs x21, x21, #1
000ff0b8: str s0, [x22]
000ff0bc: ldr s0, [sp, #0x34]
000ff0c0: str s0, [x22, #4]
000ff0c4: ldr s0, [sp, #0x38]
000ff0c8: str s0, [x22, #8]
000ff0cc: add x22, x22, #0xc
000ff0d0: b.ne #0xff090
000ff0d4: b #0xff158
000ff0d8: ldp q21, q20, [sp]
000ff0dc: cmp w25, #1
000ff0e0: b.lt #0xff158
000ff0e4: ubfx x8, x24, #3, #0x20
000ff0e8: cmp x8, #4
000ff0ec: b.lo #0xff10c
000ff0f0: add x9, x20, x8, lsl #3
000ff0f4: cmp x22, x9
000ff0f8: b.hs #0xff170
000ff0fc: mov w9, #0xc
000ff100: madd x9, x8, x9, x22
000ff104: cmp x20, x9
000ff108: b.hs #0xff170
000ff10c: mov x10, xzr
000ff110: mov x9, x22
000ff114: add x11, x20, x10, lsl #3
000ff118: sub x8, x10, x8
000ff11c: add x11, x11, #4
000ff120: mov w10, #-0x40800000
000ff124: ldur s2, [x11, #-4]
000ff128: adds x8, x8, #1
000ff12c: fsub s2, s2, s0
000ff130: fdiv s2, s2, s20
000ff134: str s2, [x9]
000ff138: ldr s2, [x11], #8
000ff13c: str w10, [x9, #8]
000ff140: fsub s2, s2, s1
000ff144: fneg s2, s2
000ff148: fdiv s2, s2, s21
000ff14c: str s2, [x9, #4]
000ff150: add x9, x9, #0xc
000ff154: b.lo #0xff124
000ff158: ldp x20, x19, [sp, #0x70]

## gradient_f3848 VA=0xf3848 size=0x240
000f3848: sub sp, sp, #0xc0
000f384c: stp x29, x30, [sp, #0x60]
000f3850: stp x28, x27, [sp, #0x70]
000f3854: stp x26, x25, [sp, #0x80]
000f3858: stp x24, x23, [sp, #0x90]
000f385c: stp x22, x21, [sp, #0xa0]
000f3860: stp x20, x19, [sp, #0xb0]
000f3864: ldr x8, [x0]
000f3868: cbz x8, #0xf3b80
000f386c: ldp x9, x8, [x1, #8]
000f3870: mov x20, x0
000f3874: mov x21, x1
000f3878: ldr w10, [x0, #8]
000f387c: sub x8, x8, x9
000f3880: lsr x8, x8, #3
000f3884: cmp w10, w8
000f3888: b.gt #0xf3ba0
000f388c: mov x0, x20
000f3890: str x2, [sp, #8]
000f3894: ldp x1, x8, [x0, #0x18]!
000f3898: sub x8, x8, x1
000f389c: cmn x8, #0x40
000f38a0: b.ne #0xf38ac
000f38a4: bl #0xf5040
000f38a8: b #0xf38b4
000f38ac: mov w1, #1
000f38b0: bl #0xf4eb0
000f38b4: ldr x9, [x20, #0x20]
000f38b8: ldrsw x8, [x20, #8]
000f38bc: sub x0, x9, #0x40
000f38c0: str x9, [sp]
000f38c4: add x1, x8, #1
000f38c8: str x0, [sp, #0x28]
000f38cc: bl #0xf3bc0
000f38d0: ldp w8, w27, [x20, #8]
000f38d4: sxtw x27, w27
000f38d8: cmp w27, w8
000f38dc: b.le #0xf391c
000f38e0: ldr x9, [sp, #8]
000f38e4: ldp x20, x19, [sp, #0xb0]
000f38e8: ldp q1, q0, [x9]
000f38ec: ldp x22, x21, [sp, #0xa0]
000f38f0: ldp x24, x23, [sp, #0x90]
000f38f4: ldp x26, x25, [sp, #0x80]
000f38f8: ldp x28, x27, [sp, #0x70]
000f38fc: ldp x29, x30, [sp, #0x60]
000f3900: ldr w8, [x9, #0x20]
000f3904: ldr x9, [sp]
000f3908: stur w8, [x9, #-8]
000f390c: stur q0, [x9, #-0x18]
000f3910: stur q1, [x9, #-0x28]
000f3914: add sp, sp, #0xc0
000f3918: ret
000f391c: adrp x9, #0x412000
000f3920: add x8, x27, x27, lsl #3
000f3924: lsl x29, x8, #3
000f3928: add x10, x20, #0x30
000f392c: ldr x9, [x9, #0xd8]
000f3930: str x21, [sp, #0x10]
000f3934: add x8, x9, #0x10
000f3938: mov x19, x8
000f393c: stp x8, x10, [sp, #0x18]
000f3940: b #0xf39cc
000f3944: ldr x0, [x20]
000f3948: ldr x8, [x0]
000f394c: ldr x8, [x8, #0x10]
000f3950: blr x8
000f3954: ldr x8, [x24, #8]
000f3958: mov x25, x0
000f395c: ldr x9, [x0]
000f3960: ldr w1, [x8, #8]
000f3964: ldr x8, [x9, #0x68]
000f3968: blr x8
000f396c: ldr x8, [x20, #0x1b8]
000f3970: fmov s1, #16.00000000
000f3974: ldr x9, [x20, #0x1d0]
000f3978: mov x1, x24
000f397c: ldr x2, [x8, x22]
000f3980: mov x5, x25
000f3984: ldp x0, x8, [sp, #0x20]
000f3988: ldr x3, [x9, x22]
000f398c: ldr s0, [x20, #0x50]
000f3990: ldr w4, [x20, #0x54]
000f3994: ldr x8, [x8]
000f3998: add x6, x8, x29
000f399c: bl #0xff1c8
000f39a0: ldr x8, [x25]
000f39a4: mov x0, x25
000f39a8: ldr x8, [x8, #8]
000f39ac: blr x8
000f39b0: ldrsw x8, [x20, #8]
000f39b4: add x9, x27, #1
000f39b8: add x29, x29, #0x48
000f39bc: ldr x21, [sp, #0x10]
000f39c0: cmp x27, x8
000f39c4: mov x27, x9
000f39c8: b.ge #0xf38e0
000f39cc: lsl x22, x27, #3
000f39d0: ldr x8, [x21, #8]
000f39d4: mov w2, #1
000f39d8: mov w3, #0x20
000f39dc: ldr x24, [x8, x22]
000f39e0: ldr x8, [x20, #0x1b8]
000f39e4: ldr x8, [x8, x22]
000f39e8: ldr x9, [x24, #8]
000f39ec: ldp w0, w1, [x9, #8]
000f39f0: add x25, x8, #8
000f39f4: mov x4, x25
000f39f8: bl #0xf0b28
000f39fc: tbz w0, #0, #0xf3b38
000f3a00: ldr x8, [x25]
000f3a04: ldr x8, [x8]
000f3a08: cbz x8, #0xf3b58
000f3a0c: ldr x8, [x20, #0x1d0]
000f3a10: mov w2, #1
000f3a14: ldr x9, [x24, #8]
000f3a18: mov w3, #0x20
000f3a1c: ldr x8, [x8, x27, lsl #3]
000f3a20: ldp w0, w1, [x9, #8]
000f3a24: add x25, x8, #8
000f3a28: mov x4, x25
000f3a2c: bl #0xf0b28
000f3a30: tbz w0, #0, #0xf3b38
000f3a34: ldr x8, [x25]
000f3a38: ldr x8, [x8]
000f3a3c: cbz x8, #0xf3b58
000f3a40: ldr x8, [x20, #0x1b8]
000f3a44: adrp x9, #0x62000
000f3a48: add x9, x9, #0x854
000f3a4c: add x1, sp, #0x40
000f3a50: ldr x25, [x8, x27, lsl #3]
000f3a54: adrp x8, #0x62000
000f3a58: add x8, x8, #0x860
000f3a5c: add x2, sp, #0x50
000f3a60: ldr x21, [x9]
000f3a64: mov x0, x24
000f3a68: ldr w26, [x9, #8]
000f3a6c: stp x19, xzr, [sp, #0x50]
000f3a70: ldr x23, [x8]
000f3a74: ldr w28, [x8, #8]
000f3a78: str x21, [sp, #0x40]
000f3a7c: str w26, [sp, #0x48]
000f3a80: str x23, [sp, #0x30]
000f3a84: str w28, [sp, #0x38]

## flow_ctor_f327c VA=0xf327c size=0x180
000f327c: str x30, [sp, #-0x20]!
000f3280: stp x20, x19, [sp, #0x10]
000f3284: adrp x8, #0x61000
000f3288: adrp x9, #0x412000
000f328c: mov x20, x0
000f3290: mov x10, x0
000f3294: mov w1, #3
000f3298: mov x19, x0
000f329c: ldr d0, [x8, #0x778]
000f32a0: mov w8, #3
000f32a4: ldr x9, [x9, #0xf0]
000f32a8: stp xzr, xzr, [x0, #0x38]
000f32ac: str xzr, [x0, #0x48]
000f32b0: str d0, [x0, #0x80]
000f32b4: movi v0.2d, #0000000000000000
000f32b8: add x9, x9, #0x10
000f32bc: str w8, [x0, #0x88]
000f32c0: add x8, x0, #0x1b8
000f32c4: str xzr, [x20, #0x18]!
000f32c8: stp xzr, xzr, [x0, #0x20]
000f32cc: strb wzr, [x0, #0x30]
000f32d0: str x9, [x10, #0x58]!
000f32d4: stp xzr, xzr, [x0, #0x60]
000f32d8: stp q0, q0, [x0, #0x90]
000f32dc: stp q0, q0, [x0, #0xb0]
000f32e0: stp q0, q0, [x0, #0xd0]
000f32e4: stp q0, q0, [x0, #0xf0]
000f32e8: stp q0, q0, [x0, #0x110]
000f32ec: stp q0, q0, [x0, #0x130]
000f32f0: stp q0, q0, [x0, #0x150]
000f32f4: stp q0, q0, [x0, #0x170]
000f32f8: stp q0, q0, [x0, #0x190]
000f32fc: strb wzr, [x0, #0x1b0]
000f3300: str xzr, [x0]
000f3304: stp q0, q0, [x8]
000f3308: stp q0, q0, [x8, #0x20]
000f330c: str q0, [x8, #0x40]
000f3310: str wzr, [x8, #0x50]
000f3314: stp xzr, x10, [x0, #0x70]
000f3318: bl #0xf3594
000f331c: ldr x8, [x19, #0x20]
000f3320: mov x9, #3
000f3324: ldr x1, [x20]
000f3328: mov x10, #0x41a00000
000f332c: movk x9, #0xf, lsl #32
000f3330: movk x10, #0x12c, lsl #32
000f3334: cmp x8, x1
000f3338: stur x9, [x19, #0xc]
000f333c: str x10, [x19, #0x50]
000f3340: b.eq #0xf334c
000f3344: mov x0, x20
000f3348: bl #0xf5040
000f334c: mov x0, x20
000f3350: mov w1, #0x32
000f3354: bl #0xf3728
000f3358: mov w8, #1
000f335c: strb w8, [x19, #0x1b0]
000f3360: strb w8, [x19, #0x30]
000f3364: ldp x20, x19, [sp, #0x10]
000f3368: ldr x30, [sp], #0x20
000f336c: ret
000f3370: str x1, [x0]
000f3374: ret
000f3378: stp x30, x21, [sp, #-0x20]!
000f337c: stp x20, x19, [sp, #0x10]
000f3380: ldp x8, x9, [x0, #0x1b8]
000f3384: mov x19, x0
000f3388: sub x9, x9, x8
000f338c: lsr x10, x9, #3
000f3390: cmp w10, #1
000f3394: b.lt #0xf33d8
000f3398: ubfx x9, x9, #3, #0x20
000f339c: mov x20, xzr
000f33a0: lsl x9, x9, #3
000f33a4: sub x21, x9, #8
000f33a8: ldr x0, [x8, x20]
000f33ac: cbz x0, #0xf33bc
000f33b0: ldr x8, [x0]
000f33b4: ldr x8, [x8, #8]
000f33b8: blr x8
000f33bc: cmp x21, x20
000f33c0: b.eq #0xf33d8
000f33c4: ldr x8, [x19, #0x1b8]
000f33c8: add x20, x20, #8
000f33cc: ldr x0, [x8, x20]
000f33d0: cbnz x0, #0xf33b0
000f33d4: b #0xf33bc
000f33d8: ldp x0, x8, [x19, #0x1d0]
000f33dc: sub x8, x8, x0
000f33e0: lsr x9, x8, #3
000f33e4: cmp w9, #1
000f33e8: b.lt #0xf3424
000f33ec: ubfx x8, x8, #3, #0x20
000f33f0: mov x20, xzr
000f33f4: lsl x21, x8, #3
000f33f8: b #0xf340c
