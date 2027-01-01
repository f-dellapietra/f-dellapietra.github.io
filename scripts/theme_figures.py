"""Small figures of the Research page, written to _includes/fig-*.svg.
Every figure is computed (P1 finite elements on a star-shaped domain) or exact.
Usage: python3 scripts/theme_figures.py   (needs numpy, scipy, matplotlib)"""
import numpy as np, scipy.sparse as sp, pathlib
from scipy.sparse.linalg import eigsh, spsolve
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.tri as mt
inc = pathlib.Path(__file__).resolve().parent.parent / "_includes"

def mesh(rho, nr=40, nt=180):
    """Polar triangulation of {r < rho(theta)}; the last nt nodes are on the boundary."""
    th = np.arange(nt)*2*np.pi/nt; r = np.arange(1, nr+1)/nr
    P = np.vstack([[0, 0]] + [np.c_[s*rho(th)*np.cos(th), s*rho(th)*np.sin(th)] for s in r])
    k = np.arange(nt); k1 = (k+1) % nt
    T = [np.c_[0*k, 1+k, 1+k1]]
    for i in range(nr-1):
        a, b = 1+i*nt, 1+(i+1)*nt
        T += [np.c_[a+k, b+k, b+k1], np.c_[a+k, b+k1, a+k1]]
    return P, np.vstack(T), np.arange(len(P)-nt, len(P))

def assemble(P, T):
    x, y = P[T, 0], P[T, 1]
    b = np.c_[y[:,1]-y[:,2], y[:,2]-y[:,0], y[:,0]-y[:,1]]; c = np.c_[x[:,2]-x[:,1], x[:,0]-x[:,2], x[:,1]-x[:,0]]
    A = .5*abs(c[:,2]*b[:,1]-c[:,1]*b[:,2])
    I = np.repeat(T, 3, 1).ravel(); J = np.tile(T, 3).ravel(); n = len(P)
    K = (b[:,:,None]*b[:,None,:]+c[:,:,None]*c[:,None,:])/(4*A)[:,None,None]
    M = A[:,None,None]/12*(np.ones((3,3))+np.eye(3))
    f = lambda V: sp.csc_matrix((V.ravel(), (I, J)), (n, n))
    return f(K), f(M)

def edges(P, B):
    Q = P[B]; return np.linalg.norm(np.roll(Q, -1, 0)-Q, axis=1)
def lump(P, B):                       # lumped boundary mass
    L = edges(P, B); w = np.zeros(len(P)); w[B] = (L+np.roll(L, 1))/2; return w
def d(p, close=True): return "M"+"L".join(f"{60*a:.1f} {-60*b:.1f}" for a, b in p)+("Z" if close else "")
def levels(P, T, u, ts):
    cs = plt.tricontour(mt.Triangulation(P[:,0], P[:,1], T), u, levels=ts); out = []
    for segs in cs.allsegs: out.append([s[::2] if len(s) > 60 else s for s in segs if len(s) > 2])
    plt.close(); return out
def path(p, cls=""): return f'<path{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} d="{p}"/>'
def save(name, s): (inc/f"fig-{name}.svg").write_text(s); print(name, len(s)//1024, "kB")

# 1. Eigenvalues: graph of the first Dirichlet eigenfunction
rho = lambda t: 1 + .20*np.cos(2*t+.5) + .17*np.cos(3*t-.7) + .05*np.sin(5*t)
P, T, B = mesh(rho); K, M = assemble(P, T); inn = np.arange(B[0])
_, v = eigsh(K[inn][:,inn], 1, M[inn][:,inn], sigma=0); u = np.zeros(len(P)); u[inn] = abs(v[:,0]); u /= u.max()
itp = mt.LinearTriInterpolator(mt.Triangulation(P[:,0], P[:,1], T), u); X = np.linspace(-1.5, 1.5, 241)
s = path(d(P[B]*[1, .5]-[0, .45]), "fill")
for y in np.linspace(P[:,1].max()-.03, P[:,1].min()+.03, 19):
    z = itp(X, 0*X+y); ok = np.flatnonzero(~np.ma.getmaskarray(z))
    for run in np.split(ok, np.flatnonzero(np.diff(ok) > 1)+1):
        if len(run) > 2: s += path(d(np.c_[X[run], .5*y-.45+1.05*np.asarray(z[run])], False), "solid")
save("eigenvalues", s)

# 2. Robin: first eigenfunction, -Lap u = lam u, du/dn + beta u = 0 (beta = 0.8), rounded square
ell = lambda t: .95*(abs(np.cos(t))**8+abs(np.sin(t))**8)**(-1/8)
P, T, B = mesh(ell); K, M = assemble(P, T); w = lump(P, B)
lam, v = eigsh(K+.8*sp.diags(w), 1, M, sigma=0); u = abs(v[:,0])/abs(v).max()
ts = np.linspace(u.min(), 1, 11)[1:-1]
s = path(d(P[B]), "fill")+"".join(path("".join(d(c, np.allclose(c[0], c[-1])) for c in l), "line") for l in levels(P, T, u, ts))
save("robin", s); assert u[B].min() > 0; print("  Robin lambda", lam[0], "boundary values", u[B].min(), u[B].max())

# 3. Optimal insulation: minimise 1/2 int |Du|^2 + 1/2 int_bd beta u^2/(1+beta h) - int u over u and h>=0, int h = m
egg = lambda t: 1/np.sqrt((np.cos(t)/1.2)**2+(np.sin(t)/.72)**2)*(1+.10*np.cos(t))
P, T, B = mesh(egg); K, M = assemble(P, T); w = lump(P, B); F = M@np.ones(len(P)); beta, m = 4., .55; h = np.zeros(len(P))
E = []
for _ in range(400):
    k = w*beta/(1+beta*h); u = spsolve((K+sp.diags(k)).tocsc(), F); E.append(-.5*F@u)
    lo, hi = 1e-9, u[B].max()         # 1+beta h = max(u/c,1), c fixed by the mass
    for _ in range(60):
        c = (lo+hi)/2; hh = np.maximum(u[B]/c-1, 0)/beta
        if w[B]@hh > m: lo = c
        else: hi = c
    h[B] = hh
assert all(np.diff(E) < 1e-9); print("  energy", E[0], "->", E[-1], "uncovered fraction", (h[B] < 1e-9).mean())
Q = P[B]; tg = np.roll(Q,-1,0)-np.roll(Q,1,0); nu = np.c_[tg[:,1],-tg[:,0]]/np.linalg.norm(tg,axis=1)[:,None]
save("insulation", path(d(Q+1.1*h[B][:,None]*nu), "layer")+path(d(Q), "solid"))

# 4. Symmetrization: a domain and the disc of the same area
t = np.linspace(0, 2*np.pi, 240, endpoint=False); q = np.c_[rho(t)*np.cos(t), rho(t)*np.sin(t)]
q1 = np.roll(q,-1,0); cr = q[:,0]*q1[:,1]-q1[:,0]*q[:,1]; A = cr.sum()/2; cen = ((q+q1)*cr[:,None]).sum(0)/(6*A)
save("symmetrization", path(d(q-cen), "fill")+f'<circle class="fill" r="{60*np.sqrt(A/np.pi):.1f}"/>')

# 5. Anisotropic: torsion function of the Wulff shape {F0<1}, u = (1-F0^2)/(2N), F0 a smooth norm
e = np.array([[np.cos(a), np.sin(a)] for a in np.pi*np.arange(3)/3+np.pi/6]); F0 = lambda z: (abs(z@e.T)**9).sum(1)**(1/9)
c = np.c_[np.cos(t), np.sin(t)]; W = c/F0(c)[:,None]
save("anisotropic", "".join(path(d(1.02*np.sqrt(1-k/8)*W[::2]), "fill") for k in range(8)))

# 6. Regularity: -Lap u = 1, u = 0 on the boundary of an L-shaped domain (finite differences)
n = 121; g = np.linspace(-1, 1, n); XX, YY = np.meshgrid(g, g); ins = (abs(XX)<1)&(abs(YY)<1)&~((XX>=0)&(YY>=0))
idx = -np.ones((n,n),int); idx[ins] = np.arange(ins.sum()); N = ins.sum(); I=[np.arange(N)]; J=[np.arange(N)]; V=[4*np.ones(N)]
for ax, sh in ((0,1),(0,-1),(1,1),(1,-1)):
    nb = np.roll(idx, sh, ax); k = ins&(nb>=0); I.append(idx[k]); J.append(nb[k]); V.append(-np.ones(k.sum()))
S = sp.csc_matrix((np.concatenate(V),(np.concatenate(I),np.concatenate(J)))); U = np.zeros((n,n)); U[ins] = spsolve(S, np.ones(N)); U /= U.max()
L = np.array([[-1,-1],[1,-1],[1,0],[0,0],[0,1],[-1,1]])
cs = plt.contour(g, g, U, levels=np.arange(1,9)/9); s = path(d(L), "fill")
for segs in cs.allsegs: s += path("".join(d(c[::2]) for c in segs if len(c) > 4), "fill")
save("regularity", s)
