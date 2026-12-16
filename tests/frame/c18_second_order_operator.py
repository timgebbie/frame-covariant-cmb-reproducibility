#!/usr/bin/env python3
"""C18 -- the second-order operator's coefficients, at every rank, in index algebra.

WHAT IS AT ISSUE.  v1.6.0 puts back the kinematic couplings of Paper 1's
exact hierarchy, Eq. (16) of v1.1.6, which is MGE99's Eq. (71) with its
rank-lowering shear sign corrected: the acceleration, the shear and the
vorticity acting on the brightness multipoles, with coefficients that grow
with the rank.  At first order every one of them is a product of two
first-order quantities and is dropped; at second order they are v1.6.0's
terms.  Paper 1 derives them in Sec. III C by PSTF reduction and collects them
in Table I as a redshift part 4r and an aberration part nr+t.  Before any of
v1.6.0 is built, this file derives them again from the Liouville operator
itself, Eq. (20):

    dPi/dt  =  -4 (Theta/3 + A_a e^a + sigma_ab e^a e^b) Pi
               + K_perp^a dPi/de^a ,
    K^a     =  A^a + sigma^a_b e^b + eps^a_bc e^b omega^c          (19),

acting on a brightness of one rank n with every PSTF component free, and
reads off what lands at every rank l.

CLAUDE.md 3b: an l-weight is settled in index algebra or it is not settled --
no plane wave, no test field, no Legendre projection, no aligned or l = 2
specialisation.  The tool here is the one statement about functions on the
sphere that needs no harmonic basis: a PSTF tensor of rank n contracted with
e^{A_n} is a harmonic polynomial of degree n, and every polynomial restricted
to r = 1 splits uniquely into harmonic pieces (the Fischer decomposition),
the piece of degree l being its rank-l part.

THE DERIVATION, in five steps.

 C18a  the rank projection.  The harmonic part of a homogeneous polynomial
       Q of degree d in three dimensions is
           pi_d(Q) = sum_j c_j r^{2j} Lap^j Q ,
           c_0 = 1,  c_j / c_{j-1} = -1 / (2j (2d - 2j + 1)) ,
       checked here to return a harmonic polynomial whose remainder is
       divisible by r^2, at every degree used.

 C18b  the operator on every component.  For each source rank n, each of the
       2n+1 independent components of the brightness and each component of
       the kinematics (three of A, five of sigma, three of omega), the
       redshift and the aberration are applied exactly and projected onto
       every rank l.  By linearity that is the general PSTF brightness and
       the general kinematics, off any symmetry axis.

 C18c  the structures.  Each (field, n -> l) pair has one PSTF structure,
           A_b tau^{bA_l}                 (n = l+1)
           A^<a_l tau^{A_{l-1}>           (n = l-1)
           sigma_bc tau^{bcA_l}           (n = l+2)
           sigma_b^<a_l tau^{A_{l-1}>b    (n = l)
           sigma^<a_l a_{l-1} tau^{A_{l-2}>   (n = l-2)
           omega^b eps_bc^<a_l tau^{A_{l-1}>c (n = l) ,
       each built from its own contraction, and the coefficient is read by
       exact proportionality on every component.  The parity zeros are
       checked too: A reaches l +- 1 only, sigma l and l +- 2, omega l.

 C18d  every rank.  The same coefficients in closed form, in a symbolic n:
       the Laplacian chains Lap((A.e)P) = 2 A.grad P, Lap(sigma_ee P) = 4X,
       Lap X = 2Y, with X = (sigma.e).grad P and Y = sigma_bc d^b d^c P,
       each checked in C18b at every rank computed, fed through c_1 and c_2
       of C18a with d symbolic.  The closed forms then hold at every rank,
       and the ranks computed in C18b confirm them.

 C18e  against Paper 1 v1.1.6.  Table I's two columns, Eq. (16)'s six
       coefficients (their sum, on its left-hand side), Eqs. (53) and (72)
       (the aberration alone, the Newtonian pair and the CDM triple, with
       c_2 = (l+1)(l+2)/((2l+3)(2l+5))), Eq. (75)'s coefficients, which are
       (53)'s, and the large-l brackets of Eq. (22).

 CONTROLS.  (i) the parity zeros of C18c; (ii) the l-2 shear coupling as
 MGE99's Eq. (71) prints it, -(l+2) on the left-hand side, is refused at every
 rank; (iii) the vorticity row has no redshift part, since eps_bcd e^b e^c
 omega^d vanishes; (iv) the redshift column is bounded in l and every O(l)
 coefficient is aberration, so no threading can move the growth into the
 redshift.

No project code is imported; `_common` checks that before anything runs.

Written by P1-T on 2026-12-15 for supplement v1.6.2, where
`sec:v160-construction` registers it as gate (n), before any of v1.6.0 is
built.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sympy as sp

#: The one source for this check's wording in docs/THEORY-AUDIT.md.
AUDIT_TITLE = "The second-order operator's coefficients at every rank"
AUDIT_PROSE = (
    "The Liouville operator, redshift $-4(\\tfrac13\\Theta+A_ae^a+\\sigma_{ab}e^ae^b)\\Pi$ "
    "and aberration $K_\\perp^a\\partial\\Pi/\\partial e^a$ with "
    "$K^a=A^a+\\sigma^a{}_be^b+\\varepsilon^a{}_{bc}e^b\\omega^c$, acts on a brightness of "
    "one rank with every PSTF component free, and its part at rank $\\ell$ is read by the "
    "Fischer decomposition of polynomials on the sphere, with no harmonic basis, plane "
    "wave or aligned configuration. It returns the six kinematic coefficients of "
    "Paper~1's Eq.~(16), each as a redshift part bounded in $\\ell$ plus an aberration "
    "part, at every rank computed and in closed form in a symbolic rank: the "
    "rank-lowering shear coupling is $+(\\ell+2)$ on the left-hand side, and MGE99's "
    "printed $-(\\ell+2)$ is refused at every rank. The aberration parts alone are the "
    "Newtonian pair and the CDM triple, Eqs.~(53) and (72), and their limits at large $\\ell$ "
    "are the brackets of Eq.~(22). Every coefficient that grows with $\\ell$ is "
    "aberration."
)

from _common import finish, report

x, y, z = sp.symbols('x y z')
G = (x, y, z)
LMAX = 8                       # output ranks 1..LMAX; source ranks up to LMAX+2
FAILS = []


def check(tag, ok, msg=''):
    report(f"C18  {tag}", ok, msg)
    if not ok:
        FAILS.append(tag)


def P(expr):
    return sp.Poly(expr, *G, domain='QQ')


ZERO = P(0)
R2 = P(x**2 + y**2 + z**2)
E = [P(x), P(y), P(z)]


def lap(p):
    return p.diff(x).diff(x) + p.diff(y).diff(y) + p.diff(z).diff(z)


def grad(p):
    return [p.diff(v) for v in G]


def homogeneous_parts(p):
    parts = {}
    for mon, co in p.terms():
        d = sum(mon)
        parts[d] = parts.get(d, ZERO) + P(co * x**mon[0] * y**mon[1] * z**mon[2])
    return parts


def pi_top(q, d):
    """The harmonic part of a homogeneous polynomial of degree d (C18a)."""
    res, term, r2j, c = q, q, P(1), sp.Integer(1)
    for j in range(1, d // 2 + 1):
        term = lap(term)
        if term.is_zero:
            break
        c = c * sp.Rational(-1, 2 * j * (2 * d - 2 * j + 1))
        r2j = r2j * R2
        res = res + term * r2j * c
    return res


PROJ_CHECKS = {'harmonic': True, 'divisible': True, 'count': 0}


def rank_part(p, l):
    """The rank-l part of a polynomial read as a function on r = 1."""
    parts = homogeneous_parts(p)
    degs = [d for d in parts if d >= l and (d - l) % 2 == 0]
    if not degs:
        return ZERO
    D = max(degs)
    H = ZERO
    for d in degs:
        H = H + parts[d] * R2 ** ((D - d) // 2)
    d = D
    while True:
        h = pi_top(H, d)
        PROJ_CHECKS['count'] += 1
        if not lap(h).is_zero:
            PROJ_CHECKS['harmonic'] = False
        if d == l:
            return h
        q, r = (H - h).div(R2)
        if not r.is_zero:
            PROJ_CHECKS['divisible'] = False
        H, d = q, d - 2


def harmonic_basis(n):
    """2n+1 independent harmonic polynomials of degree n: every PSTF component."""
    B = []
    for c in (0, 1):
        for a in range(n - c + 1):
            B.append(pi_top(P(x**a * y**(n - c - a) * z**c), n))
    return B


def ratio(h, s):
    """c with h = c s exactly, or None if no such c (s nonzero)."""
    for mon, co in s.terms():
        if co != 0:
            c = h.coeff_monomial(mon) / co
            return c if (h - s * c).is_zero else None
    return None


# ---------------------------------------------------------------- the kinematics
A_COMPS = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
S_COMPS = []
for (i, j) in [(0, 0), (1, 1)]:
    m = [[0] * 3 for _ in range(3)]
    m[i][j] = 1
    m[2][2] = -1
    S_COMPS.append(m)
for (i, j) in [(0, 1), (0, 2), (1, 2)]:
    m = [[0] * 3 for _ in range(3)]
    m[i][j] = m[j][i] = 1
    S_COMPS.append(m)
W_COMPS = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]


def eps(i, j, k):
    return sp.LeviCivita(i, j, k)


def edot(vec):
    return E[0] * vec[0] + E[1] * vec[1] + E[2] * vec[2]


def operator_parts(field, comp, p):
    """(redshift, aberration) acting on the brightness polynomial p."""
    gp = grad(p)
    e_grad = E[0] * gp[0] + E[1] * gp[1] + E[2] * gp[2]
    if field == 'A':
        K = [P(comp[0]), P(comp[1]), P(comp[2])]
        ke = edot(comp)
        red = p * ke * (-4)
    elif field == 'sigma':
        K = [E[0] * comp[i][0] + E[1] * comp[i][1] + E[2] * comp[i][2] for i in range(3)]
        ke = E[0] * K[0] + E[1] * K[1] + E[2] * K[2]
        red = p * ke * (-4)
    else:  # omega
        K = [sum((E[j] * (eps(i, j, k) * comp[k]) for j in range(3) for k in range(3)), ZERO)
             for i in range(3)]
        ke = E[0] * K[0] + E[1] * K[1] + E[2] * K[2]
        red = ZERO
    ab = K[0] * gp[0] + K[1] * gp[1] + K[2] * gp[2] - ke * e_grad
    return red, ab, ke


def structure(field, comp, p, n, l):
    """The one PSTF structure for (field, n -> l), from its own contraction."""
    gp = grad(p)
    if field == 'A':
        if n == l + 1:                      # A_b tau^{bA_l}
            return (gp[0] * comp[0] + gp[1] * comp[1] + gp[2] * comp[2]) * sp.Rational(1, n)
        if n == l - 1:                      # A^<a_l tau^{A_{l-1}>
            return rank_part(p * edot(comp), l)
    if field == 'sigma':
        if n == l + 2:                      # sigma_bc tau^{bcA_l}
            Y = sum((gp[i].diff(G[j]) * comp[i][j] for i in range(3) for j in range(3)), ZERO)
            return Y * sp.Rational(1, n * (n - 1))
        if n == l:                          # sigma_b^<a_l tau^{A_{l-1}>b
            se = [E[0] * comp[i][0] + E[1] * comp[i][1] + E[2] * comp[i][2] for i in range(3)]
            X = se[0] * gp[0] + se[1] * gp[1] + se[2] * gp[2]
            return rank_part(X * sp.Rational(1, n), l)
        if n == l - 2:                      # sigma^<a_l a_{l-1} tau^{A_{l-2}>
            se = [E[0] * comp[i][0] + E[1] * comp[i][1] + E[2] * comp[i][2] for i in range(3)]
            return rank_part(p * (E[0] * se[0] + E[1] * se[1] + E[2] * se[2]), l)
    if field == 'omega' and n == l:         # omega^b eps_bc^<a_l tau^{A_{l-1}>c
        t = sum((E[a] * gp[c] * (eps(b, c, a) * comp[b])
                 for a in range(3) for b in range(3) for c in range(3)), ZERO)
        return t * sp.Rational(1, n)
    return None


SHIFTS = {'A': (1, -1), 'sigma': (2, 0, -2), 'omega': (0,)}
COMPS = {'A': A_COMPS, 'sigma': S_COMPS, 'omega': W_COMPS}

# ---------------------------------------------------------------- C18a, C18b, C18c
print("C18a-c  the operator on every component, projected onto every rank")
BASES = {}
basis_ok = True
for n in range(0, LMAX + 4):
    B = harmonic_basis(n)
    M = sp.Matrix([[b.coeff_monomial(m) for m in
                    [(a, n - a - c, c) for c in (0, 1) for a in range(n - c + 1)]] for b in B])
    basis_ok &= (M.rank() == 2 * n + 1) and all(lap(b).is_zero for b in B)
    BASES[n] = B
check("the harmonic basis", basis_ok,
      f"2n+1 independent harmonic polynomials at every degree 0..{LMAX + 3}")

chain_ok = True
measured = {}                 # (field, shift, l) -> (redshift, aberration)
parity_ok = True
for field in ('A', 'sigma', 'omega'):
    for l in range(1, LMAX + 1):
        for n in range(max(0, l - 3), l + 4):
            shift = n - l
            reds, abes, consistent = set(), set(), True
            for comp in COMPS[field]:
                for p in BASES[n]:
                    red, ab, ke = operator_parts(field, comp, p)
                    hr, ha = rank_part(red, l), rank_part(ab, l)
                    if shift not in SHIFTS[field]:
                        parity_ok &= hr.is_zero and ha.is_zero
                        continue
                    s = structure(field, comp, p, n, l)
                    if s is None or s.is_zero:
                        consistent &= hr.is_zero and ha.is_zero
                        continue
                    cr, ca = ratio(hr, s), ratio(ha, s)
                    if cr is None or ca is None:
                        consistent = False
                        continue
                    reds.add(cr)
                    abes.add(ca)
                    # the Laplacian chains C18d rests on, checked where they apply
                    if field == 'A':
                        gp = grad(p)
                        Ag = gp[0] * comp[0] + gp[1] * comp[1] + gp[2] * comp[2]
                        chain_ok &= (lap(p * edot(comp)) - Ag * 2).is_zero
                    if field == 'sigma':
                        gp = grad(p)
                        se = [E[0] * comp[i][0] + E[1] * comp[i][1] + E[2] * comp[i][2]
                              for i in range(3)]
                        Xp = se[0] * gp[0] + se[1] * gp[1] + se[2] * gp[2]
                        Yp = sum((gp[i].diff(G[j]) * comp[i][j]
                                  for i in range(3) for j in range(3)), ZERO)
                        Q1 = p * (E[0] * se[0] + E[1] * se[1] + E[2] * se[2])
                        chain_ok &= (lap(Q1) - Xp * 4).is_zero
                        chain_ok &= (lap(Xp) - Yp * 2).is_zero
                        chain_ok &= lap(Yp).is_zero
            if shift in SHIFTS[field] and n >= 0:
                if not consistent or len(reds) != 1 or len(abes) != 1:
                    check(f"{field}: n = l{shift:+d} at l = {l} reads one coefficient",
                          False, f"redshift {reds}, aberration {abes}")
                else:
                    measured[(field, shift, l)] = (reds.pop(), abes.pop())

check("the rank projection", PROJ_CHECKS['harmonic'] and PROJ_CHECKS['divisible'],
      f"{PROJ_CHECKS['count']} projections, each harmonic, each remainder divisible by r^2")
check("one coefficient per structure, on every component", not FAILS,
      f"{len(measured)} (field, n, l) entries, each the same exact rational on all "
      f"components of the brightness and of the kinematics")
check("the parity zeros", parity_ok,
      "A reaches l +- 1 only, sigma l and l +- 2, omega l only, at every rank computed")
check("the Laplacian chains", chain_ok,
      "Lap((A.e)P) = 2 A.grad P; Lap(sigma_ee P) = 4X; Lap X = 2Y; Lap Y = 0, on every component")

# ---------------------------------------------------------------- C18d  closed forms in n
print()
print("C18d  the closed forms, with the rank symbolic")
nn, L = sp.symbols('n l', positive=True)


def c1(d):
    return sp.Rational(-1, 2) / (2 * d - 1)


def c2(d):
    return sp.Rational(1, 8) / ((2 * d - 1) * (2 * d - 3))


# (A.e) P_n = H_{n+1} + k_A * (A.grad P_n), from c_1 at d = n+1 and Lap = 2 A.grad P
k_A = sp.simplify(-c1(nn + 1) * 2)
# X = S_n + k_X * Y, from c_1 at d = n and Lap X = 2Y
k_X = sp.simplify(-c1(nn) * 2)
# sigma_ee P_n = H_{n+2} + q_S * S_n + q_Y * Y, from c_1, c_2 at d = n+2 and the chains
q_X = sp.simplify(-c1(nn + 2) * 4)                     # r^2 coefficient of X
q_Y0 = sp.simplify(-c2(nn + 2) * 8)                    # r^4 coefficient of Y
q_S = q_X
q_Y = sp.simplify(q_X * k_X + q_Y0)
# structures: A.grad P_n = n [A_b tau^{bA}], S_n = n [sigma_b^<a tau^{A>b}],
#             Y = n(n-1) [sigma_bc tau^{bcA}], H's carry unit weight, omega n [.]
closed = {}
# A:  aberration A.grad P - n (A.e) P ;  redshift -4 (A.e) P
closed[('A', 1)] = (sp.simplify(-4 * k_A * nn), sp.simplify((1 - nn * k_A) * nn))     # n = l+1
closed[('A', -1)] = (sp.Integer(-4), sp.simplify(-nn))                                # n = l-1
# sigma:  aberration X - n sigma_ee P ;  redshift -4 sigma_ee P
closed[('sigma', 2)] = (sp.simplify(-4 * q_Y * nn * (nn - 1)),
                        sp.simplify((k_X - nn * q_Y) * nn * (nn - 1)))                  # n = l+2
closed[('sigma', 0)] = (sp.simplify(-4 * q_S * nn), sp.simplify((1 - nn * q_S) * nn))  # n = l
closed[('sigma', -2)] = (sp.Integer(-4), sp.simplify(-nn))                            # n = l-2
closed[('omega', 0)] = (sp.Integer(0), sp.simplify(nn))                               # n = l


def at_l(expr, shift):
    return sp.factor(sp.simplify(expr.subs(nn, L + shift)))


agree = True
for (field, shift), (cr, ca) in closed.items():
    for l in range(1, LMAX + 1):
        if (field, shift, l) in measured:
            mr, ma = measured[(field, shift, l)]
            agree &= (sp.simplify(at_l(cr, shift).subs(L, l) - mr) == 0
                      and sp.simplify(at_l(ca, shift).subs(L, l) - ma) == 0)
check("the closed forms meet every rank computed", agree,
      f"{len(measured)} entries at l = 1..{LMAX}")

# ---------------------------------------------------------------- C18e  against Paper 1
print()
print("C18e  against Paper 1 v1.1.6")
c2_paper = (L + 1) * (L + 2) / ((2 * L + 3) * (2 * L + 5))
paper_lhs = {   # Eq. (16), left-hand side, as Paper 1 prints it
    ('A', 1): -(L + 1) * (L - 2) / (2 * L + 3),
    ('A', -1): (L + 3),
    ('sigma', 2): -(L - 1) * (L + 1) * (L + 2) / ((2 * L + 3) * (2 * L + 5)),
    ('sigma', 0): 5 * L / (2 * L + 3),
    ('sigma', -2): (L + 2),
    ('omega', 0): -L,
}
paper_aberration = {   # Eqs. (53) and (72), the aberration alone, as a source
    ('A', 1): (L + 1) * (L + 2) / (2 * L + 3),
    ('A', -1): -(L - 1),
    ('sigma', 2): (L + 3) * c2_paper,
    ('sigma', 0): 3 * L / (2 * L + 3),
    ('sigma', -2): -(L - 2),
    ('omega', 0): L,
}
derived = {k: (at_l(cr, k[1]), at_l(ca, k[1])) for k, (cr, ca) in closed.items()}
ok16 = all(sp.simplify(-(derived[k][0] + derived[k][1]) - paper_lhs[k]) == 0 for k in paper_lhs)
check("Eq. (16): all six coefficients, in closed form", ok16,
      "; ".join(f"{k[0]} n=l{k[1]:+d}: {sp.factor(-(derived[k][0] + derived[k][1]))}"
                for k in paper_lhs))
okab = all(sp.simplify(derived[k][1] - paper_aberration[k]) == 0 for k in paper_aberration)
check("Eqs. (53), (72): the aberration alone", okab,
      "the Newtonian pair, the CDM triple with c_2 = (l+1)(l+2)/((2l+3)(2l+5)), and omega")
check("Eq. (75): the relabelling carries (53)'s coefficients",
      okab, "the relabelling is (53) with A -> v_C, so its coefficients are the A row's")
okred = all(sp.limit(derived[k][0], L, sp.oo).is_finite for k in derived)
oklim = all(sp.limit(derived[k][1] / L, L, sp.oo) == v for k, v in
            {('A', 1): sp.Rational(1, 2), ('A', -1): -1, ('sigma', 2): sp.Rational(1, 4),
             ('sigma', -2): -1, ('sigma', 0): 0, ('omega', 0): 1}.items())
check("the redshift column is bounded in l", okred,
      "4r stays finite as l -> oo in every row: every O(l) coefficient is aberration")
check("Eq. (22): the large-l brackets", oklim,
      "l[1/4 sigma tau_{l+2} - sigma tau_{l-2} - A tau_{l-1} + 1/2 A tau_{l+1} + omega tau_l]")
check("the vorticity row has no redshift part", derived[('omega', 0)][0] == 0,
      "eps_bcd e^b e^c omega^d vanishes identically")

print()
print("NEGATIVE CONTROL  MGE99's Eq. (71) prints the l-2 shear coupling as -(l+2)")
printed = -(L + 2)
refused = all(sp.simplify(printed.subs(L, l) - paper_lhs[('sigma', -2)].subs(L, l)) != 0
              and (-(measured[('sigma', -2, l)][0] + measured[('sigma', -2, l)][1])
                   != printed.subs(L, l))
              for l in range(2, LMAX + 1))
check("the misprint is refused at every rank", refused,
      f"derived +(l+2) on the left-hand side at l = 2..{LMAX} and in closed form; "
      f"-(l+2) differs at every rank")

print()
print("FAILURES:", FAILS if FAILS else "none")
finish({"ranks": f"1..{LMAX}", "entries": len(measured),
        "projections": PROJ_CHECKS['count'],
        "c2": str(sp.factor(c2_paper)),
        "shear_rank_lowering_lhs": str(sp.factor(paper_lhs[('sigma', -2)]))})
