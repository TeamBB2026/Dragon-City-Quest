# Colors + joint weights for the fused animals. Each skin point takes the color of the top-most
# (last-built) game piece it sits in, so stripes, spots and patches carry over like paint.
import json, sys, base64
import numpy as np
from scipy.spatial import cKDTree
prims = json.load(open(sys.argv[1])); fused = json.load(open(sys.argv[2])); dst = sys.argv[3]
out = {}
for aid, A in prims.items():
    F = fused[aid]; V = np.array(F['p']); Nv = np.array(F['n']); T = np.array(F['t'])
    size = (V.max(0) - V.min(0)).max(); tol = size / 140 * 2.2
    bones = A['bones']; nP = len(A['prims'])
    inside = np.zeros((len(V), nP), bool); dist = np.zeros((len(V), nP))
    for k, pr in enumerate(A['prims']):
        tri = np.array(pr['tri']).reshape(-1, 3, 3)
        # dense surface samples with outward normals
        nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); ln = np.linalg.norm(nrm, axis=1); ok = ln > 1e-12
        tri, nrm = tri[ok], nrm[ok] / ln[ok][:, None]
        bary = np.array([[1/3,1/3,1/3],[.6,.2,.2],[.2,.6,.2],[.2,.2,.6],[.8,.1,.1],[.1,.8,.1],[.1,.1,.8]])
        pts = np.einsum('bk,tkd->tbd', bary, tri).reshape(-1, 3); nn = np.repeat(nrm, len(bary), 0)
        d, i = cKDTree(pts).query(V)
        side = ((V - pts[i]) * nn[i]).sum(1)
        inside[:, k] = side < tol; dist[:, k] = d
    # top-most containing piece; fall back to the nearest
    order = np.arange(nP)
    top = np.where(inside.any(1), np.argmax(inside * (order + 1), 1), np.argmin(dist, 1))
    srcmap = np.array([pr.get('src', k) for k, pr in enumerate(A['prims'])]); top = srcmap[top]
    realN = A.get('np', nP)
    stripe_cut = None
    if aid == 'tiger':
        st = [k for k, pr in enumerate(A['prims'][:realN]) if pr['color'] == 0x151515 and pr['bone'] == 'root']
        zc = np.array([np.array(A['prims'][k]['tri']).reshape(-1, 3)[:, 2].mean() for k in st])
        stripe_cut = (st, zc, 0.042)
    # joint weights: soft blend by distance to each joint's pieces
    sig = size * 0.025
    bidx = np.array([bones.index(pr['bone']) for pr in A['prims']])
    Db = np.full((len(V), len(bones)), 1e9)
    for b in range(len(bones)):
        m = bidx == b
        if m.any(): Db[:, b] = dist[:, m].min(1)
    W = np.exp(-(Db - Db.min(1, keepdims=True)) / sig); W[Db > 1e8] = 0
    k4 = min(4, len(bones)); idx = np.argsort(-W, 1)[:, :k4]; w = np.take_along_axis(W, idx, 1); w /= w.sum(1, keepdims=True)
    if k4 < 4: idx = np.pad(idx, ((0, 0), (0, 4 - k4))); w = np.pad(w, ((0, 0), (0, 4 - k4)))
    if stripe_cut is not None:
        st, zc, hw = stripe_cut; body = 0; stset = set(st)
        planes = sorted([z - hw for z in zc] + [z + hw for z in zc])
        Vl, Nl, Il, Wl, Tl = list(V), list(Nv), list(idx), list(w), [list(t) for t in T]; topl = list(top)
        for c in planes:
            outT = []; cache = {}
            def mid(a, b, side):
                key = (min(a, b), max(a, b), side)
                if key not in cache:
                    t = (c - Vl[a][2]) / (Vl[b][2] - Vl[a][2]); src = a if t < .5 else b
                    Vl.append(Vl[a] * (1 - t) + Vl[b] * t); n = Nl[a] * (1 - t) + Nl[b] * t; Nl.append(n / np.linalg.norm(n))
                    Il.append(Il[src]); Wl.append(Wl[src]); topl.append(topl[src]); cache[key] = len(Vl) - 1
                return cache[key]
            for tri in Tl:
                sd = [Vl[k][2] >= c for k in tri]
                if all(sd) or not any(sd): outT.append(tri); continue
                a, b, cc = tri
                for _ in range(3):
                    if sd[0] != sd[1] and sd[0] != sd[2]: break
                    a, b, cc = b, cc, a; sd = sd[1:] + sd[:1]
                ab1, ac1 = mid(a, b, sd[0]), mid(a, cc, sd[0]); ab2, ac2 = mid(a, b, sd[1]), mid(a, cc, sd[1])
                outT += [[a, ab1, ac1], [ab2, b, cc], [ab2, cc, ac2]]
            Tl = outT
        Vl = np.array(Vl); topl = np.array(topl)
        # per-triangle paint, with separate points per paint
        newv = []; remap = {}; T2 = []
        for tri in Tl:
            cz = Vl[tri][:, 2].mean(); tops = topl[tri]
            onb = all((t in stset) or t == body for t in tops)
            paint = (st[int(np.abs(zc - cz).argmin())] if np.abs(zc - cz).min() < hw else body) if onb else int(np.bincount(tops).argmax())
            nt = []
            for k in tri:
                key = (k, paint)
                if key not in remap: remap[key] = len(newv); newv.append((k, paint))
                nt.append(remap[key])
            T2.append(nt)
        sel = np.array([k for k, _ in newv]); V = Vl[sel]; Nv = np.array(Nl)[sel]; idx = np.array(Il)[sel]; w = np.array(Wl)[sel]
        top = np.array([p for _, p in newv]); T = np.array(T2)
    wq = np.round(w * 255).astype(int); wq[:, 0] += 255 - wq.sum(1)
    nl = np.linalg.norm(Nv, axis=1); Nv = np.where(nl[:, None] > 1e-9, Nv, [0, 1, 0]); 
    sc = 32767 / (np.abs(V).max() * 1.01)
    b64 = lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
    out[aid] = {'k': round(float(sc), 3), 'p': b64(np.round(V * sc).astype('<i2')), 'n': b64(np.round(Nv / np.linalg.norm(Nv, axis=1)[:, None] * 127).astype('i1')),
                'c': b64(top.astype('u1')), 'si': b64(idx.astype('u1')), 'sw': b64(wq.astype('u1')), 'ix': b64(T.astype('<u2').ravel()),
                'np': int(realN), 'bones': bones}
    print(aid, 'pieces used', len(set(top.tolist())), 'of', nP)
s = json.dumps(out, separators=(',', ':')); open(dst, 'w').write(s); print('bytes', len(s))
