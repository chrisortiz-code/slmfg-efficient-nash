# Problem Reduction of Single-Leader Multi-Follower Games

**Gabe Damore and Chris Ortiz** · MATH 3P99 (Game Theory), Brock University · March 2026

📄 **[Read the paper (PDF)](paper/paper.pdf)** · 🖥️ [Slides](slides/slides.pdf)

## Overview

A *single-leader multi-follower game* (SLMFG) is a Stackelberg game: a leader commits to a strategy, and several followers then play a Nash equilibrium among themselves in response. Finding the leader's best move is a bilevel optimization problem, and these are NP-hard in general.

This project studies a published reduction of SLMFGs (Liu & Jia, 2021) that turns the followers' equilibrium conditions into a single function that can be searched numerically. We:

- **Re-examined the existence argument.** The reduction cites Yu & Wang (2008) for the existence of an equilibrium. We show that Yu's theorem needs compactness, convexity and hemicontinuity conditions on the strategy sets and constraint map, which the original assumptions leave out. We state these conditions explicitly.
- **Derived the reduction step by step.** For a fixed leader action, the KKT conditions are sufficient for each follower's best response under convexity. The complementarity conditions are rewritten with the Fischer–Burmeister function, $\phi^{FB}(a,b) = a + b - \sqrt{a^2+b^2}$, giving a scalar merit function $F = \lVert\Theta\rVert^2$ that is zero exactly at a follower Nash equilibrium.
- **Applied it to a worked example.** A three-player corporate decision (a CEO leader with CFO and COO followers) is solved analytically, including the pure equilibria and a mixed equilibrium candidate.
- **Approximated it numerically.** A particle-swarm search minimizes the merit function over sampled leader strategies, and its result is compared with the analytic solution.
- **Compared two kinds of equilibrium.** In the example, the equilibrium the leader prefers (highest CEO payoff) is not the *efficient* one that maximizes total welfare across all players.

## Repository layout

```
paper/
  paper.pdf              final paper (21 pages)
  source/                LaTeX source, bibliography and figures
code/
  pure_ne.py             enumerates the pure-strategy Nash equilibria of the CEO–CFO–COO game
  ipso.py                particle-swarm search over the Fischer–Burmeister merit function
visualizations/          interactive HTML visuals made for the presentation (open in a browser)
  constrained-binding.html, constrained-nonbinding.html   KKT geometry: active vs. inactive constraint
  fisher-burmeister.html                                  the Fischer–Burmeister surface in R^3
  pso-viz.html                                            particle swarm optimization in motion
slides/slides.pdf        presentation slides
```

## Running the code

Requires Python 3 and NumPy.

```bash
python code/pure_ne.py   # checks every pure profile; prints the pure equilibria and their welfare
python code/ipso.py      # sweeps 100 leader strategies p in [0,1], runs the swarm for each,
                         # and prints a LaTeX table of the equilibria found
```

**What to expect:**

- `pure_ne.py` is deterministic and reproduces the two pure equilibria in the paper's Table 1: (0,0,0) and (1,1,1).
- `ipso.py` is stochastic. It typically finds a mixed equilibrium near the paper's analytic candidate (p\* ≈ 0.6, CEO payoff φ ≈ 0.52), but the exact values vary from run to run. For example, one run gave (0.576, 0.168, 0.869) with φ = 0.519, compared with (0.603, 0.146, 0.848) with φ = 0.518 in the paper.
- The pure rows in the paper's table come from the boundary analysis in `pure_ne.py`.

**Implementation note:** `ipso.py` is a standard global-best particle swarm (inertia 0.7, c₁ = c₂ = 2), with optional biased initialization that seeds some particles at the strategy-space corners. The immune-selection step of Immune PSO described in the paper is not part of this script.

## References

The full bibliography is in [`paper/source/references.bib`](paper/source/references.bib). Key sources:

- Liu & Jia (2021), *An Intelligent Algorithm for Solving the Efficient Nash Equilibrium of a Single-Leader Multi-Follower Game*: the reduction studied here.
- Yu & Wang (2008), *An Existence Theorem for Equilibrium Points for Multi-Leader-Follower Games*.
- Hansen, Jaumard & Savard (1992), *New Branch-and-Bound Rules for Bilevel Linear Programming*: NP-hardness.
- Murty & Kabadi (1985), *Some NP-Complete Problems in Quadratic and Nonlinear Programming*.
- Jiao et al. (2012) and Jiang et al. (2018): Immune PSO and its convergence.
- van den Bergh & Engelbrecht (2006): PSO particle trajectories.
