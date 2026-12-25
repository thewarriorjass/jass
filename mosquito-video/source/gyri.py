"""Brain folds: a meandering ridge pattern grown on a sphere (short-range 'on', long-range 'off', repeated) -> tex/gyri.npz"""
import os, numpy as np, scipy.sparse as sp
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); CP = f'{HERE}/tex/gyri3.npz'
def sphere(n): i = np.arange(n) + .5; ph = np.arccos(1 - 2 * i / n); th = np.pi * (1 + 5 ** .5) * i; return np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1)
def grow(n=42000, seed=5, n1=8, n2=32, it=70):
    P = sphere(n); T = cKDTree(P); d, j = T.query(P, 7); A = sp.csr_matrix((np.full(n * 7, 1 / 7.), (np.repeat(np.arange(n), 7), j.ravel())), (n, n)); r = np.random.default_rng(seed); u = r.normal(0, 1, n)
    def bl(x, k):
        for _ in range(k): x = A @ x
        return x
    for q in range(it): a = bl(u, n1); b = bl(a, n2 - n1); g = a - b; g /= g.std(); u = np.tanh(1.6 * g)
    return P, bl(u, 3)
def load():
    if not os.path.exists(CP): P, u = grow(); np.savez_compressed(CP, P=P.astype(np.float32), u=u.astype(np.float32))
    z = np.load(CP); return z['P'], z['u']
def sample(V):
    P, u = load(); d, j = cKDTree(P).query(V, 5); w = np.exp(-(d / .012) ** 2) + 1e-9; return (u[j] * w).sum(1) / w.sum(1)
if __name__ == '__main__': P, u = load(); print(u.min(), u.max(), (u > 0).mean())
