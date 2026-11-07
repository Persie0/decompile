# Checkpoint 344 — source-original AddImage pair producer → complete graph → FOV copy

Original Google Camera 8.8.225 ARM64 liblightcycle.so SHA256:
878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1

## One-memory original ARM64 experiment

[Public Playground run #42325179076](https://github.com/Persie0/Playground/actions/runs/42325179076)
**PASSED 15/15 native cases, 14 exact opcode pins**.

Unmodified original instructions execute all the following in ONE
Unicorn memory; the harness never overwrites or reconstructs a
128-byte pair record between phases:

1. For each synthetic camera pair, original AddImage instructions
   0x11de1c..0x11de4c call original constructor 0x316e24,
   set full u32 status 10 → 5 and append via original 0x3171cc
   into estimator+0xf8 source vector, including source vector growth.
2. A DISTINCT temporary graph object borrows estimator+0xf8
   PAIR BUFFER pointers in its first 24 bytes. Original
   0x3172a4, 0x317b28/0x318354 graph preparation, 0x318084/
   0xf4b7c numerical scorer, candidate/cohort and status6
   writer modify the exactly same estimator-owned pair bytes.
3. Original finalizer 0x11ec00..0x11ec18 reads estimator+0x270
   owner and estimator+0xf8 pair source and calls original
   0x124098 deep-copy assignment into independently owned
   FOV-owner+0x48 pair buffer. Original estimator data are
   unchanged by this last copy.

### Critical structural correction — superseded by checkpoint345

Checkpoint344's test harness constructed a DISTINCT synthetic
graph header pointing to the estimator's original pair buffer.
This experiment correctly tested the 128-byte pair payload
mutation and final FOV deep-copy, but its inference that graph
+0x18/+0x30/+0x48 were not estimator member vectors was WRONG.

[Checkpoint345 original full finalizer call and FOV gate
#42327087363](https://github.com/Persie0/Playground/actions/runs/42327087363)
executes original 0x11e920 ADD X22,X19,#0xf8;
0x11e928 FMOV S0,#10; 0x11e92c MOV X0,X22;
0x11e930 BL #0x3172a4; and the graph's original return
to 0x11e934. Therefore graph +0x18/+0x30/+0x48 ARE
estimator+0x110/+0x128/+0x140 respectively. These are
original node/tree header, pair-triplet and image-triplet
vector owners. The native graph function modifies them
as part of the estimator object. A distinct synthetic
graph header must not be substituted when modeling its
natural finalizer ownership.

Checkpoint344 remains a valid bounded SAME-PAIR-BUFFER source
experiment; checkpoint345 corrects its parent object model
and directly source-executes the real finalizer graph call.

### Source input cases

Empty/single/chain, identity triangle, 30-degree triangle,
40-degree threshold rejection, rotated cameras, reversed
pair source order, duplicate eligible edge, overlapping
and disjoint triangle groups, one subthreshold group,
four-vertex clique and sparse image vertex IDs (2,5,8).

All 15 pass source original graph vertex and pair-index triple
vectors, source native score words, candidates, exact original
status6 writes and final FOV-owned status/score copies.

Noteworthy:
- Four-vertex clique with four accepted triangles marks
  pair IDs [0,1,3] rather than all candidates' first edges.
- Two disjoint triangles mark source pair indices [0,3].
- Overlapping source triangles choose a previously status6
  record again but the second pass does NOT double-mark it.

## Explicit scope

The two camera matrices and image indices for each pair are
SYNTHETIC, injected directly at original AddImage pair creator.
The three source phases are manually joined at their natural
ABI window boundaries, not called as one real AddImage execution.
No original image capture, original descriptor matcher/RANSAC,
random sampler, Ceres solve, native FOV optimizer or pixel output.

Imported Bionic malloc/free/memcpy/memmove/memset/acosf/sinf
and opaque C++ member copy are test-only ABI stubs.
Actual Bionic library numerical behavior, device camera
intrinsics, FOV zero-status eligibility gate, seam provenance
and Android device output are not established.

## App-side parity tests

PhotosphereCleanroom/src/native_producer_graph_fov.rs
composes already source-backed original pair creator/append,
full native graph selection and separately owned FOV copy.
It consumes original ARM64 scorer f32 result BITS as test
inputs, so Rust numeric scorer bit-exact parity is NOT
claimed. The model stays isolated from production stitching.

PhotosphereCleanroom/tests/fixtures/native_original_producer_graph_fov_344.json
contains 15 compact native oracle rows. Public Playground
differential CI independently compares every row to the
source ARM64 artifact before focused and full Rust tests.

## Remaining parity work

Determine natural source AddImage graph-temporary construction,
real image-backed registration and RANSAC/refit path, native
Ceres calibration, FOV status gate and device-level panorama
pixels. Source-owned auxiliary 24-byte tree producer is also
unverified.

All GitHub Actions run only in public Persie0/Playground,
with SHA-pinned read-only private checkout and approved
secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN ||
secrets.GH_RELEASE_TOKEN fallback. No proprietary original
APK/ELF is committed or archived.
