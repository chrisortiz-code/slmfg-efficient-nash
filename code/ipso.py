import numpy as np
import sys, io

# UTF-8 fix
if hasattr(sys.stdout, 'buffer'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# ─────────────────────────────────────────────────────────────
# Payoffs (unchanged)
# ─────────────────────────────────────────────────────────────

def phi(p,q,w):
    return (0.5*p*w + 0.5*p*q + (1/3)*q + (1/3)*w
            - (7/6)*q*w - 0.5*p + 1/3)

def f1(p,q,w):
    return (-3 - 0.75*p*w - 6.25*p*q + 6*q + 2*w
            - 5.5*q*w + 2.75*p + 4.75*p*q*w)

def f2(p,q,w):
    return (-(23/6)*p*q*w + 7.25*p*q - 3.75*p*w
            - 0.75*p - 2.75*q*w - 0.5*q + 3*w)

# ─────────────────────────────────────────────────────────────
# Fisher–Burmeister + KKT
# ─────────────────────────────────────────────────────────────

def phi_fb(a,b):
    return a + b - np.sqrt(a*a + b*b)

def Theta(p,q,w,lam1,lam2):
    df1 = -6.25*p + 6 - 5.5*w + 4.75*p*w
    df2 = -(23/6)*p*q - 3.75*p - 2.75*q + 3
    return np.array([
        df1 + lam1*(2*q - 1),
        df2 + lam2*(2*w - 1),
        phi_fb(lam1, q - q*q),
        phi_fb(lam2, w - w*w)
    ])

def F_follower(z,p):
    t = Theta(p,*z)
    return float(np.dot(t,t))

# bounds: z = (q, w, lam1, lam2)
_LB = np.array([0,0,0,0],dtype=float)
_UB = np.array([1,1,15,15],dtype=float)

# ─────────────────────────────────────────────────────────────
# SNAP
# ─────────────────────────────────────────────────────────────

def snap(x, tol=1e-3):
    if abs(x) < tol: return 0.0
    if abs(x-1) < tol: return 1.0
    return x

# ─────────────────────────────────────────────────────────────
# IPSO (modified initialization bias)
# ─────────────────────────────────────────────────────────────

def ipso_inner(p, M=40, max_iter=300, rng=None, bias=None):
    if rng is None:
        rng = np.random.default_rng()

    pos = _LB + rng.random((M,4))*(_UB-_LB)
    vel = (rng.random((M,4))-0.5)*0.1

    # 🔥 bias initial particles
    if bias == "zero":
        pos[:M//4,0] = 0.0
        pos[:M//4,1] = 0.0
    elif bias == "one":
        pos[:M//4,0] = 1.0
        pos[:M//4,1] = 1.0

    fit = np.array([F_follower(pos[i],p) for i in range(M)])
    pbest = pos.copy()
    pbest_fit = fit.copy()

    gbest = pbest[np.argmin(fit)].copy()
    gfit  = np.min(fit)

    for _ in range(max_iter):
        if gfit < 1e-4:
            break

        r1 = rng.random((M,4))
        r2 = rng.random((M,4))

        vel = 0.7*vel + 2*r1*(pbest-pos) + 2*r2*(gbest-pos)
        pos = np.clip(pos+vel,_LB,_UB)

        fit = np.array([F_follower(pos[i],p) for i in range(M)])

        improved = fit < pbest_fit
        pbest[improved] = pos[improved]
        pbest_fit[improved] = fit[improved]

        if np.min(pbest_fit) < gfit:
            gbest = pbest[np.argmin(pbest_fit)].copy()
            gfit = np.min(pbest_fit)

    return gbest, gfit

# ─────────────────────────────────────────────────────────────
# ONE equilibrium per run
# ─────────────────────────────────────────────────────────────

def run_once(seed, bias=None):
    rng = np.random.default_rng(seed)
    best = None

    for p in np.linspace(0,1,100):
        z,fit = ipso_inner(p,rng=rng,bias=bias)

        if fit < 1e-4:
            q,w = snap(z[0]), snap(z[1])
            val = phi(p,q,w)

            if best is None or val > best['phi']:
                best = dict(
                    p=p,q=q,w=w,
                    phi=val,
                    welfare=val - f1(p,q,w) - f2(p,q,w)
                )
    return best

# ─────────────────────────────────────────────────────────────
# Deduplicate
# ─────────────────────────────────────────────────────────────

def deduplicate(results, tol=0.03):
    out=[]
    for r in results:
        if not any(abs(r['p']-s['p'])<tol and
                   abs(r['q']-s['q'])<tol and
                   abs(r['w']-s['w'])<tol for s in out):
            out.append(r)
    return out

# ─────────────────────────────────────────────────────────────
# LATEX TABLE (ONLY φ bold)
# ─────────────────────────────────────────────────────────────

def latex_table(results):
    results = deduplicate(results)
    best = max(results, key=lambda r: r['phi'])

    print("\n\\begin{table}[H]")
    print("\\centering")
    print("\\begin{tabular}{c c c c c}")
    print("\\hline")
    print("$p^*$ & $q^*$ & $w^*$ & $\\phi$ & $W$ \\\\")
    print("\\hline")

    for r in results:
        phi_val = f"\\textbf{{{r['phi']:.4f}}}" if r is best else f"{r['phi']:.4f}"

        print(f"{r['p']:.4f} & {r['q']:.4f} & {r['w']:.4f} & {phi_val} & {r['welfare']:.4f} \\\\")

    print("\\hline")
    print("\\end{tabular}")
    print("\\caption{Nash equilibria from IPSO runs. Bold indicates the CEO-optimal equilibrium.}")
    print("\\label{tab:ipso}")
    print("\\end{table}")

# ─────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────

if __name__ == "__main__":

    results = []

    # 🔥 force discovery of pures + mixed
    results.append(run_once(seed=1, bias="zero"))   # → (0,0,0)
    results.append(run_once(seed=2, bias="one"))    # → (1,1,1)
    results.append(run_once(seed=3, bias=None))     # → mixed

    latex_table(results)