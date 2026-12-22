# Reference-room asset sources

This original neutral geometric lamp is a public, purpose-made game test
asset. The editable procedural source is [build_lamp.py](<build_lamp.py>)
(Apache-2.0 software); its resulting project-owned model is CC0 1.0 under
the [accepted licensing scope](<../../../docs/decisions/product-engineering-baseline.md#licensing-and-asset-scope>).
No imported model, textures or third-party reference are used.

The production interchange sample is
[the GLB](<../../../game/fixtures/reference_room/lamp.glb>), exported with
Blender 4.3.2 and Khronos glTF Blender I/O v4.3.47, glTF 2.0, Y-up,
uncompressed mesh with two simple material slots. The mesh is generated from
three named low-poly primitives; the asset is not a production style or
interchange framework.

From the repository root:

```sh
blender -b --factory-startup --python-exit-code 1 --python assets/source/reference_room/build_lamp.py -- --output game/fixtures/reference_room/lamp.glb
```

Inspect the exporter exit, GLB contents and engine import rather than relying
on the operator's output alone. Draco compression is not used or needed; the
local exporter reported the optional compressor unavailable. No external
textures or animation data are included in this first sample.

## Surface pattern

The original [surface pattern](<../../../game/fixtures/reference_room/surface_pattern.png>)
is a 32×32 RGB PNG with a broad muted band (CC0 1.0 on the asset).
[build_surface_pattern.py](<build_surface_pattern.py>) is its editable
Apache-2.0 procedural source, using Python 3.12 standard-library PNG encoding.
It requires no external image/reference.

```sh
python -B assets/source/reference_room/build_surface_pattern.py --output game/fixtures/reference_room/surface_pattern.png
```

The material slice consumes the imported PNG through a Godot shader sampler.
