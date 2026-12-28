"""Turn a one-mesh, boneless R6 .blend into the GLB layout that build.py reads.

blender -b --factory-startup --python-exit-code 1 -P convert_rig.py -- in.blend out.glb

The mesh needs one vertex group per body part: Torso, Head, Left Arm, Right Arm,
Left Leg, Right Leg. Standard R6 proportions, facing -Y.
"""
import sys
import bpy, bmesh
from mathutils import Matrix, Vector

src, out = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=src, load_ui=False, use_scripts=False)

# vertex group -> (bone, joint, bone tip), with the hips at z=0
PARTS = {
    'Torso': ('Torso_00', (0, 0, 0), (0, 0, 2)),
    'Head': ('Head_01', (0, 0, 2), (0, 0, 3.1)),
    'Left Arm': ('Left Arm_02', (1, 0, 1.5), (1.5, 0, 0)),
    'Right Arm': ('Right Arm_03', (-1, 0, 1.5), (-1.5, 0, 0)),
    'Left Leg': ('Left Leg_04', (.5, 0, 0), (.5, 0, -2)),
    'Right Leg': ('Right Leg_05', (-.5, 0, 0), (-.5, 0, -2)),
}

found = [o for o in bpy.data.objects if o.type == 'MESH' and set(PARTS) <= set(o.vertex_groups.keys())]
if len(found) != 1:
    sys.exit(f'Expected one mesh with the groups {", ".join(PARTS)}; found {len(found)}')
source = found[0]
mesh = source.data.copy()
mesh.transform(source.matrix_world)
mesh.materials.clear()
names = [g.name for g in source.vertex_groups]

part = {}
for v in mesh.vertices:
    used = [g for g in v.groups if g.weight > .5]
    if len(used) != 1 or names[used[0].group] not in PARTS:
        sys.exit(f'Vertex {v.index} does not belong to exactly one body part')
    part[v.index] = names[used[0].group]

torso = [mesh.vertices[i].co for i, p in part.items() if p == 'Torso']
width = max(c.x for c in torso) - min(c.x for c in torso)
hips = min(c.z for c in torso)
if abs(width - 2) > .05:
    sys.exit(f'Torso is {width:.2f} wide, expected 2 (standard R6)')
mesh.transform(Matrix.Translation((0, 0, -hips)))

scene = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)

data = bpy.data.armatures.new('R6')
rig = bpy.data.objects.new('R6_Armature', data)
scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
for bone, head, tail in PARTS.values():
    b = data.edit_bones.new(bone)
    b.head, b.tail = Vector(head), Vector(tail)
for bone, *_ in PARTS.values():
    if bone != 'Torso_00':
        data.edit_bones[bone].parent = data.edit_bones['Torso_00']
bpy.ops.object.mode_set(mode='OBJECT')


def piece(name, keep):
    m = mesh.copy()
    bm = bmesh.new()
    bm.from_mesh(m)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if part[v.index] not in keep], context='VERTS')
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(name, m)
    scene.collection.objects.link(o)
    # The mesh copy already carries the group names, and weights index into them:
    # rename in place so each group matches its bone.
    if [g.name for g in o.vertex_groups] != names:
        sys.exit('Vertex groups were lost while copying the mesh')
    for group in o.vertex_groups:
        if group.name in PARTS:
            group.name = PARTS[group.name][0]
    o.parent = rig
    o.modifiers.new('R6', 'ARMATURE').object = rig
    return o


piece('Object_18', {'Head'})
piece('Object_19', set(PARTS) - {'Head'})
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_animations=False)
print('CONVERTED', out)
