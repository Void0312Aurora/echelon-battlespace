"""Original neutral reference lamp: regenerate the Blender/glTF interchange sample."""
# SPDX-License-Identifier: Apache-2.0
import argparse
from pathlib import Path
import sys

import bpy


def material(name, color):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    node = mat.node_tree.nodes.get("Principled BSDF")
    node.inputs["Base Color"].default_value = (*color, 1.0)
    node.inputs["Roughness"].default_value = 0.85
    return mat


def finish(name, material):
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(material)
    for poly in obj.data.polygons:
        poly.use_smooth = False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    metal = material("Muted teal", (0.16, 0.37, 0.36))
    shade = material("Warm cream", (0.8, 0.64, 0.39))
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.25, depth=0.08,
                                        location=(0, 0, 0.04))
    finish("LampBase", metal)
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.035, depth=0.58,
                                        location=(0, 0, 0.37))
    finish("LampStem", metal)
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.25, radius2=0.12,
                                    depth=0.26, location=(0, 0, 0.76))
    finish("LampShade", shade)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result = bpy.ops.export_scene.gltf(filepath=str(args.output.resolve()), export_format="GLB",
                             export_yup=True, export_animations=False, export_cameras=False,
                             export_lights=False)
    if result != {"FINISHED"} or not args.output.is_file() or not args.output.stat().st_size:
        raise RuntimeError("GLB export did not finish")
    print("BATTLESPACE_REFERENCE_LAMP_EXPORTED")


if __name__ == "__main__":
    main()
