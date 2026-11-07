# Checkpoint345 — original finalizer owns graph; producer → graph → FOV copy → FOV gate

Original Google Camera 8.8.225.510547499.09 ARM64 liblightcycle.so
SHA256 878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1.

## Source-original verified natural finalizer graph call

[Public Playground run #42327087363](https://github.com/Persie0/Playground/actions/runs/42327087363)
PASSED **15 original ARM64 cases, 22 exact opcode pins**.
The same workflow independently passed an executable ELF .text direct
BL/B call survey: **11 named targets, 13 total direct callsites**.

The original finalizer is the ONLY direct ARM64 BL caller to
graph 0x3172a4 within the scanned source ELF .text. Its owner
is the original AlignmentEstimator finalizer function FDE
0x11e87c–0x11ec84. The native original code says:

    0x11e91c cbz  w0, #0x11eaa4     # if preceding virtual result nonzero
    0x11e920 add  x22, x19, #0xf8  # estimator+0xf8
    0x11e924 mov  w21, w0
    0x11e928 fmov s0, #10.00000000
    0x11e92c mov  x0, x22
    0x11e930 bl   #0x3172a4
    0x11e934 ...                    # graph returns here

Therefore graph +0x00 is estimator+0xf8 128-byte PAIR vector
header. Graph +0x18/+0x30/+0x48 ARE estimator
+0x110/+0x128/+0x140; the three graph-owned auxiliary vector
headers are NOT separate temporary graph object fields.
Graph +0x18 is the 24-byte node / C++ ordered-tree-header
vector studied in checkpoint340; graph +0x30 is the
12-byte pair-record-index triangle triple vector; +0x48 is
the distinct 12-byte image-vertex-index triple vector.

**Correction:** checkpoint344's test-only separately allocated
graph header was a sound way to test source pair-byte mutation
with a shared data buffer, but its stated natural ownership
conclusion ("these aux vectors MUST NOT alias estimator
members") was FALSE. This checkpoint corrects both repository
documentation and the Rust compatibility model commentary.

### New original source execution

A single Unicorn VM carries ORIGINAL 128-byte pair records:
1. Original AddImage 0x11de1c..0x11de4c executes constructor
   0x316e24, status 10→5 patch and 0x3171cc append/growth,
   with synthetic input camera matrices and indices.
2. Source original finalizer **0x11e920..0x11e934** executes
   the exact natural graph call via BL 0x3172a4, with
   X19=estimator and W0=1 test-supplied preceding virtual
   result. Graph operates DIRECTLY on estimator+0xf8
   object and mutates same original 128-byte records,
   original estimator+0x110 node/tree array and two
   estimator+0x128/+0x140 triplet vectors. Threshold is
   SOURCE ORIGINAL 10.0f, not an arbitrary harness value.
3. Original finalizer 0x11ec00..0x11ec18 copies original
   estimator+0xf8 pair vector into separately owned
   FOV-owner+0x48 through real source 0x124098.
4. A later source original FOV post-registration caller
   0xf10c8 (native source TBZ W0 at 0xf10cc),
   invoked with TEST-SUPPLIED registration return W0=1,
   consumes the SAME original copied FOV-owned pair buffer,
   invokes entire original 0x318770 collector requesting
   image index 0, and executes native all-zero status gate
   through accepted PC 0xf1178 or rejected PC 0xf12a0.
   Source virtual model getter (+0x20 and +0x40) is a stub,
   returning synthetic binary32 72.25 when accepted.
5. The triangle_z30 case additionally executes original
   caller on W0=0 and verifies 0xf11e0 failure short-circuit
   with zero collector and zero getter calls, without
   modifying the already source-created pair records.

### Observed original ARM64 gate results

Of 15 complete synthetic graph/FOV handoffs:
- **13 rejected**: requested image index 0 selects one or more
  AddImage-created status5 or graph-marked status6 records.
  All-zero gate fails at original 0xf12a0, no getter is run.
- **2 accepted**: empty graph and sparse image indices (2,5,8)
  produce zero records matching requested index 0. The
  all-zero gate accepts vacuously and runs test-only model
  getter (f32 bits 0x42908000). This is NOT evidence real
  registration succeeds without pairs.
- Source compares all selected u32 status and endpoints and
  original candidate/mark count and pair-score field values.
- Full original source finalizer graph entry/return and source
  post-registration collector/gate calls execute on one
  source-produced estimator/FOV memory setup.

**Important outstanding phase distinction**: the actual
0xf1d48 registration producer/optimizer is NOT executed in
this source harness. Its W0 bit is test-controlled and its
intervening model/status updates are not observed. Thus the
13 rejections DO NOT prove real successful registration
always fails; additional real-camera and Ceres stages could
change/replace statuses. Do not forcibly convert 5/6 to 0
in the port without source evidence.

## App parity module

PhotosphereCleanroom/src/native_finalizer_fov_gate.rs composes
checkpoint344 original pair producer → native graph → FOV
transfer and checkpoint332 verified post-registration collector
and status gate. The logical source graph threshold is fixed
at exactly **10.0f**. Only original ARM64 scorer float32
result words are supplied as test-oracle inputs. No Rust
bit-exact native scorer is claimed.

App fixture tests/fixtures/native_original_finalizer_fov_gate_345.json
contains 15 compact native outcomes with source real graph pair
and image triples, original status6 winner IDs, final native
status/score words, postcollector selected status and indices,
native accept/reject PC and returned synthetic getter bits.
All rows are independently compared against archived original
source JSON in public Playground; focused and full Rust
regressions run after.

The Rust module remains intentionally isolated from live
production stitching/FOV optimizer. The source experiment uses
synthetic camera matrices, test-supplied intermediate virtual
return, stubbed Android Bionic malloc/free/memcpy/memmove/
memset/acosf/sinf and opaque C++ member copy, and stubbed
virtual FOV getter. No actual image matcher/RANSAC/refit,
Ceres optimization, source Bionic numeric behavior, real
capture/output, seam provenance or device pixel parity.

## Next

Trace intervening finalizer optimization after source
0x11e934 and original registration producer before 0xf10c8,
especially any statuses being converted to zero. Confirm
full source-owned estimator+0x110/+0x128/+0x140 auxiliary
copy to FOV owner+0x60/+0x78/+0x90, including native tree
ownership. Then actual image-derived AddImage/RANSAC and
device pixel comparison.

All Actions run **exclusively** in public Persie0/Playground,
read-only SHA-pinned checkout using
secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN ||
secrets.GH_RELEASE_TOKEN. The proprietary original APK/ELF is
never committed nor archived.
