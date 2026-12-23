+++
id = "F6"
order = 6
title = "The cost of two approximations and one printed error"
script = "scripts/figure_f6_approximations.py"
artefact = "figures/f6-approximations-v1.1.0.pdf"
category = "diagnostic"
caption = """
Each series is
$C_\\ell^{\\mathrm{approximate}}/C_\\ell^{\\mathrm{fuller}}$ for standard CDM, so
the panel is scale-free and a flat line at unity is a change that costs
nothing. Two of the series are narrowing choices \\emph{Annals~II} makes, which
this bundle reproduces rather than corrects, because reproducing a paper means
reproducing its approximations (decision~S15); they are recorded as
\\textbf{A-n} in \\texttt{provenance/SOURCE-APPROXIMATIONS-v1.md}, deliberately
apart from the defects recorded as \\textbf{B-n}. The third is not a choice: it
is the cost of a printed error, \\textbf{B-18}. This is the one place these
costs are numbers rather than adjectives.\\\\[2pt]
The three costs differ by orders of magnitude, so the axis spans thirteen
decades rather than cropping them to look alike. The
visibility weighting on the gravitational source (A-1) runs from
$3\\times10^{5}$ at the quadrupole to $47$ near $\\ell=300$: it is a
\\emph{different calculation}, not a perturbation of one, which is why
\\texttt{Weighting} has no default. Stipulating $k_D$ at last scattering costs
under $10^{-6}$ across the claimed range and under $10^{-4}$ out to
$\\ell=400$. The third series drops $-aH\\Phi_A$ from~(153), which reaches the printed
oscillator~(154), and it was once named the small-scale approximation. It is
not one: \\textbf{B-18} rules the term out of the $1+3$ equations, the
commutator's $H\\tilde A_a$ in~(147) being cancelled by the lapse term in the
expansion gradient, so the step (153)$\\to$(154) is exact and the series is
what the printed term costs. It departs from unity most at \\emph{large}
scales: at $\\ell\\le7$ it leaves $10^{-7}$ to $3\\times10^{-6}$ of $C_\\ell$, and
from $\\ell\\simeq18$ it lies between $0.69$ and $1.29$. Regenerated on 18 November 2026 (\\textbf{T-197}); the
figure it replaced was drawn under the opacity weight.
\\\\[2pt]
One correction is kept because it nearly became this figure. The $k_D$
series was first computed with $k_D(\\eta)$ along the whole ray. After last
scattering $\\kappa'\\to0$, so $1/\\kappa'$ in (dif-damp) diverges and $k_D$
collapses, damping every integrated source to nothing --- a plasma formula
evaluated in a universe that no longer has a plasma. That version reported the
release's choice as costing a factor of nine at $\\ell=2$; the factor was the
artefact. Clamped to $k_D(\\min(\\eta,\\eta_*))$ the comparison is a real one.
Shaded: beyond $\\ell=20$, which this release does not claim.
"""
+++
