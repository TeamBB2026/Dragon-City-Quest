# Dragon City Quest - smooth one-piece dragon builder (Blender)
# Builds the dragon in the game's own coordinates (Y up, head toward +Z),
# fuses all parts into one smooth skin, and writes a JSON mesh for the game.
import bpy, bmesh, math, json, os
from mathutils import Vector, Matrix

OUT_DIR = globals().get('OUT_DIR', '/tmp')
VOXEL = globals().get('VOXEL', 0.03)
SMOOTH_IT = globals().get('SMOOTH_IT', 14)
TARGET_TRIS = globals().get('TARGET_TRIS', 9000)

def G(x, y, z):            # game coords -> Blender coords (Z up, game +Z = Blender -Y)
    return Vector((x, -z, y))

COL = bpy.data.collections.get('DragonCityQuest') or bpy.data.collections.new('DragonCityQuest')
if COL.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(COL)
for o in list(COL.objects):
    bpy.data.objects.remove(o, do_unlink=True)

def new_bm():
    return bmesh.new()

def add_ellipsoid(bm, c, r, segs=28, rings=18):
    m = Matrix.Translation(G(*c)) @ Matrix.Diagonal((r[0], r[2], r[1], 1))
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0, matrix=m)

def add_capsule(bm, a, b, r1, r2, flat=1.0, segs=24):
    """tapered round tube from a to b (game coords), with spheres at both ends"""
    A, B = G(*a), G(*b)
    d = B - A; L = d.length
    if L < 1e-6: return
    q = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    m = Matrix.Translation((A + B) / 2) @ q @ Matrix.Diagonal((1, flat, 1, 1))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r1, radius2=r2, depth=L, matrix=m)
    for P, r in ((A, r1), (B, r2)):
        mm = Matrix.Translation(P) @ q @ Matrix.Diagonal((r, r * flat, r, 1))
        bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=14, radius=1.0, matrix=mm)

def bm_to_obj(bm, name):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); COL.objects.link(ob); return ob

def apply_mods(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev)
    old = ob.data; ob.modifiers.clear(); ob.data = me; bpy.data.meshes.remove(old)

def fuse(ob, voxel, smooth_it, tris, lap=0.9):
    r = ob.modifiers.new('fuse', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = voxel; r.use_smooth_shade = True
    apply_mods(ob)
    s = ob.modifiers.new('round', 'LAPLACIANSMOOTH'); s.iterations = smooth_it; s.lambda_factor = lap
    s.use_volume_preserve = True; s.use_normalized = True
    apply_mods(ob)
    nf = len(ob.data.polygons) * 2
    if nf > tris:
        d = ob.modifiers.new('lighten', 'DECIMATE'); d.ratio = tris / nf; d.use_collapse_triangulate = True
        apply_mods(ob)
    for p in ob.data.polygons: p.use_smooth = True

# ---------------------------------------------------------------- body (one piece)
bm = new_bm()
# torso: round, chubby, slightly pear shaped (matches the old torso so outfits still fit)
add_ellipsoid(bm, (0, 1.62, -0.1), (0.74, 0.78, 1.42))
add_ellipsoid(bm, (0, 1.56, -0.62), (0.72, 0.72, 0.9))
add_ellipsoid(bm, (0, 1.74, 0.55), (0.64, 0.7, 0.78))
# neck: smooth curve from the chest up to the head
HEAD = (0, 3.18, 2.25)
pts = []
for i in range(7):
    t = i / 6
    pts.append(((0, 1.85 + t * 1.12 + math.sin(t * math.pi) * 0.1, 0.9 + t * 1.12 - math.sin(t * math.pi) * 0.12), 0.52 - 0.21 * t))
for (a, ra), (b, rb) in zip(pts, pts[1:]):
    add_capsule(bm, a, b, ra, rb)
# head (head-local offsets added to HEAD): big round cranium, chubby cheeks, soft snout
def H(x, y, z): return (HEAD[0] + x, HEAD[1] + y, HEAD[2] + z)
add_ellipsoid(bm, H(0, 0.03, -0.04), (0.38, 0.34, 0.45))
for s in (-1, 1):
    add_ellipsoid(bm, H(s * 0.17, -0.08, 0.16), (0.2, 0.2, 0.24))
add_ellipsoid(bm, H(0, -0.05, 0.47), (0.25, 0.18, 0.4))
add_ellipsoid(bm, H(0, -0.035, 0.8), (0.18, 0.13, 0.14))
# legs: thick thighs that melt into the body, knees, round feet with toe beans
LEGS = [(-1, 0.72, 1), (1, 0.72, 1), (-1, -0.78, 0), (1, -0.78, 0)]
for sx, sz, front in LEGS:
    gx, gy = sx * 0.52, 1.36
    add_ellipsoid(bm, (gx, gy - 0.12, sz + (0.02 if front else -0.06)), (0.27, 0.46, 0.3) if front else (0.34, 0.55, 0.4))
    add_capsule(bm, (gx, gy, sz), (gx, gy - 0.68, sz), 0.23 if front else 0.27, 0.17)
    add_capsule(bm, (gx, gy - 0.68, sz), (gx, gy - 1.2, sz + 0.02), 0.17, 0.15)
    add_ellipsoid(bm, (gx, gy - 1.25, sz + 0.1), (0.2, 0.12, 0.28))
    for c in (-1, 0, 1):
        add_ellipsoid(bm, (gx + c * 0.1, gy - 1.29, sz + 0.33), (0.075, 0.07, 0.08))
# tail: one smooth taper (straight at rest; the game bends it)
nT, segL = 10, 0.46
def tr(i): return max(0.07, 0.48 * (1 - i / nT) ** 0.9)
prev = (0, 1.5, -1.35)
add_capsule(bm, (0, 1.56, -0.9), prev, 0.55, tr(0))
for i in range(nT):
    p = (0, 1.5, -1.35 - (i + 1) * segL)
    add_capsule(bm, prev, p, tr(i), max(0.05, tr(i + 1)))
    prev = p
body = bm_to_obj(bm, 'DragonBody')
fuse(body, VOXEL, SMOOTH_IT, TARGET_TRIS)

# ---------------------------------------------------------------- wings (wing-local coords, right wing side=+1)
WING_PTS = [(0, .3), (1.3, .5), (2.7, .6), (3.7, .05), (3.05, -.55), (2.75, -1.55), (2.1, -1.05), (1.55, -1.85), (1.0, -1.2), (.35, -1.5), (0, -.9)]
def chaikin(p, n=3):
    for _ in range(n):
        q = []
        for i in range(len(p)):
            a, b = p[i], p[(i + 1) % len(p)]
            q += [(a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75)]
        p = q
    return p
outline = chaikin(WING_PTS, 3)
bm = new_bm()
vs = [bm.verts.new(G(x, 0, y)) for x, y in outline]
f = bm.faces.new(vs)
bmesh.ops.triangulate(bm, faces=[f])
# subdivide so it can billow a little between the fingers
bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True)
bmesh.ops.triangulate(bm, faces=bm.faces[:])
for v in bm.verts:
    x, z = v.co.x, -v.co.y
    v.co.z += -0.1 * math.sin(min(1, x / 3.6) * math.pi) * max(0, min(1, (0.3 - z) / 1.4))
memb = bm_to_obj(bm, 'WingMembrane')
for p in memb.data.polygons: p.use_smooth = True
bm = new_bm()
P0, E1, W1 = (0, 0, .3), (1.3, .05, .5), (2.7, .05, .6)
add_capsule(bm, P0, E1, .11, .085, segs=16); add_capsule(bm, E1, W1, .085, .06, segs=16)
for fx, fz, r in ((3.7, .05, .05), (2.75, -1.55, .045), (1.55, -1.85, .04), (.35, -1.5, .035)):
    add_capsule(bm, W1, (fx, 0, fz), r + .015, r * .6, segs=12)
arm = bm_to_obj(bm, 'WingArm')
fuse(arm, 0.018, 6, 2400, lap=0.6)

# ---------------------------------------------------------------- export
def dump(ob, name):
    me = ob.data; me.calc_loop_triangles()
    P = [list(map(lambda a: round(a, 4), (v.co.x, v.co.z, -v.co.y))) for v in me.vertices]
    N = [list(map(lambda a: round(a, 3), (v.normal.x, v.normal.z, -v.normal.y))) for v in me.vertices]
    T = [list(t.vertices) for t in me.loop_triangles]
    return {'name': name, 'p': P, 'n': N, 't': T}
data = {'body': dump(body, 'body'), 'membrane': dump(memb, 'membrane'), 'arm': dump(arm, 'arm')}
os.makedirs(OUT_DIR, exist_ok=True)
with open(os.path.join(OUT_DIR, 'smooth_dragon_mesh.json'), 'w') as fh:
    json.dump(data, fh, separators=(',', ':'))
result = {k: {'verts': len(v['p']), 'tris': len(v['t'])} for k, v in data.items()}
print(result)
