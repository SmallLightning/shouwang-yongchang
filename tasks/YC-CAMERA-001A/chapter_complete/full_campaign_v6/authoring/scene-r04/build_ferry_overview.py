"""Bake compact seated silhouettes from the finished ferry clips for the tactical overview."""
from pathlib import Path
import sys

import bpy


def reduce(root, role):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(root / f"{role}.glb"))
    armature, = (obj for obj in bpy.context.scene.objects if obj.type == "ARMATURE")
    mesh, = (obj for obj in bpy.context.scene.objects
             if obj.type == "MESH" and obj.find_armature() == armature)
    bpy.context.view_layer.objects.active = mesh

    before = len(mesh.data.polygons)
    modifier = mesh.modifiers.new("Tactical silhouette", "DECIMATE")
    modifier.ratio = .18
    bpy.ops.object.modifier_move_up(modifier=modifier.name)
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    assert len(mesh.data.polygons) < before * .33
    assert armature.animation_data.action.name == "RowSweep"

    bpy.ops.export_scene.gltf(
        filepath=str(root / f"{role}-overview.glb"),
        export_format="GLB",
        export_animation_mode="ACTIVE_ACTIONS",
        export_image_format="AUTO",
        export_materials="EXPORT",
        use_visible=True,
    )
    print(f"{role} tactical rower polygons {before} -> {len(mesh.data.polygons)}")


if __name__ == "__main__":
    folder = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
    for variant in ("pilot", "raider"):
        reduce(folder, variant)
