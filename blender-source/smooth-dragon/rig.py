# Turn the Blender mesh into game data: skin weights for the game's joints,
# texture coordinates, a smooth-edged belly patch, packed as base64.
import json, sys, math, base64
import numpy as np

src, dst = sys.argv[1], sys.argv[2]
D = json.load(open(src))

def ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)

# ---- joints (rest positions, game coords, M space)
HEAD = np.array([0, 3.18, 2.25]); NB = np.array([0, 1.85, 0.9])
LEGS = [(-1, 0.72, 1), (1, 0.72, 1), (-1, -0.78, 0), (1, -0.78, 0)]
NT, SEG = 10, 0.46
# bone order: 0 root, 1 neck, 2 head, 3-6 leg up, 7-10 knee, 11-20 tail
NB_COUNT = 21

def weights(P):
    n = len(P); W = np.zeros((n, NB_COUNT)); x, y, z = P[:, 0], P[:, 1], P[:, 2]
    rest = np.ones(n)
    # legs
    for i, (sx, sz, front) in enumerate(LEGS):
        dh = np.hypot(x - sx * 0.52, z - (sz + 0.05))
        legW = ss(1.42, 1.02, y) * ss(0.6, 0.36, dh) * rest
        tk = ss(0.86, 0.56, y)
        W[:, 7 + i] += legW * tk; W[:, 3 + i] += legW * (1 - tk); rest = rest - legW
    # tail
    u = (-1.35 - z) / SEG
    tailW = ss(-1.1, 0.45, u) * rest
    s = np.clip(u - 0.5, 0, NT - 1)
    i0 = np.floor(s).astype(int); i1 = np.minimum(i0 + 1, NT - 1); f = s - i0
    for k in range(n):
        if tailW[k] > 0:
            W[k, 11 + i0[k]] += tailW[k] * (1 - f[k]); W[k, 11 + i1[k]] += tailW[k] * f[k]
    rest = rest - tailW
    # neck + head
    ax = HEAD - NB; L = np.linalg.norm(ax); ax = ax / L
    t = ((P - NB) @ ax) / L
    inFront = ss(0.35, 0.75, z) * ss(1.55, 1.85, y)
    headW = ss(0.68, 0.9, t) * inFront * rest
    neckW = (ss(0.0, 0.45, t) - ss(0.68, 0.9, t)).clip(0) * inFront * rest
    W[:, 2] += headW; W[:, 1] += neckW; rest = rest - headW - neckW
    W[:, 0] += rest
    # keep best 4
    idx = np.argsort(-W, axis=1)[:, :4]; w = np.take_along_axis(W, idx, 1)
    w = w / w.sum(1, keepdims=True)
    return idx, w

# ---- spine for texture coords
SPINE = np.array([[0, 3.14, 3.1], HEAD, NB, [0, 1.62, 0.5], [0, 1.55, -1.35], [0, 1.5, -1.35 - NT * SEG]])[::-1]
segl = np.linalg.norm(np.diff(SPINE, axis=0), axis=1); cum = np.concatenate([[0], np.cumsum(segl)])
def spine_uv(P):
    best = np.full(len(P), 1e9); S = np.zeros(len(P)); Q = np.zeros_like(P); TT = np.zeros_like(P)
    for i in range(len(SPINE) - 1):
        a, b = SPINE[i], SPINE[i + 1]; d = b - a; l2 = d @ d
        t = np.clip(((P - a) @ d) / l2, 0, 1); q = a + t[:, None] * d; dist = np.linalg.norm(P - q, axis=1)
        m = dist < best; best[m] = dist[m]; S[m] = cum[i] + t[m] * segl[i]; Q[m] = q[m]; TT[m] = d / np.sqrt(l2)
    r = P - Q; r = r - (r * TT).sum(1)[:, None] * TT
    up = np.array([0, 1, 0]); upp = up - (TT @ up)[:, None] * TT; upp /= np.linalg.norm(upp, axis=1)[:, None]
    side = np.cross(TT, upp)
    ang = np.arctan2((r * side).sum(1), (r * upp).sum(1))      # 0 = top, +-pi = bottom
    return ang, S

def process_body(B):
    P = np.array(B['p']); N = np.array(B['n']); T = np.array(B['t'])
    idx, w = weights(P)
    ang, S = spine_uv(P)
    # legs: wrap around the leg instead
    legness = np.zeros(len(P))
    for i, (sx, sz, front) in enumerate(LEGS):
        sel = np.isin(idx[:, 0], [3 + i, 7 + i]) & (w[:, 0] > 0.5)
        a = np.arctan2(P[:, 0] - sx * 0.52, P[:, 2] - sz)
        hipS = spine_uv(np.array([[sx * 0.52, 1.36, sz]]))[1][0]
        ang = np.where(sel, a * sx, ang); S = np.where(sel, hipS + (1.36 - P[:, 1]) * 0.6, S); legness = np.where(sel, 1, legness)
    U = ang / (2 * np.pi) + 0.5; V = S
    # belly field (>0 = belly): underside of torso and front of neck
    # belly "bib": smooth shapes, so the outline is a clean curve
    def ellf(c, r): return 1 - np.linalg.norm((P - np.array(c)) / np.array(r), axis=1)
    def capf(a, b, r):
        a, b = np.array(a), np.array(b); d = b - a
        t = np.clip(((P - a) @ d) / (d @ d), 0, 1); q = a + t[:, None] * d
        return 1 - np.linalg.norm(P - q, axis=1) / r
    belly = np.maximum(ellf((0, 0.78, 0.0), (0.6, 0.78, 1.35)), capf((0, 1.3, 1.05), (0, 2.62, 2.35), 0.4))
    belly = np.maximum(belly, ellf((0, 1.1, 0.85), (0.5, 0.75, 0.7)))
    legSum = np.zeros(len(P))
    for k in range(4): legSum += np.where((idx[:, k] >= 3) & (idx[:, k] <= 10), w[:, k], 0)
    bel = belly - 1.6 * ss(0.12, 0.45, legSum)
    # split triangles along the belly edge so the line is smooth
    verts = {'p': list(P), 'n': list(N), 'uv': list(np.stack([U, V], 1)), 'i': list(idx), 'w': list(w), 'f': list(bel)}
    def lerp_v(a, b):
        fa, fb = verts['f'][a], verts['f'][b]; t = fa / (fa - fb)
        k = len(verts['p'])
        for key in ('p', 'n', 'uv'):
            verts[key].append(verts[key][a] * (1 - t) + verts[key][b] * t)
        # weights: merge bone sets
        dd = {}
        for (I, Wt, s) in ((verts['i'][a], verts['w'][a], 1 - t), (verts['i'][b], verts['w'][b], t)):
            for bi, bw in zip(I, Wt): dd[bi] = dd.get(bi, 0) + bw * s
        top = sorted(dd.items(), key=lambda kv: -kv[1])[:4]
        while len(top) < 4: top.append((0, 0.0))
        ws = np.array([t_[1] for t_ in top]); ws /= ws.sum()
        verts['i'].append(np.array([t_[0] for t_ in top])); verts['w'].append(ws); verts['f'].append(0.0)
        return k
    skinT, bellyT = [], []
    ecache = {}
    def edge(a, b):
        key = (min(a, b), max(a, b))
        if key not in ecache: ecache[key] = lerp_v(a, b)
        return ecache[key]
    F = verts['f']
    for tri in T:
        a, b, c = tri; s = [F[a] > 0, F[b] > 0, F[c] > 0]
        if all(s): bellyT.append(tri); continue
        if not any(s): skinT.append(tri); continue
        # rotate so 'a' is the odd one out
        for _ in range(3):
            if s[0] != s[1] and s[0] != s[2]: break
            a, b, c = b, c, a; s = s[1:] + s[:1]
        ab, ac = edge(a, b), edge(a, c)
        one, two = (bellyT, skinT) if s[0] else (skinT, bellyT)
        one.append([a, ab, ac]); two.append([ab, b, c]); two.append([ab, c, ac])
    return verts, skinT, bellyT

def seam_fix(verts, tris):
    """duplicate verts where a triangle wraps around the u seam"""
    out = []
    dup = {}
    for tri in tris:
        us = [verts['uv'][k][0] for k in tri]
        if max(us) - min(us) > 0.5:
            nt = []
            for k in tri:
                if verts['uv'][k][0] < 0.5:
                    if k not in dup:
                        dup[k] = len(verts['p'])
                        for key in ('p', 'n', 'i', 'w', 'f'): verts[key].append(verts[key][k])
                        verts['uv'].append(verts['uv'][k] + np.array([1.0, 0]))
                    nt.append(dup[k])
                else: nt.append(k)
            out.append(nt)
        else: out.append(list(tri))
    return out

def pack(verts, groups):
    used = sorted({k for g in groups for t in g for k in t}); remap = {k: i for i, k in enumerate(used)}
    P = np.array([verts['p'][k] for k in used]); N = np.array([verts['n'][k] for k in used])
    N = N / np.linalg.norm(N, axis=1)[:, None]
    UV = np.array([verts['uv'][k] for k in used]); I = np.array([verts['i'][k] for k in used]); Wt = np.array([verts['w'][k] for k in used])
    Wq = np.round(Wt * 255).astype(int); Wq[:, 0] += 255 - Wq.sum(1)
    idx = []; counts = []
    for g in groups:
        idx += [remap[k] for t in g for k in t]; counts.append(len(g) * 3)
    b64 = lambda a: base64.b64encode(a.tobytes()).decode()
    return {'p': b64(np.round(P * 4096).astype('<i2')), 'n': b64(np.round(N * 127).astype('i1')),
            'uv': b64(np.round(UV * 1024).astype('<i2')), 'si': b64(I.astype('u1')), 'sw': b64(Wq.astype('u1')),
            'ix': b64(np.array(idx, dtype='<u2')), 'g': counts, 'nv': len(used)}

verts, skinT, bellyT = process_body(D['body'])
skinT = seam_fix(verts, skinT); bellyT = seam_fix(verts, bellyT)
body = pack(verts, [skinT, bellyT])

def plain(M, uvmode):
    P = np.array(M['p']); N = np.array(M['n']); T = np.array(M['t'])
    if uvmode == 'membrane': UV = np.stack([P[:, 0], P[:, 2]], 1)
    else: UV = np.stack([np.arctan2(P[:, 1], P[:, 2]) / (2 * np.pi) + .5, P[:, 0]], 1)
    b64 = lambda a: base64.b64encode(a.tobytes()).decode()
    return {'p': b64(np.round(P * 4096).astype('<i2')), 'n': b64(np.round(N / np.linalg.norm(N, axis=1)[:, None] * 127).astype('i1')),
            'uv': b64(np.round(UV * 1024).astype('<i2')), 'ix': b64(T.astype('<u2').ravel()), 'nv': len(P)}

out = {'body': body, 'membrane': plain(D['membrane'], 'membrane'), 'arm': plain(D['arm'], 'arm')}
s = json.dumps(out, separators=(',', ':'))
open(dst, 'w').write(s)
print('verts', body['nv'], 'groups', body['g'], 'bytes', len(s))
