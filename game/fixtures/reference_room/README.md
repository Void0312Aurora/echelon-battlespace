# Reference-room visual fixture — import slice

This is a first bounded M0-D fixture increment, not a finished visual
prototype. It instantiates the original
[foundation room](<../../scenes/foundation_room.tscn>) and one original low-poly
[lamp model](<lamp.glb>), intended to establish Blender-to-Godot interchange
with no external asset dependencies. The maintained
[editable source and terms](<../../../assets/source/reference_room/README.md>)
describe the production input. The GLB import sidecar is source configuration;
Godot's generated cache is ignored.

With the pinned stock Godot version and
[development setup](<../../../docs/guides/godot-development.md>), run:

```sh
godot --headless --path game --editor --import --quit
godot --headless --path game --quit-after 3 res://fixtures/reference_room/import_slice.tscn
godot --path game res://fixtures/reference_room/import_slice.tscn
```

The second invocation must exit 0, emit
`BATTLESPACE_REFERENCE_IMPORT_READY`, and report no engine or script errors.
The import slice verifies each of the three named parts has a mesh surface and
a material. This is an import/load check, not a judgement of orientation,
surface appearance, animation, interaction, graphics or performance.
Use the third command in a real graphics session for visual inspection;
future visual acceptance will record actual captures and settings. Keep other
slices independently runnable as they are implemented.

Known limit: the initial lamp only contains ordinary static glTF materials.
Stylized shader/texture, simple animation, camera/UI and performance slices
remain subsequent M0-D work.
