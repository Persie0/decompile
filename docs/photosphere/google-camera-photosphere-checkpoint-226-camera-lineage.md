# Checkpoint 226 — original null-correction camera session lineage

The original ARM64 camera constructor, clones, image-dimension resizing,
estimator width normalization, StandardRosette clone and finalizer
prototype operations were **executed in their statically mapped order**
for six synthetic decoded image shapes. This does not execute the
original entire AddImage or finalizer functions.

- [Full call-edge evidence, addresses and limitations](../../research/photosphere/checkpoint226/live-camera-lineage.md)
- [Original ARM64 recorded states, tangent calls and pixel outputs](../../research/photosphere/checkpoint226/native-live-camera-lineage.json)
- [Public original-code execution](https://github.com/Persie0/Playground/actions/runs/40872896706)

The native corpus contains 59 camera states / 531 nine-word
state entries. The Rust helper is explicitly limited to fresh
null-correction cameras and cannot be silently applied to imported
photos: source FOV and correction history are not persisted.
