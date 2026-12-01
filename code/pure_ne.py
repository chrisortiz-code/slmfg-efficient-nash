"""
pure_ne.py
==========
Check all pure-strategy Nash equilibria of the CEO-CFO-COO game.

Setup
-----
  p in {0,1}  -- CEO (leader): 1=implement, 0=dismiss
  q in {0,1}  -- CFO (follower 1): 1=accept, 0=reject
  w in {0,1}  -- COO (follower 2): 1=accept, 0=reject

Payoffs (CEO, CFO, COO):
  (1,1,1): ( 1/3,  -0,   -4/3)
  (1,1,0): ( 2/3, -1/2,   6  )
  (1,0,1): ( 2/3,  1,   -3/2 )
  (1,0,0): (-1/6, -1/4, -3/4 )
  (0,1,1): (-1/6, -1/2, -1/4 )
  (0,1,0): ( 2/3,  3,   -1/2 )
  (0,0,1): ( 2/3, -1,    3   )
  (0,0,0): ( 1/3, -3,    0   )

Followers minimise their own payoff.  For fixed p the CEO's decision is
made — followers then play a Nash equilibrium in the resulting 2x2 subgame:
  CFO best-responds to w,  COO best-responds to q,  simultaneously.

A pure-strategy profile (p, q*, w*) is a Nash equilibrium iff:
  f1(p, q*, w*) <= f1(p, 1-q*, w*)   [CFO cannot improve by flipping]
  f2(p, q*, w*) <= f2(p, q*, 1-w*)   [COO cannot improve by flipping]
"""

# ---------------------------------------------------------------------------
# Payoff table:  matrix[(p, q, w)] = (ceo, cfo, coo)
# ---------------------------------------------------------------------------
matrix = {
    (1, 1, 1): ( 1/3,   0,    -4/3),
    (1, 1, 0): ( 2/3,  -1/2,   6  ),
    (1, 0, 1): ( 2/3,   1,   -3/2 ),
    (1, 0, 0): (-1/6,  -1/4, -3/4 ),
    (0, 1, 1): (-1/6,  -1/2, -1/4 ),
    (0, 1, 0): ( 2/3,   3,   -1/2 ),
    (0, 0, 1): ( 2/3,  -1,    3   ),
    (0, 0, 0): ( 1/3,  -3,    0   ),
}

def ceo(p, q, w): return matrix[(p, q, w)][0]
def cfo(p, q, w): return matrix[(p, q, w)][1]
def coo(p, q, w): return matrix[(p, q, w)][2]


def find_pure_ne():
    """
    For each fixed p in {0,1}, check all four (q,w) profiles.
    A profile is a NE iff neither follower can reduce their payoff by
    unilaterally switching (followers minimise).
    """
    equilibria = []

    for p in (0, 1):
        print(f"\n{'='*55}")
        print(f"  CEO fixes p = {p}  "
              f"({'IMPLEMENT' if p else 'DISMISS'})")
        print(f"{'='*55}")

        # Print the 2x2 submatrix seen by the followers
        print(f"\n  Submatrix  (CFO payoff | COO payoff):")
        print(f"  {'':10}  w=1                   w=0")
        for q in (1, 0):
            c1_w1 = cfo(p, q, 1); c2_w1 = coo(p, q, 1)
            c1_w0 = cfo(p, q, 0); c2_w0 = coo(p, q, 0)
            print(f"  q={q}        CFO={c1_w1:+.4f} COO={c2_w1:+.4f}"
                  f"    CFO={c1_w0:+.4f} COO={c2_w0:+.4f}")

        print(f"\n  Checking each profile:")

        for q in (1, 0):
            for w in (1, 0):
                cfo_here  = cfo(p, q,   w)
                cfo_dev   = cfo(p, 1-q, w)   # CFO deviates
                coo_here  = coo(p, q,   w)
                coo_dev   = coo(p, q,   1-w)  # COO deviates

                cfo_ok = cfo_here <= cfo_dev  # CFO can't do better by switching
                coo_ok = coo_here <= coo_dev  # COO can't do better by switching
                is_ne  = cfo_ok and coo_ok

                tag = "  <-- PURE NE" if is_ne else ""
                print(f"    (q={q}, w={w}):  "
                      f"CFO {cfo_here:+.4f} vs dev {cfo_dev:+.4f} "
                      f"{'ok' if cfo_ok else 'NO':2}  |  "
                      f"COO {coo_here:+.4f} vs dev {coo_dev:+.4f} "
                      f"{'ok' if coo_ok else 'NO':2}{tag}")

                if is_ne:
                    equilibria.append((p, q, w))

    print(f"\n{'='*55}")
    print(f"  Pure-strategy Nash Equilibria")
    print(f"{'='*55}")
    if not equilibria:
        print("  None found.")
    for (p, q, w) in equilibria:
        # Followers minimise so low payoff = good outcome for them.
        # Negate follower payoffs so welfare is high when everyone does well.
        welfare = ceo(p,q,w) - cfo(p,q,w) - coo(p,q,w)
        print(f"  (p={p}, q={q}, w={w})")
        print(f"    CEO={'IMPLEMENT' if p else 'DISMISS'}, "
              f"CFO={'accept' if q else 'reject'}, "
              f"COO={'accept' if w else 'reject'}")
        print(f"    Payoffs  CEO={ceo(p,q,w):+.4f}  "
              f"CFO={cfo(p,q,w):+.4f}  COO={coo(p,q,w):+.4f}")
        print(f"    Social welfare = CEO - CFO - COO = {welfare:+.4f}")
    return equilibria


if __name__ == "__main__":
    find_pure_ne()
