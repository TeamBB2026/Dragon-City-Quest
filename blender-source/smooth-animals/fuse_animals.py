# Dragon City Quest - fuse each animal's pieces into one smooth skin (Blender).
# Reads prims.json (pieces exported from the game), writes fused.json.
import bpy, bmesh, json, os, math
from mathutils import Vector
IN = globals().get('IN', 'prims.json'); OUT = globals().get('OUT', 'fused.json')
TARGET = globals().get('TARGET', 3200)
data = json.load(open(IN)); res = {}
def G(x, y, z): return Vector((x, -z, y))
for aid, A in data.items():
    bm = bmesh.new(); lo = [1e9] * 3; hi = [-1e9] * 3
    for pr in A['prims']:
        if pr.get('paint'): continue
        t = pr['tri']
        for i in range(0, len(t), 9):
            vs = [bm.verts.new(G(t[i + 3 * k], t[i + 3 * k + 1], t[i + 3 * k + 2])) for k in range(3)]
            for v in vs:
                for j in range(3): lo[j] = min(lo[j], v.co[j]); hi[j] = max(hi[j], v.co[j])
            try: bm.faces.new(vs)
            except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    me = bpy.data.meshes.new(aid); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(aid, me); bpy.context.scene.collection.objects.link(ob)
    size = max(hi[j] - lo[j] for j in range(3))
    def apply():
        ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); m2 = bpy.data.meshes.new_from_object(ev)
        old = ob.data; ob.modifiers.clear(); ob.data = m2; bpy.data.meshes.remove(old)
    r = ob.modifiers.new('fuse', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = size / 140; apply()
    s = ob.modifiers.new('round', 'LAPLACIANSMOOTH'); s.iterations = 20; s.lambda_factor = .9; s.use_volume_preserve = True; s.use_normalized = True; apply()
    n = len(ob.data.polygons) * 2; tg = 7000 if aid == 'tiger' else TARGET
    if n > tg:
        d = ob.modifiers.new('lighten', 'DECIMATE'); d.ratio = tg / n; d.use_collapse_triangulate = True; apply()
    m = ob.data; m.calc_loop_triangles()
    res[aid] = {'p': [[round(v.co.x, 4), round(v.co.z, 4), round(-v.co.y, 4)] for v in m.vertices],
                'n': [[round(v.normal.x, 3), round(v.normal.z, 3), round(-v.normal.y, 3)] for v in m.vertices],
                't': [list(t.vertices) for t in m.loop_triangles]}
    print(aid, len(m.vertices), len(m.loop_triangles), 'voxel', round(size / 150, 4))
    bpy.data.objects.remove(ob, do_unlink=True)
json.dump(res, open(OUT, 'w'), separators=(',', ':'))
