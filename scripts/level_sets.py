"""Level sets of the first Dirichlet eigenfunction u of a planar domain, and of
its Schwarz rearrangement u*.  Writes the two SVG fragments used by the site.
Usage: python3 scripts/level_sets.py     (needs numpy, scipy, contourpy)"""
import numpy as np, scipy.sparse as sp, pathlib
from scipy.sparse.linalg import eigsh
from contourpy import contour_generator
inc = pathlib.Path(__file__).resolve().parent.parent / "_includes"
rho = lambda t: 1 + .20*np.cos(2*t + .5) + .17*np.cos(3*t - .7) + .05*np.sin(5*t)
n = 260; x = np.linspace(-1.5, 1.5, n); h = x[1]-x[0]
X, Y = np.meshgrid(x, x)
inside = np.hypot(X, Y) < rho(np.arctan2(Y, X))
idx = -np.ones_like(inside, int); idx[inside] = np.arange(inside.sum())
I, J, V = [], [], []
for dy, dx in ((0,1),(0,-1),(1,0),(-1,0)):
    nb = np.roll(idx, (-dy,-dx), (0,1)); m = inside & (nb >= 0)
    I.append(idx[m]); J.append(nb[m]); V.append(-np.ones(m.sum()))
N = inside.sum(); I.append(np.arange(N)); J.append(np.arange(N)); V.append(4*np.ones(N))
A = sp.csc_matrix((np.concatenate(V), (np.concatenate(I), np.concatenate(J))))/h**2
lam, U = eigsh(A, k=1, sigma=0)
u = np.zeros_like(X); u[inside] = np.abs(U[:,0]); u /= u.max()
area = lambda p: abs(np.sum(p[:-1,0]*p[1:,1]-p[1:,0]*p[:-1,1]))/2
def path(p): return "M" + "L".join(f"{100*a:.1f} {-100*b:.1f}" for a, b in p) + "Z"
th = np.linspace(0, 2*np.pi, 241); bd = np.c_[rho(th)*np.cos(th), rho(th)*np.sin(th)]
cg = contour_generator(x, x, u); dom, ball = [path(bd)], [np.sqrt(area(bd)/np.pi)]
for t in np.arange(1, 10)/10:
    ls = [np.asarray(l) for l in cg.lines(t) if len(l) > 8]
    dom.append("".join(path(l[::3]) for l in ls)); ball.append(np.sqrt(sum(map(area, ls))/np.pi))
c = (bd.max(0)+bd.min(0))/2*100
dx = "".join(f'<path d="{d}"/>' for d in dom)
bx = "".join(f'<circle r="{100*r:.1f}"/>' for r in ball)
(inc/"levels-domain.svg").write_text(f'<g transform="translate({-c[0]:.1f} {c[1]:.1f})">{dx}</g>')
(inc/"levels-ball.svg").write_text(f"<g>{bx}</g>")
lam_star = 5.783186/ball[0]**2
print(f"lambda1(Omega)={lam[0]:.3f} >= lambda1(ball)={lam_star:.3f}; extent {np.ptp(bd,0)*100}, radius {ball[0]*100:.1f}")
assert lam[0] > lam_star
