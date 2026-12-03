# Dragon City Quest - smooth one-piece person (Blender)
# Game coords: Y up, face toward +Z, feet at Y=0, about 1.78 tall.
# Body (head, neck, torso, hips, legs, shoes) is fused into one skin; each arm is fused
# on its own so the arms never melt into the sides. Writes a JSON mesh for rig_person.py.
import bpy, bmesh, math, json, os
from mathutils import Vector, Matrix

OUT_DIR = globals().get('OUT_DIR', '/tmp')
def G(x, y, z): return Vector((x, -z, y))

COL = bpy.data.collections.get('DragonCityPerson') or bpy.data.collections.new('DragonCityPerson')
if COL.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(COL)
for o in list(COL.objects): bpy.data.objects.remove(o, do_unlink=True)

def ellipsoid(bm, c, r, segs=24, rings=14):
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0,
                              matrix=Matrix.Translation(G(*c)) @ Matrix.Diagonal((r[0], r[2], r[1], 1)))
def capsule(bm, a, b, r1, r2, sx=1.0, segs=20, sy=1.0):
    A, B = G(*a), G(*b); d = B - A; L = d.length
    q = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    S = Matrix.Diagonal((sx, sy, 1, 1))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r1, radius2=r2, depth=L,
                          matrix=Matrix.Translation((A + B) / 2) @ q @ S)
    for P, r in ((A, r1), (B, r2)):
        bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=12, radius=1.0,
                                  matrix=Matrix.Translation(P) @ q @ S @ Matrix.Diagonal((r, r, r, 1)))
def to_obj(bm, name):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); COL.objects.link(ob); return ob
def apply_mods(ob):
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = bpy.data.meshes.new_from_object(ev); old = ob.data; ob.modifiers.clear(); ob.data = me; bpy.data.meshes.remove(old)
def fuse(ob, voxel, it, tris, lam=0.8):
    r = ob.modifiers.new('fuse', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = voxel; apply_mods(ob)
    s = ob.modifiers.new('round', 'LAPLACIANSMOOTH'); s.iterations = it; s.lambda_factor = lam
    s.use_volume_preserve = True; s.use_normalized = True; apply_mods(ob)
    n = len(ob.data.polygons) * 2
    if n > tris:
        d = ob.modifiers.new('lighten', 'DECIMATE'); d.ratio = tris / n; d.use_collapse_triangulate = True; apply_mods(ob)

# ---------------- body
bm = bmesh.new()
HEAD = (0, 1.675, 0)
ellipsoid(bm, (0, 1.675 - .004, 0), (.098, .122, .106), 28, 18)          # head
ellipsoid(bm, (0, 1.6 - .006, .008), (.07, .04, .07))                     # jaw/chin blend
capsule(bm, (0, 1.505, 0), (0, 1.63, .005), .05, .046)                    # neck
capsule(bm, (0, 1.4, 0), (0, 1.1, 0), .178, .152, sy=.62, segs=28)        # torso: one smooth taper
for s in (-1, 1): ellipsoid(bm, (s * .165, 1.43, 0), (.062, .058, .066))   # shoulder caps
ellipsoid(bm, (0, 1.03, -.004), (.152, .1, .1))                           # hips
for s in (-1, 1):
    x = s * .1
    capsule(bm, (x, .98, 0), (x, .47, .004), .086, .066)                   # thigh
    ellipsoid(bm, (x, .46, .006), (.066, .066, .066))                     # knee
    capsule(bm, (x, .46, .006), (x, .1, 0), .062, .046)                    # shin
    ellipsoid(bm, (x, .055, .04), (.062, .05, .125))                      # shoe
body = to_obj(bm, 'PersonBody')
fuse(body, .009, 16, 5200)

# ---------------- arms (one at a time, right arm s=+1; mirrored in the game data)
bm = bmesh.new()
sx, top = .205, 1.42
capsule(bm, (sx, top, 0), (sx, top - .3, 0), .054, .046)                    # upper arm
ellipsoid(bm, (sx, top - .3, 0), (.046, .045, .046))                       # elbow
capsule(bm, (sx, top - .3, 0), (sx, top - .55, .004), .045, .034)          # forearm
ellipsoid(bm, (sx, top - .605, .006), (.03, .052, .038))                   # hand
capsule(bm, (sx - .02, top - .58, .02), (sx - .024, top - .62, .036), .013, .011)  # thumb
arm = to_obj(bm, 'PersonArm')
fuse(arm, .006, 6, 2600, lam=0.6)

def dump(ob):
    me = ob.data; me.calc_loop_triangles()
    return {'p': [[round(v.co.x, 4), round(v.co.z, 4), round(-v.co.y, 4)] for v in me.vertices],
            'n': [[round(v.normal.x, 3), round(v.normal.z, 3), round(-v.normal.y, 3)] for v in me.vertices],
            't': [list(t.vertices) for t in me.loop_triangles]}
os.makedirs(OUT_DIR, exist_ok=True)
data = {'body': dump(body), 'arm': dump(arm)}
json.dump(data, open(os.path.join(OUT_DIR, 'smooth_person_mesh.json'), 'w'), separators=(',', ':'))
result = {k: {'verts': len(v['p']), 'tris': len(v['t'])} for k, v in data.items()}
print(result)
