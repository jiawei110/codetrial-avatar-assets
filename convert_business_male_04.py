import bpy
from mathutils import Vector
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "source/Business_Male_04"
OUTPUT = ROOT / "output"
RESIZED_TEXTURES = OUTPUT / "textures"
OUTPUT_BLEND = OUTPUT / "jim-business-male-04-upperbody-v2.blend"
OUTPUT_VRM = OUTPUT / "jim-business-male-04-upperbody-v2.vrm"
MESH_NAME = "m015_hipoly_81_bones"
ARMATURE_NAME = "Bip01"
AA = "AA_VI_10_aa"


OUTPUT.mkdir(parents=True, exist_ok=True)
RESIZED_TEXTURES.mkdir(parents=True, exist_ok=True)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.fbx(
    filepath=str(SOURCE / "Export/Business_Male_04_facial.fbx"),
    automatic_bone_orientation=False,
)
bpy.ops.preferences.addon_enable(module="bl_ext.user_default.vrm")

mesh_object = bpy.data.objects[MESH_NAME]
armature = bpy.data.objects[ARMATURE_NAME]

# Relink the FBX's Windows authoring paths to the exact pinned source files.
for image in bpy.data.images:
    name = Path(image.filepath.replace("\\", "/")).name
    candidate = SOURCE / "Textures" / name
    if candidate.exists():
        image.filepath = str(candidate)
        image.reload()

# CodeTrial uses only these expression channels. Removing the research morph
# catalogue keeps the exported GLB small without changing the base geometry.
kept_shape_keys = {
    "Basis",
    AA,
    "AK_09_EyeBlinkLeft",
    "AK_10_EyeBlinkRight",
    "AK_44_MouthSmileLeft",
    "AK_45_MouthSmileRight",
    "AU_41_LidDroop",
}
if mesh_object.data.shape_keys:
    for key_block in reversed(mesh_object.data.shape_keys.key_blocks[:]):
        if key_block.name not in kept_shape_keys:
            mesh_object.shape_key_remove(key_block)

# Preserve the full humanoid skeleton but remove render geometry below the
# waist, which the fixed CodeTrial portrait camera never exposes.
triangle_count_before = sum(
    max(0, len(polygon.vertices) - 2) for polygon in mesh_object.data.polygons
)
bpy.ops.object.select_all(action="DESELECT")
mesh_object.select_set(True)
bpy.context.view_layer.objects.active = mesh_object
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="DESELECT")
bpy.ops.object.mode_set(mode="OBJECT")
for vertex in mesh_object.data.vertices:
    vertex.select = (mesh_object.matrix_world @ vertex.co).z < 0.90
removed_vertices = sum(vertex.select for vertex in mesh_object.data.vertices)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.delete(type="VERT")
bpy.ops.object.mode_set(mode="OBJECT")
triangle_count_after = sum(
    max(0, len(polygon.vertices) - 2) for polygon in mesh_object.data.polygons
)
print(
    "CROPPED_LOWER_BODY",
    removed_vertices,
    triangle_count_before,
    triangle_count_after,
)

# Resize authoring textures deterministically. The final model uses the two
# colour atlases; normal/specular sources remain part of the provenance record
# but are disconnected below because they make this older scan look harsh in
# CodeTrial's fixed browser lighting.
for image_index, image in enumerate(bpy.data.images):
    if image.source != "FILE":
        continue
    try:
        image.reload()
        _ = image.pixels[0]
    except RuntimeError:
        continue
    if not image.has_data:
        continue
    width, height = image.size[:]
    if max(width, height) > 1024:
        scale = 1024 / max(width, height)
        image.scale(max(1, round(width * scale)), max(1, round(height * scale)))
    resized_path = RESIZED_TEXTURES / f"image-{image_index}.png"
    image.file_format = "PNG"
    image.filepath_raw = str(resized_path)
    image.save()
    image.filepath = str(resized_path)
    image.reload()

# Soften the photogrammetry response without repainting the face or clothes.
material_values = {
    "m015_body": {"Metallic": 0.0, "Roughness": 0.74, "Specular IOR Level": 0.30},
    "m015_head": {"Metallic": 0.0, "Roughness": 0.56, "Specular IOR Level": 0.28},
}
for material_name, values in material_values.items():
    material = bpy.data.materials[material_name]
    principled = next(
        node for node in material.node_tree.nodes if node.type == "BSDF_PRINCIPLED"
    )
    for socket_name in ("Normal", "Specular IOR Level"):
        socket = principled.inputs.get(socket_name)
        if socket and socket.is_linked:
            for link in list(socket.links):
                material.node_tree.links.remove(link)
    for socket_name, value in values.items():
        principled.inputs[socket_name].default_value = value

# Retain the source morph's jaw motion, reduce its vertical exaggeration, and
# widen/soften the lips so the result does not become a circular black hole.
keys = mesh_object.data.shape_keys.key_blocks
basis = keys["Basis"]
aa = keys[AA]
original = [point.co.copy() for point in aa.data]


def group_weight(group_name, index):
    group = mesh_object.vertex_groups[group_name]
    try:
        return group.weight(index)
    except RuntimeError:
        return 0.0


for index, (base_point, original_point) in enumerate(zip(basis.data, original)):
    delta = (original_point - base_point.co) * 0.58
    left_corner = group_weight("Bip01 LMouthCorner", index)
    right_corner = group_weight("Bip01 RMouthCorner", index)
    left_cheek = group_weight("Bip01 LCheek", index)
    right_cheek = group_weight("Bip01 RCheek", index)
    left_masseter = group_weight("Bip01 LMasseter", index)
    right_masseter = group_weight("Bip01 RMasseter", index)
    tongue = group_weight("Bip01 MTongue", index)
    upper_lip = max(
        group_weight("Bip01 MUpperLip", index),
        group_weight("Bip01 LUpperlip", index),
        group_weight("Bip01 RUpperlip", index),
    )
    lower_lip = max(
        group_weight("Bip01 MBottomLip", index),
        group_weight("Bip01 LMouthBottom", index),
        group_weight("Bip01 RMouthBottom", index),
    )
    corner = max(left_corner, right_corner)
    cheek = max(left_cheek, right_cheek)
    masseter = max(left_masseter, right_masseter)
    delta += Vector(
        (-0.55 * left_corner + 0.55 * right_corner, 0.0, 0.09 * corner)
    )
    delta += Vector(
        (-0.10 * left_cheek + 0.10 * right_cheek, 0.0, 0.045 * cheek)
    )
    delta += Vector(
        (-0.035 * left_masseter + 0.035 * right_masseter, 0.0, 0.025 * masseter)
    )
    lip = max(upper_lip, lower_lip, corner)
    if base_point.co.x < -0.02:
        delta.x -= 0.13 * lip
    elif base_point.co.x > 0.02:
        delta.x += 0.13 * lip
    delta.z += 0.10 * upper_lip
    delta.y -= 0.24 * tongue
    if base_point.co.x < -0.02:
        delta.x -= 0.05 * tongue
    elif base_point.co.x > 0.02:
        delta.x += 0.05 * tongue
    aa.data[index].co = base_point.co + delta

# VRM 1.0 requires legs in the humanoid even though their mesh is not visible.
extension = armature.data.vrm_addon_extension
extension.spec_version = "1.0"
bpy.context.view_layer.objects.active = armature
armature.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
pelvis = armature.data.edit_bones["Bip01 Pelvis"]
for thigh_name in ("Bip01 L Thigh", "Bip01 R Thigh"):
    thigh = armature.data.edit_bones[thigh_name]
    thigh.use_connect = False
    thigh.parent = pelvis
upper_chest = armature.data.edit_bones["Bip01 Spine2"]
for clavicle_name in ("Bip01 L Clavicle", "Bip01 R Clavicle"):
    clavicle = armature.data.edit_bones[clavicle_name]
    clavicle.use_connect = False
    clavicle.parent = upper_chest
bpy.ops.object.mode_set(mode="OBJECT")

human_bones = extension.vrm1.humanoid.human_bones
bone_map = {
    "hips": "Bip01 Pelvis",
    "spine": "Bip01 Spine",
    "chest": "Bip01 Spine1",
    "upper_chest": "Bip01 Spine2",
    "neck": "Bip01 Neck",
    "head": "Bip01 Head",
    "left_eye": "Bip01 LEye",
    "right_eye": "Bip01 REye",
    "left_shoulder": "Bip01 L Clavicle",
    "left_upper_arm": "Bip01 L UpperArm",
    "left_lower_arm": "Bip01 L Forearm",
    "left_hand": "Bip01 L Hand",
    "right_shoulder": "Bip01 R Clavicle",
    "right_upper_arm": "Bip01 R UpperArm",
    "right_lower_arm": "Bip01 R Forearm",
    "right_hand": "Bip01 R Hand",
    "left_upper_leg": "Bip01 L Thigh",
    "left_lower_leg": "Bip01 L Calf",
    "left_foot": "Bip01 L Foot",
    "left_toes": "Bip01 L Toe0",
    "right_upper_leg": "Bip01 R Thigh",
    "right_lower_leg": "Bip01 R Calf",
    "right_foot": "Bip01 R Foot",
    "right_toes": "Bip01 R Toe0",
}
for vrm_name, blender_name in bone_map.items():
    getattr(human_bones, vrm_name).node.bone_name = blender_name

meta = extension.vrm1.meta
meta.vrm_name = "Jim interviewer candidate"
meta.version = "0.2.0-poc"
meta.authors.clear()
meta.authors.add().value = "Microsoft Rocketbox"
meta.authors.add().value = "jiawei110 (VRM conversion)"
meta.copyright_information = "Copyright (c) 2020 Microsoft"
meta.contact_information = "https://github.com/jiawei110"
meta.references.clear()
meta.references.add().value = (
    "https://github.com/microsoft/Microsoft-Rocketbox/tree/"
    "0943055db6ec570bcef9f2c8b41c9e5467c808f9/Assets/Avatars/Professions/"
    "Business_Male_04"
)
meta.third_party_licenses = "Microsoft Rocketbox Avatar Library, MIT License"
meta.avatar_permission = "everyone"
meta.allow_excessively_violent_usage = True
meta.allow_excessively_sexual_usage = True
meta.commercial_usage = "corporation"
meta.allow_political_or_religious_usage = True
meta.allow_antisocial_or_hate_usage = True
meta.credit_notation = "required"
meta.allow_redistribution = True
meta.modification = "allowModificationRedistribution"
meta.other_license_url = (
    "https://github.com/microsoft/Microsoft-Rocketbox/blob/"
    "0943055db6ec570bcef9f2c8b41c9e5467c808f9/LICENSE.md"
)

expressions = extension.vrm1.expressions
expressions.fill_missing_expression_names()


def bind(expression, bindings):
    expression.morph_target_binds.clear()
    for key_name, weight in bindings:
        morph = expression.morph_target_binds.add()
        morph.node.mesh_object_name = mesh_object.name
        morph.index = key_name
        morph.weight = weight


preset = expressions.preset
bind(preset.aa, [(AA, 1.0)])
bind(
    preset.blink,
    [("AK_09_EyeBlinkLeft", 1.0), ("AK_10_EyeBlinkRight", 1.0)],
)
bind(preset.blink_left, [("AK_09_EyeBlinkLeft", 1.0)])
bind(preset.blink_right, [("AK_10_EyeBlinkRight", 1.0)])
bind(
    preset.happy,
    [("AK_44_MouthSmileLeft", 0.55), ("AK_45_MouthSmileRight", 0.55)],
)
bind(
    preset.relaxed,
    [
        ("AK_44_MouthSmileLeft", 0.12),
        ("AK_45_MouthSmileRight", 0.12),
        ("AU_41_LidDroop", 0.08),
    ],
)
bind(preset.neutral, [])

bpy.ops.object.select_all(action="DESELECT")
for obj in (armature, mesh_object):
    obj.select_set(True)
bpy.context.view_layer.objects.active = armature

bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT_BLEND))
result = bpy.ops.export_scene.vrm(
    filepath=str(OUTPUT_VRM),
    armature_object_name=armature.name,
    export_only_selections=True,
    export_invisibles=False,
    export_lights=False,
    export_gltf_animations=False,
    export_try_sparse_sk=True,
    ignore_warning=True,
)
if result != {"FINISHED"}:
    raise RuntimeError(f"VRM export failed: {result}")
print("EXPORTED", OUTPUT_VRM, OUTPUT_VRM.stat().st_size)
