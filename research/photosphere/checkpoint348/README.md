# Checkpoint348 — original solver virtual target resolved; native pair eligibility executed

Original Google Camera 8.8.225 ARM64 liblightcycle.so:
SHA256 878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1.
APK SHA256 9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47.

## Proven receiver and original virtual method

[Public Playground original source run #42332045230](https://github.com/Persie0/Playground/actions/runs/42332045230)
**PASSED** all three source checks:
- 17 exact ELF instruction pins for the original finalizer
  receiver factory and solver call/virtual dispatch;
- 8 pins for the original solver's 128-byte pair loop
  calling a standalone pair-status predicate;
- **34/34 native source-executed status-predicate cases**
  with 7 original ARM64 instruction pins.

The original finalizer creates a 16-byte object:

    0x11e970 BL   0x128780
    0x11e97c STR  X0,[SP,#0x10]
    0x128784 MOV  W0,#0x10
    0x128790 ADRP X9,#0x3fd000
    0x128798 ADD  X9,X9,#0xf88
    0x12879c STR  X9,[X0]           ; vptr=0x3fdf88

The finalizer passes this exact allocated receiver to
the model solver:

    0x11eae4 LDR  X20,[SP,#0x10]
    0x11eaec MOV  X0,X19            ; estimator
    0x11eaf0 MOV  X1,X20            ; allocated receiver
    0x11eaf4 BL   0x122fcc

The solver loads its receiver, passes the original
estimator-owned +0xf8 pair-vector address in X1, then
invokes receiver virtual method offset +0x18:

    0x122fe4 MOV  X22,X0
    0x122ff0 MOV  X21,X1
    0x123000 LDR  X8,[X21]
    0x12300c ADD  X1,X22,#0xf8
    0x123010 MOV  X0,X21
    0x123018 LDR  X8,[X8,#0x18]
    0x123020 BLR  X8

Vtable pointer = 0x3fdf88; dispatch slot = 0x3fdfa0.
Original ELF R_AARCH64_RELATIVE relocation type 1027 at
0x3fdfa0 has original relocation addend 0x1287c0.
The concrete original virtual target is therefore
**0x1287c0**, FDE **0x1287c0–0x129b50** with **1252
source ARM64 instructions**. This removes the unknown
receiver-pointer target of checkpoint347. Exact instructions
and all 121 direct/indirect native callsites within the
target are recorded in the artifact JSON; this is STATIC
function discovery, not real solver execution.

## Original solver's pair-record eligibility gate

Original 0x1287c0 receives X1=estimator+0xf8 and iterates
the original 128-byte source pair vector:

    0x128b10 LDP  X21,X8,[X25]
    0x128b20 CMP  X20,X8,ASR #7
    0x128b28 ADD  X26,X21,X20,LSL #7  ; pair index * 128
    0x128b2c MOV  X0,X26
    0x128b30 BL   0x31701c             ; native status predicate
    0x128b34 TBZ  W0,#0,#0x128b0c     ; skip excluded pair
    0x128b38 LDPSW X23,X22,[X26,#0x44] ; signed endpoints

The original predicate is a seven-instruction FDE
0x31701c–0x317038:

    0x31701c LDR  W9,[X0,#0x40]    ; full original u32 pair status
    0x317020 MOV  W8,#0x6a1
    0x317024 CMP  W9,#0xb
    0x317028 LSR  W8,W8,W9
    0x31702c CSET W10,LO
    0x317030 AND  W0,W10,W8
    0x317034 RET

Exact eligible source statuses:
**{0, 5, 7, 9, 10}**.
All other full u32 values, including status6, 11, 31,
32, 0x80000000, 0xffffffff, are excluded.

Original rule:
    status <= 10 && ((0x6a1u32 >> status) & 1) != 0

This matches the mask observed earlier in the original
graph status6 mutation and graph edge eligibility, but
now the SAME predicate is verified as the actual
solver's direct per-pair filter. One crucial consequence:
an AddImage-produced status5 pair CAN enter this solver
path; a graph-marked status6 pair CANNOT. This does not
establish a later transition from 5 to status0.

## Native execution boundary

The original 0x31701c..0x317034 instructions were executed
unmodified with Unicorn against **34 distinct synthetic
full-u32 statuses**, including every status 0..19,
bit/word boundaries, large unsigned values and high-bit
statuses. Each case executes all seven original instructions,
returns W0=0/1 as pinned, and leaves all 128 input record
bytes byte-for-byte unchanged.

The original virtual target 0x1287c0 itself is NOT yet
source-executed with a real model and original solver
dependencies. The original fragment at 0x12955c performs
STR XZR,[X8,#0x40], but tracing its preceding
0x1294a0 and 0x1294b8 register provenance shows X8
addresses **a stack-local structure** (SP+0x238),
not an estimator 128-byte record. Do NOT interpret it
as native pair.status=0.

Actual Ceres optimization, camera matcher/RANSAC/refit,
intervening status transitions, FOV estimation and
device/pixel output remain unverified.

## Port and next

PhotosphereCleanroom/src/native_solver_pair_eligibility.rs
is an isolated, pure, source-backed Rust model of the
actual original 0x31701c full-u32 mask and solver's
bit0 branch at 0x128b34. It receives a native-safe
owned Rust NativeFovOutputRecord and does not alter its
status, score, endpoints or C++ nested-vector ownership.

Fixture: tests/fixtures/native_original_solver_pair_eligibility_348.json
and focused/full Rust regressions compare all native
source 34 statuses and prior original 15 graph-produced
cases in public Playground CI.

NEXT original research target is to execute the
concrete virtual receiver 0x1287c0 on a bounded
realistic native model/pair setup, follow its eligible
status5 path, and trace all instructions that could
assign successful pair status0; no fabricated mapping
will be added before this is proven.

All Actions ONLY in public Persie0/Playground. Private
repos checked out read-only SHA-pinned using
secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN ||
secrets.GH_RELEASE_TOKEN. No proprietary native
APK/ELF committed or archived.
