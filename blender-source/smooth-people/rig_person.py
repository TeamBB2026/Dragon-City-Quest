# Person: joint weights + clothing zones, packed for the game.
# Joints: 0 body, 1 head, 2/3 hip L/R, 4/5 knee L/R, 6/7 shoulder L/R, 8/9 elbow L/R  (L = x<0, the game's s=-1)
# Zones: 0 skin, 1 shirt, 2 hips, 3 thigh, 4 shin, 5 shoe, 6 sole, 7 upper arm, 8 forearm, 9 hand
# The mesh is cut along every clothing line (with separate points on each side) so color edges are crisp.
import json, sys, base64
import numpy as np
src, dst = sys.argv[1], sys.argv[2]
D = json.load(open(src))
def ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)

def cut(P, N, T, planes):
    P = list(P); N = list(N); T = [list(t) for t in T]
    for c in planes:
        out = []; cache = {}
        def mid(a, b, side):
            key = (min(a, b), max(a, b), side)
            if key not in cache:
                ya, yb = P[a][1], P[b][1]; t = (c - ya) / (yb - ya)
                P.append(P[a] * (1 - t) + P[b] * t); n = N[a] * (1 - t) + N[b] * t; N.append(n / np.linalg.norm(n)); cache[key] = len(P) - 1
            return cache[key]
        for tri in T:
            s = [P[k][1] >= c for k in tri]
            if all(s) or not any(s): out.append(tri); continue
            a, b, cc = tri
            for _ in range(3):
                if s[0] != s[1] and s[0] != s[2]: break
                a, b, cc = b, cc, a; s = s[1:] + s[:1]
            sa, sb = s[0], s[1]
            ab_a, ac_a = mid(a, b, sa), mid(a, cc, sa)
            ab_b, ac_b = mid(a, b, sb), mid(a, cc, sb)
            out.append([a, ab_a, ac_a]); out.append([ab_b, b, cc]); out.append([ab_b, cc, ac_b])
        T = out
    # separate any point shared by triangles on different sides of a line
    return np.array(P), np.array(N), np.array(T)

def band_split(P, T, zone_of_centroid):
    """give every triangle its own zone; duplicate points shared by different zones"""
    C = P[T].mean(1); Zt = zone_of_centroid(C)
    newP_idx = []; remap = {}; T2 = []
    for tri, zt in zip(T, map(tuple, Zt)):
        nt = []
        for k in tri:
            key = (k, zt)
            if key not in remap: remap[key] = len(newP_idx); newP_idx.append((k, zt))
            nt.append(remap[key])
        T2.append(nt)
    src = np.array([k for k, _ in newP_idx]); Z = np.array([z for _, z in newP_idx])
    return src, Z, np.array(T2)

def top4(W):
    idx = np.argsort(-W, axis=1)[:, :4]; w = np.take_along_axis(W, idx, 1); w /= w.sum(1, keepdims=True); return idx, w

# ---------------- body
B = D['body']
P, N, T = cut(np.array(B['p']), np.array(B['n']), np.array(B['t']), [1.525, 1.045, 0.9, 0.68, 0.105, 0.014])
def body_zone(C):
    y = C[:, 1]; z = np.zeros(len(C)); t = np.zeros(len(C))
    z[(y > 1.045) & (y <= 1.525)] = 1; z[(y > 0.9) & (y <= 1.045)] = 2
    z[(y > 0.46) & (y <= 0.9)] = 3; t[(y <= 0.68) & (y > 0.46)] = 1
    z[(y > 0.105) & (y <= 0.46)] = 4; t[(y > 0.105) & (y <= 0.68)] = 1
    z[y <= 0.105] = 5; z[y <= 0.014] = 6
    return np.stack([z, t], 1)
src, Z, T = band_split(P, T, body_zone); P, N = P[src], N[src]
x, y = P[:, 0], P[:, 1]
W = np.zeros((len(P), 10)); rest = np.ones(len(P))
h = ss(1.555, 1.625, y); W[:, 1] += h; rest -= h
for k, s in enumerate((-1, 1)):
    leg = ss(1.0, 0.84, y) * ss(-0.005, 0.03, x * s) * rest
    kn = ss(0.53, 0.41, y)
    W[:, 4 + k] += leg * kn; W[:, 2 + k] += leg * (1 - kn); rest = rest - leg
W[:, 0] += rest
parts = [(P, N, T) + top4(W) + (Z,)]

# ---------------- arms
A = D['arm']
PA, NA, TA = cut(np.array(A['p']), np.array(A['n']), np.array(A['t']), [1.33, 1.12, 0.876])
def arm_zone(C):
    y = C[:, 1]; z = np.where(y > 1.12, 7, 8); t = np.where(y > 1.12, (y <= 1.33).astype(float), (y <= 0.876).astype(float))
    return np.stack([z, t], 1)
srcA, ZA, TA = band_split(PA, TA, arm_zone); PA, NA = PA[srcA], NA[srcA]; ya = PA[:, 1]
fa = ss(1.15, 1.09, ya); root = ss(1.38, 1.47, ya) * 0.35
for k, s in enumerate((-1, 1)):
    Wa = np.zeros((len(PA), 10)); Wa[:, 8 + k] = fa * (1 - root); Wa[:, 6 + k] = (1 - fa) * (1 - root); Wa[:, 0] = root
    PP, NN, TT = PA.copy(), NA.copy(), TA.copy()
    if s < 0: PP[:, 0] *= -1; NN[:, 0] *= -1; TT = TT[:, ::-1]
    parts.append((PP, NN, TT) + top4(Wa) + (ZA,))

Ps, Ns, Ts, Is, Ws, Zs = [], [], [], [], [], []; off = 0
for (p, n, t, i, w, z) in parts:
    Ps.append(p); Ns.append(n / np.linalg.norm(n, axis=1)[:, None]); Ts.append(t + off); Is.append(i); Ws.append(w)
    Zs.append(np.stack([z[:, 0], np.round(z[:, 1] * 255)], 1)); off += len(p)
P = np.concatenate(Ps); N = np.concatenate(Ns); T = np.concatenate(Ts); I = np.concatenate(Is); Wt = np.concatenate(Ws); Z = np.concatenate(Zs)
assert len(P) < 65536
Wq = np.round(Wt * 255).astype(int); Wq[:, 0] += 255 - Wq.sum(1)
b64 = lambda a: base64.b64encode(a.tobytes()).decode()
out = {'p': b64(np.round(P * 8192).astype('<i2')), 'n': b64(np.round(N * 127).astype('i1')), 'si': b64(I.astype('u1')),
       'sw': b64(Wq.astype('u1')), 'z': b64(Z.astype('u1')), 'ix': b64(T.astype('<u2').ravel()), 'nv': len(P)}
s = json.dumps(out, separators=(',', ':')); open(dst, 'w').write(s)
print('verts', len(P), 'tris', len(T), 'bytes', len(s))
