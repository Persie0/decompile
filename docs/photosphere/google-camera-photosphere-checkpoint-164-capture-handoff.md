# Photo Sphere checkpoint 164: capture ownership transfer into the render queue

Date: 2026-10-20. Original APK/ELF hashes match checkpoints 160–163.

Successful public analysis: [Playground run 39462995062](https://github.com/Persie0/Playground/actions/runs/39462995062). [Reproduction script](https://github.com/Persie0/Playground/blob/main/scripts/photosphere_manager_164.py). This is static decoding of the hash-verified original; no real device was executed.

Addresses are raw ELF virtual addresses.

## 1. Complete the queued receiver's producer chain

The reset/capture-creation helper at `0xed84c` calls manager virtual +0x10 at `0xed924`. Checkpoint 161 identifies its concrete implementation as `0x10f0fc`, which calls builder factory `0x10f310`.

That builder factory:
- installs CaptureSessionBuilderImpl vptr `0x3fd478`;
- calls SessionImpl constructor `0x11a204` at `0x10f3cc`;
- stores the returned SessionImpl pointer at builder +0x38 at `0x10f3d8`.

The reset helper stores this builder in the capture global through `0xed938`. The GOT relocation at `0x412030` resolves to capture-global address `0x4170d0`.

## 2. Borrowed access and ownership-taking access are different methods

| Builder virtual slot | Native target | Proven behavior |
| --- | --- | --- |
| +0x98 | 0x1100fc | Returns the pointer at builder +0x38 without clearing it |
| +0xa0 | 0x110104 | Reads builder +0x38, clears that field, and returns the previous pointer on its normal non-null path |

The +0xa0 method brackets the normal transfer with the same synchronization-helper calls used by the session/queue code. A null source pointer reaches the native check/fatal-report path; it is not a second valid transfer.

This is an ownership handoff, not a cloned or merely borrowed capture session.

## 3. FinishCapture forwards that exact SessionImpl into the queue record

JNI FinishCapture:
1. Loads the capture builder from global `0x4170d0`.
2. Calls builder +0xa0 at `0xee4d8`.
3. Retains the returned SessionImpl pointer in x21 at `0xee4dc`.
4. Passes it as x1 to manager +0x18 at `0xee4fc..0xee508`.

Concrete manager method `0x10f270` preserves incoming x1 in x21 at `0x10f280`, then forwards it as x4 to the owned queue +0x10 at `0x10f2b0..0x10f2b8`.

Queue method `0x118d54` preserves incoming x4 at `0x118d78` and stores it at pending-record offset zero at `0x118da4`, as shown in checkpoint 162. The worker later reads this same offset-zero receiver.

Consequently the worker's +0x80 call in checkpoint 163 is now tied all the way back to the SessionImpl created for capture: constructor → builder ownership field → consuming FinishCapture handoff → manager → queue record → worker. That SessionImpl returns its FilePathSessionStorage at +0x80, which is cloned and passed to the proven post-render writer.

This removes the remaining producer assumption from the typed writer proof. It does not establish ordering for every exceptional or restored-session path.

## 4. Decode the exact yaw multiplier

The original 64-bit double at raw `0x618d0` is:

`57.29577951308232`

This is the radians-to-degrees multiplier used by post-render helper `0x119ff0`. Its recorded arithmetic is:

`int32_toward_zero(double(input_float32) * 57.29577951308232)`

The result is stored in the field emitted as `yaw_correction_deg`. Preserve the float32 input quantization, double multiplication and integer truncation if reproducing this metadata conversion. This value does not determine the physical camera calibration or the original producer of every optional heading field.

## Application contract

A future platform-level FinishCapture implementation should consume its active capture session and transfer it to the render queue. Reading a current session for status and taking ownership for finalization are separate operations. The standalone Rust engine and bindings do not by themselves establish that the complete Android/iOS camera lifecycle follows this contract.

Remaining work is still the explicitly tracked app/device/numerical parity backlog, rather than an unproven normal-path metadata-writer receiver.
