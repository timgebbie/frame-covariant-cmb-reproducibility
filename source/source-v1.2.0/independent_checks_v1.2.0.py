#!/usr/bin/env python3
"""Independent checks for TG-FrameCovariantCMBR v1.2.0-arxiv.

Run from the source root with Python >= 3.10 and NumPy >= 1.24.
    python scripts/independent_checks_v1.2.0.py
    python scripts/independent_checks_v1.2.0.py --article TG-FrameCovariantCMBR-v1.2.0-arxiv.tex --json scripts/checked-with-tikz.json

The default report goes beside the script. The numerical checks run
independently of TeX. With --article, the generated TikZ styles and plots
are compared with the four files linked by the manuscript. For the upload
archive use FrameCovariantCMBR-v1.tex as the article. Use --figures to
write a standalone figure proof source in the current directory.

Based on Tim Gebbie's immutable source/source-v1.1.6/independent_checks_v1.1.6.py
and the C13b synthetic boost in tests/frame/c13_endpoint_and_late_support.py,
github.com/timgebbie/frame-covariant-cmb-reproducibility. Equation numbers follow the arXiv v1.2.0 source.
Each result is a test group. Finite ranges and prescribed spectra are stated.
This is not a Boltzmann solver, a rerun of D44/D45 or an all-rank proof.
"""
import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from fractions import Fraction as F
from math import comb, factorial as fac, log10, prod, sqrt
from pathlib import Path
import numpy as np
from numpy.polynomial.legendre import leggauss, legval, legder

results = []


def check(name, condition, **values):
    results.append(dict(check=name, status="PASS" if condition else "FAIL", **values))


def control(name, wrong_passes):
    results.append(dict(check=name, status="FAIL" if wrong_passes else "REJECTED"))


def beta(m):
    return F(fac(m), prod(range(1, 2*m, 2)))


def energy():
    # E^3 exp(-E) as the distribution. Differentiate first, then use
    # Gauss-Laguerre on the polynomial multiplying exp(-E).
    x, w = np.polynomial.laguerre.laggauss(24)
    for l in (2, 4, 9):
        integral = w @ (x**7 - (5-l)*x**6)
        check(f"Direct lower shear energy integral, rank {l}",
              abs(integral/fac(6)-(l+2)) < 1.e-10, coefficient=float(integral/fac(6)))
    control("Reversed lower shear sign", abs(integral/fac(6)+(l+2)) < 1.e-10)
    for l in range(4, 301):
        c = F((l+1)*(l+2), (2*l+3)*(2*l+5))
        # Transcribed rows. Internal sum and energy weights only.
        rows = [(l-1, 1, 0, l+3, l),
                (l+1, F(l+1,2*l+3), -l-1, -F((l+1)*(l-2),2*l+3), -l-1),
                (l-2, 1, 0, l+2, l-1),
                (l+2, c, -F((l+1)*(l+2),2*l+3), -(l-1)*c, -l-2),
                (l, F(2*l,2*l+3), -l, F(5*l,2*l+3), F(-1,2)),
                (l, 0, -l, -l, None)]
        if not all((4+m)*r+t == total and (p is None or (p+3)*r == total)
                   for m,r,t,total,p in rows):
            raise ArithmeticError(f"Table I, rank {l}")
    check("Table I, six row sums and five energy weights, ranks 4-300", True)
    check("Quadrupole shear coefficient", 4*F(4,7) + 2*F(4,7)-2 == F(10,7))


# Sparse exact polynomials in three Cartesian coordinates. This keeps the
# off-axis tests independent of the aligned Legendre calculation and SymPy.
class Poly(dict):
    def __add__(self, q):
        out = Poly(self)
        for k, v in q.items():
            out[k] = out.get(k, 0) + v
            if not out[k]:
                del out[k]
        return out

    def __mul__(self, q):
        if not isinstance(q, Poly):
            return Poly({k:v*q for k,v in self.items() if v*q})
        out = Poly()
        for a,u in self.items():
            for b,v in q.items():
                k = tuple(i+j for i,j in zip(a,b))
                out[k] = out.get(k, 0) + u*v
        return Poly({k:v for k,v in out.items() if v})

    __rmul__ = __mul__

    def __sub__(self,q):
        return self + (-1)*q

    def __pow__(self,n):
        out = Poly({(0,0,0):F(1)})
        for _ in range(n):
            out = out*self
        return out

    def d(self,i):
        return Poly({tuple(a-(i==j) for j,a in enumerate(k)):v*k[i]
                     for k,v in self.items() if k[i]})


def psum(it):
    return sum(it, Poly())


xyz = [Poly({k:F(1)}) for k in [(1,0,0),(0,1,0),(0,0,1)]]
r2 = psum(x*x for x in xyz)


def lap(p):
    return psum(p.d(i).d(i) for i in range(3))


def harmonic(p,m):
    out, a = p, F(1)
    for k in range(1,m//2+1):
        p = lap(p)
        a = -a/(2*k*(2*m-2*k+1))
        out = out+a*(r2**k)*p
    return out


def pstf():
    x,y,z = xyz
    v = (x+2*y+2*z)*F(1,3)
    S = [[2,1,-1],[1,-3,2],[-1,2,1]]
    A = [2,-1,3]
    dot = lambda a,b: psum(u*w for u,w in zip(a,b))
    se = [dot(row,xyz) for row in S]
    ae, see = dot(A,xyz), dot(se,xyz)
    for m in range(1,7):
        H = harmonic(z**m+2*x**m-v**m,m)
        grad = [H.d(i) for i in range(3)]
        low = F(1,m)*dot(A,grad)
        high = harmonic(ae*H,m+1)
        mid = harmonic(F(1,m)*dot(se,grad),m)
        up = harmonic(see*H,m+2)
        down = Poly() if m==1 else F(1,m*(m-1))*psum(
            S[i][j]*grad[i].d(j) for i in range(3) for j in range(3))
        turn = dot([(-1)*y-2*z,z+x,2*x-y],grad)
        checks = [
            bool(H) and not lap(H),
            ae*H == high+F(m,2*m+1)*r2*low,
            r2*dot(A,grad)-m*ae*H == (-m)*high+F(m*(m+1),2*m+1)*r2*low,
            F(1,m)*dot(se,grad) == mid+F(m-1,2*m-1)*r2*down,
            see*H == up+F(2*m,2*m+3)*r2*mid+F(m*(m-1),(2*m+1)*(2*m-1))*r2**2*down,
            r2*dot(se,grad)-m*see*H == (-m)*up+F(3*m,2*m+3)*r2*mid+
                F(m*(m-1)*(m+1),(2*m-1)*(2*m+1))*r2**2*down,
            not lap(turn)]
        check(f"Off-axis PSTF products, screen generators and rotation, rank {m}",
              all(checks), identities=len(checks))
        if m == 3:
            control("Trace contamination", not lap(r2*H))
    for m in range(1,9):
        h = harmonic(z**m,m)
        norm = sum(v*v*F(prod(fac(a) for a in k),fac(m)) for k,v in h.items())
        check(f"Tensor norm, contraction and dimension, rank {m}",
              norm == beta(m) and F(1,m)*h.d(2) == F(m,2*m-1)*harmonic(z**(m-1),m-1)
              and comb(m+2,2)-comb(m,2)==2*m+1)


def aligned():
    # Rodrigues formula, distinct from the Cartesian harmonic projection.
    x = xyz[0]
    one = x**0
    def L(m):
        return beta(m)*psum(F((-1)**j*fac(2*m-2*j),2**m*fac(j)*fac(m-j)*fac(m-2*j))
                            *x**(m-2*j) for j in range(m//2+1))
    for m in range(1,15):
        h = L(m)
        d = (one-x*x)*h.d(0)
        tail = Poly() if m<2 else F(m*m*(m-1)**2*(m+1),
                          (2*m-3)*(2*m-1)**2*(2*m+1))*L(m-2)
        integral = sum(v*F(1,k[0]+1) for k,v in (h*h).items() if k[0]%2==0)
        check(f"Legendre recursion, generators, normalisation, rank {m}",
              x*h == L(m+1)+F(m*m,4*m*m-1)*L(m-1)
              and d == (-m)*L(m+1)+F(m*m*(m+1),4*m*m-1)*L(m-1)
              and x*d == (-m)*L(m+2)+F(m*(m+1),(2*m-1)*(2*m+3))*h+tail
              and integral == beta(m)**2/(2*m+1))
    for l in range(4,301):
        # Convert the two raising coefficients by beta ratios, and check
        # both beta factors of the weak-coupling estimate.
        upperA = F((l+1)*(l+2),2*l+3)*beta(l+1)/beta(l)
        upperS = F((l+3)*(l+1)*(l+2),(2*l+3)*(2*l+5))*beta(l+2)/beta(l)
        same = l*(F(l,2*l-1)-F((l+1)**2,4*(l+1)**2-1)-F(l**2,4*l**2-1))
        if not (upperA == F((l+1)**2*(l+2),(2*l+1)*(2*l+3))
                and upperS == F((l+1)**2*(l+2)**2*(l+3),(2*l+1)*(2*l+3)**2*(2*l+5))
                and same == F(l*(l+1),(2*l-1)*(2*l+3))
                and (2*l-1)*beta(l)/beta(l-1)==l
                and (2*l+3)*beta(l)/beta(l+1)==F((2*l+3)*(2*l+1),l+1)):
            raise ArithmeticError(f"Aligned coefficients or J12 at rank {l}")
    check("Aligned coefficients and weak-coupling weights J12, ranks 4-300", True)


def collision():
    mu,w = leggauss(32)
    gains = [3/8*np.dot(w,(1+mu**2)*legval(mu,[0]*l+[1])) for l in range(13)]
    check("Unpolarised Thomson gain, ranks 0-12, Eq. (38)",
          np.allclose(gains,[1,0,.1]+[0]*10,atol=1e-13,rtol=0))
    control("Polarised value in the unpolarised quadrupole", abs(gains[2]-.25)<1.e-12)
    # Multiplication by mu, including the normalisation of both monic PSTF bases.
    ok = True
    for l in range(4,201):
        lower = np.polynomial.legendre.legmulx([0]*(l+1)+[1.])[l]
        upper = np.polynomial.legendre.legmulx([0]*(l-1)+[1.])[l]
        ok &= abs(lower - (l+1)/(2*l+3)) < 1.e-13
        ok &= abs(upper*float(beta(l-1)/beta(l))-1) < 1.e-13
    check("Explicit brightness velocity products, Eq. (40), ranks 4-200",ok)


def boost():
    # C13b. One photon, common physical endpoints. Directional temperature
    # contains the unenhanced Doppler term as well as angular relabelling.
    b = .002
    mu = np.linspace(-1.,1.,20001)
    t = [1.,0.,3.e-4,2.e-4,1.e-4]
    def sky(u,v):
        return sqrt(1-v*v)/(1+v*u)*legval((u+v)/(1+v*u),t)
    m = (mu-b)/(1-b*mu)
    D = (1-b*mu)/sqrt(1-b*b)
    err = np.max(np.abs(sky(m,b)/D-legval(mu,t)))
    check("C13b inverse boost on 20001 rays", err<1.e-14, max_error=err)
    check("Appendix I Doppler fourth power on the same rays",
          np.max(np.abs(sky(m,b)**4-D**4*legval(mu,t)**4))<8.e-15)
    h = 1.e-4
    gen = (1-mu**2)*legval(mu,legder(t))-mu*legval(mu,t)
    err = np.max(np.abs((sky(mu,h)-sky(mu,-h))/(2*h)-gen))
    check("Full linear temperature generator",err<1.e-7,max_error=err)
    x,w = leggauss(64)
    for k,want in [(1,b*(-1+.8*t[2])),(2,2*b*b/3+9*b*t[3]/7)]:
        da = (2*k+1)/2*np.dot(w,(sky(x,b)-legval(x,t))*legval(x,[0]*k+[1]))
        check(f"C13b raw rank {k} difference",abs(da-want)<1.e-8,actual=da,predicted=want)
    # Test independent grad(v) components and the acceleration transformation
    # using spatial projection of (u+v)^b grad_b(u+v)^a to first order.
    e = np.array([2.,-3.,6.])/7
    P = np.eye(3)-np.outer(e,e)
    v,dv = np.array([.2,-.1,.03]),np.array([.4,.2,-.3])
    H = .7
    grad = np.zeros((4,4))
    grad[1:,1:] = H*np.eye(3)
    grad[1:,0] = dv
    check("Acceleration boost expansion term, Eq. (8)",
          np.allclose((grad@np.r_[1.,v])[1:],dv+H*v,atol=1.e-15,rtol=0))
    worst = 0.
    for J in np.eye(9).reshape(9,3,3):
        S = (J+J.T)/2-np.trace(J)*np.eye(3)/3
        R = (J-J.T)/2
        worst = max(worst,np.linalg.norm(P@((S+R)@e-J@e)))
    check("Projected shear and rotation, nine gradient basis matrices, Eq. (9)",
          worst<1.e-14,max_error=worst)
    # I5, coefficient of a noncommuting first-order operator product.
    g = np.array([[0,1],[2,-1]],dtype=int)
    w = np.diag([2,3])
    A = np.array([[3,2],[-1,4]],dtype=int)
    lhs = (g-3*w)@A-A@(g-4*w)
    comm = (g-4*w)@A-A@(g-4*w)
    check("Energy-normalised brightness commutator",np.array_equal(lhs,comm+w@A))
    control("Omit the energy-normalisation term",np.array_equal(lhs,comm))


def geometry():
    # Build the linear spatial connection from dg_ij = 2 delta_ij dPhi.
    I = np.eye(3,dtype=int)
    def connection(u):
        dg = 2*np.einsum('ij,k->ijk',I,u)
        return (dg+dg.swapaxes(1,2)-dg.transpose(2,0,1))//2
    for v in ([1,2,-2],[2,0,3]):
        M = np.outer(v,v)
        dG = np.stack([connection(row) for row in M])
        R = np.einsum('kkij->ij',dG)-np.einsum('jkik->ij',dG)
        check("Conformal Ricci Hessian "+str(v),np.array_equal(R,-M-I*np.trace(M)))
    e = np.array([2.,-3.,6.])/7
    g = np.array([2,-1,4])
    # Sum the connection acting on every tensor index, then normalise.
    for m in range(1,5):
        H = harmonic(xyz[0]**m+2*xyz[2]**m,m)
        val = lambda p: sum(float(c)*np.prod(e**np.array(k)) for k,c in p.items())
        dH = np.array([val(H.d(i)) for i in range(3)])
        raw = np.einsum('ijk,i,j,k',connection(g),e,e,dH)
        check(f"Spatial connection and normalisation, rank {m}",
              abs(raw-m*(g@e)*val(H)-(g-(g@e)*e)@dH)<1.e-13)
    # Projected tensor components treated as independent variables.
    for ths,DA,AA,pi,E,ss in np.eye(6,dtype=int):
        ds = DA-F(2,3)*int(ths)+AA-ss-E+F(int(pi),2)
        if -ds-ths+DA+AA+pi != E+F(int(pi),2)-F(int(ths),3)+ss:
            raise ArithmeticError("Gauss/shear cancellation")
    check("Gauss substitution (54)-(55), six basis components",True)
    a,q,H0,Om,D,Ddot,delta,H = map(F,[2,3,5,7,11,13,17,19])
    phi0 = 3*H0**2*Om*delta/(2*q*q)
    phi = phi0*D/a
    dot = phi0*(Ddot-H*D)/a
    check("Growth factor, physical k=q/a, J9-J10",
          -2*(q/a)**2*(dot+H*phi)/(3*H0**2*Om/a**3)==-Ddot*delta)
    # The unpropagated integral fails the characteristic equation.
    t,k,z,u = .8,1.7,.23,.41
    sol = lambda t,z: (np.sin(k*z)-np.sin(k*(z-u*t)))/(k*u)
    naive = lambda t,z: t*np.cos(k*z)
    h = 1.e-5
    def residual(f):
        return (f(t+h,z)-f(t-h,z)+u*(f(t,z+h)-f(t,z-h)))/(2*h)-np.cos(k*z)
    check("Free propagation of a cosine source",abs(residual(sol))<1.e-9)
    control("Unpropagated time integral",abs(residual(naive))<1.e-9)


def distances():
    x,w = leggauss(96)
    def quad(f,a,b):
        return (b-a)/2*np.dot(w,f((x+1)*(b-a)/2+a))
    force = lambda u: u+3*u**2+u**3
    W = lambda u,t: 1-u/t
    for t in (.2,.5,.8):
        full = lambda s: -quad(lambda u: W(u,s)*force(u)/u,0,s)
        foreground = -(1/t-1)*quad(force,0,t)
        rear = -quad(lambda u: W(u,1)*force(u)/u,t,1)
        check(f"Source-distance split H4, source fraction {t}",
              abs(full(1)-full(t)-foreground-rear)<1.e-13 and foreground<0 and rear<0)
        check(f"Integrated efficiency, source fraction {t}",
              abs(quad(lambda u:W(u,1),0,t)/quad(lambda u:W(u,t),0,t)-(2-t))<1.e-13)
        direct = quad(lambda u: -(u*u/2+u**3+u**4/4),0,t)
        check(f"Distance factor by parts, source fraction {t}",
              abs(direct+quad(lambda u:(t-u)*force(u),0,t))<1.e-13)
    control("Single kernel for every source",abs(full(1)-full(.5))<1.e-13)
    half = lambda u: 1+u/np.sqrt(1+u*u)
    integral = quad(lambda u:(1+u*u)**(-1.5),-1,1)
    check("Point-mass bending Fig. 1",abs(integral-(half(1)-half(-1)))<1.e-13
          and abs(integral/2-1/sqrt(2))<1.e-13)


def flat_sky():
    # Coefficients of L^4 in the gain term, in the 2D angular measure.
    moment = lambda n: F(comb(n,n//2),2**n) if n%2==0 else F(0)
    a,b = moment(2),moment(4)
    check("Appendix C leading loss cancellation and derivative coefficients",
          a==F(1,2) and b/2==F(3,16) and 2*a+(a-b)/2==F(17,16))
    control("Use the 3D spherical measure on the flat sky",a==F(1,3))
    # Gaussian counterexample to independent factorisation.
    x,y,_ = xyz
    p = x*x*(F(3,5)*x+F(4,5)*y)**2
    moment = lambda n: F(0) if n%2 else F(prod(range(1,n,2)))
    fourth = sum(v*moment(k[0])*moment(k[1]) for k,v in p.items())
    check("Correlated Gaussian fourth moment",fourth==1+2*F(3,5)**2)
    control("Independent factorisation with nonzero correlation",fourth==1)


def kernel(r,nr,na):
    x,w=leggauss(nr);t=.75+x*.25;L=t*r
    W=w*(t-.5)**2*(1-t)**2
    mu=np.cos(np.arange(na)*2*np.pi/na)
    return L,W,mu
def power(r,nr,na,spectrum):
    L,W,mu=kernel(r,nr,na)
    q=L[:,None]
    x=np.sqrt(1+q*q-2*mu*q)
    gainloss=((mu-q)**2*spectrum(x)-mu**2).mean(axis=1)
    return np.dot(W*L**3,gainloss)/np.dot(W,L**5)
def variance(m,loss_weight=1.):
    L,W,mu=kernel(.4,80,512)
    u,w=leggauss(160)
    gain=loss=0.
    for ell,v in zip((u+1)*m/2,w):
        q=L[:,None]
        gain+=v*ell*np.dot(W*L**3,((ell*mu-q)**2*np.exp(-.5*(ell**2+q**2-2*ell*q*mu))).mean(axis=1))
        loss+=v*ell**3*.5*np.exp(-ell**2/2)*np.dot(W,L**3)
    return (gain-loss_weight*loss)/gain

def convolution():
    delta = 0.
    for r in (.025,.05,.1,.2,.4):
        vals = []
        for n in range(5):
            f = lambda x:x**(-n)
            a = power(r,80,512,f)
            b = power(r,160,1024,f)
            vals.append(b)
            delta = max(delta,abs(a-b))
        check(f"C, power laws n=0..4 at r={r}",abs(vals[0]-1)<1.e-11
              and abs(vals[2])<1.e-11 and vals[1]>vals[3]>0 and vals[4]>.5,
              residuals=vals)
        if r==.025:
            check("C, five rounded values at r=0.025",np.allclose(vals,
                  [1,.312510,0,.062510,.500205],atol=5.e-7,rtol=0.))
        if r==.4:
            check("C, n=4 at r=0.4",abs(vals[4]-.558941)<5.e-7)
    # Separate the reported platform-dependent refinement from a portable bound.
    check("C, doubled quadrature (portable tolerance 1e-11)",delta<1.e-11,
          maximum_change=delta,below_published_3e_14=bool(delta<3.e-14))
    for s,want,tol in [(.6,.92,.005),(.06,29.1,.05)]:
        value = power(.1,160,1024,lambda x:np.exp(-.5*((x-1)/s)**2))
        dev = 100*abs(value/(1-3/(16*s*s))-1)
        check(f"C, Gaussian width {s}",abs(dev-want)<tol,deviation_percent=dev)
    v4,v8 = variance(4),variance(8)
    check("C, independent integrated gain and loss, cutoffs 4 and 8",
          abs(v4+.00142)<5.e-6 and abs(v8+1.38e-12)<5.e-14,
          relative_residual_4=v4,relative_residual_8=v8)
    control("Omit loss in the variance integral",abs(variance(8,0.))<1.e-10)


def linear_identity():
    # A manufactured history, independent of the cosmological evolution.
    # W(0)=K(1)=K'(1)=0 eliminates both surface terms. The frame shift
    # leaves G=C1_grav-C2' and v+C2 fixed. This is NOT D44 or D45.
    x,w = leggauss(32)
    t,w = (1+x)/2,w/2
    W,V = t*t,2*t
    K,K1,K2 = t*(1-t)**2,1-4*t+3*t*t,6*t-4
    G,G1 = 1+t+t*t,1+2*t
    C0 = t**3+3
    B = 2*t+t**3
    terms = [-V*G*K, -V*B*K1, W*(C0-G1)*K]
    summed = w@sum(terms)
    errors = []
    for shift in (0.,.7):
        C2 = t*t+shift*t
        C1g = G+2*t+shift
        v = B-C2
        direct = w@(W*(C0*K+C1g*K1+C2*K2)-V*v*K1)
        errors.append(abs(direct-summed))
    check("Synthetic linear three-term integration by parts, two representations",
          max(errors)<2.e-14,max_error=max(errors))
    control("Weight the integrated source by visibility",
            abs(w@(terms[0]+terms[1]+V*(C0-G1)*K)-direct)<2.e-14)


def phases():
    for m in range(1,9):
        phase = lambda n,t: np.cos(t-n*np.pi/2)
        d = lambda n,t: -np.sin(t-n*np.pi/2)
        t = np.array([.1,.7,1.9])
        check(f"Real gradient and divergence phases, rank {m}",
              np.max(abs(d(m,t)+phase(m+1,t)))<1.e-13 and
              np.max(abs(d(m+1,t)-phase(m,t)))<1.e-13
              and beta(m+1)/beta(m)==F(m+1,2*m+1))


def figure_checks():
    for l in range(3,2001):
        _,short,r,d = coeff(l)
        if not 0 < d < .1 or abs(short-r+d)>2.e-16:
            raise ArithmeticError(f"Fig. 3 sign at rank {l}")
    check("Fig. 3, exact brackets and positive inset (74)-[(72)-(73)], all 1998 ranks",
          abs(2000**2*d-.5)<.001,scaled_inset=2000**2*d,scaled_signed_residual=-2000**2*d)
    control("Reverse the sign of the inset",abs(-2000**2*d-.5)<.001)
    check("Fig. 3 large-rank coefficients and rank-preserving limit",
          all(abs(a-b)<1.e-6 for a,b in zip((-(L-1)/L,(L+1)*(L+2)/((2*L+3)*L),
          -(L-2)/L,(L+3)*(L+1)*(L+2)/((2*L+3)*(2*L+5)*L),3*L/(2*L+3)),
          (-1,.5,-1,.25,1.5))))
    return [ray(),efficiency(),threadings()]


def verify_article(article, plots):
    """Check the fixed, ordered set of figure inputs relative to the article."""
    source = article.read_text(encoding='utf8')
    names = ['styles', 'two_halves', 'efficiency', 'threadings_residual']
    refs = [f'figures/{name}.tex' for name in names]
    expected = [styles, *plots]
    inputs = re.findall(r'(?m)^[ \t]*\\input\{(figures/[^}]+)\}[ \t]*%?[ \t]*$', source)
    if inputs:
        errors = []
        if inputs != refs or source.count(r'\input{figures/') != len(refs):
            errors.append('Expected one input for each figure and the styles in manuscript order')
        if r'\begin{tikzpicture}' in source or styles in source:
            errors.append('Unexpected inline copy')
        for ref, block in zip(refs, expected):
            path = article.parent / ref
            if not path.is_file() or path.read_text(encoding='utf8').rstrip('\n') != block:
                errors.append(ref)
        check("TikZ styles and all three linked plots match the generated source",
              not errors, inputs=inputs, mismatches=errors)
    else:
        positions = [source.find(block) for block in expected]
        check("TikZ styles and all three plots match the article exactly",
              all(source.count(block) == 1 for block in expected)
              and positions == sorted(positions))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', type=Path,default=Path(__file__).resolve().with_name('independent-results_v1.2.0.json'))
    parser.add_argument('--figures',action='store_true')
    parser.add_argument('--article',type=Path)
    args = parser.parse_args()
    if args.json.suffix.lower() != '.json':
        parser.error('--json requires a .json filename')
    for test in (energy,pstf,aligned,collision,boost,linear_identity,geometry,distances,
                 flat_sky,convolution,phases):
        test()
    figures = figure_checks()
    if args.article:
        verify_article(args.article, figures)
    if args.figures:
        Path('CMBR-figures-v1.2.0.tex').write_text(proof(figures),encoding='utf8')
    count = Counter(row['status'] for row in results)
    out = dict(paper='TG-FrameCovariantCMBR-v1.2.0-arxiv',
               sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               python=sys.version.split()[0],numpy=np.__version__,by_status=dict(count),
               scope=['Synthetic endpoint and integration tests. D44 and D45 are external repository results.',
                      'Table I row sums test transcribed coefficients. PSTF generators are checked independently.',
                      'Finite ranks and prescribed spectra. No nonlinear hierarchy solve or measured spectrum.'],
               checks=results)
    args.json.write_text(json.dumps(out,indent=2,default=lambda x:x.item(),allow_nan=False)+'\n',encoding='utf8')
    print(json.dumps(out['by_status']),args.json)
    for row in results:
        if row['status']=='FAIL':
            print('FAIL',row['check'])
    return int(bool(count['FAIL']))

styles=r"""\usepackage{tikz}
\usetikzlibrary{arrows.meta}
\tikzset{
  cmb plot/.style={x=1bp,y=1bp,line join=round,
    every node/.style={inner sep=0pt,outer sep=0pt,font=\fontsize{9}{11}\selectfont}},
  cmb axis/.style={line width=.62bp},
  cmb tick/.style={line width=.55bp},
  cmb guide/.style={line width=.5bp,black!32},
  cmb main/.style={line width=1.18bp},
  cmb alt/.style={line width=1.12bp,black!62,dash pattern=on 4bp off 2.3bp},
  cmb label/.style={font=\fontsize{10}{12}\selectfont},
  cmb small/.style={font=\fontsize{8}{9.5}\selectfont},
  cmb arrow/.style={line width=.88bp,-{Stealth[length=4.6bp,width=4bp]}}
}"""
def fmt(v):
    return ('%.4f'%v).rstrip('0').rstrip('.') or '0'
def xy(x,y):
    return '('+fmt(x)+','+fmt(y)+')'
def curve(pts,style):
    # Simplify only where the plotted polyline differs by less than 0.008 bp
    # in the vertical coordinate. Retain all turns in the low-rank data.
    def reduce(i,j):
        if j-i==1:return [pts[i]]
        x0,y0=pts[i];x1,y1=pts[j]
        err,k=max((abs(y-y0-(x-x0)*(y1-y0)/(x1-x0)),k)
                  for k,(x,y) in enumerate(pts[i+1:j],i+1))
        return [pts[i]] if err<.008 else reduce(i,k)+reduce(k,j)
    keep=reduce(0,len(pts)-1)+[pts[-1]]
    a=[xy(*pt) for pt in keep]
    return r'\draw['+style+'] plot coordinates {\n  '+'\n  '.join(' '.join(a[i:i+5]) for i in range(0,len(a),5))+'\n};\n'
def start(w,h):
    return r'\begin{tikzpicture}[cmb plot]'+'\n'+r'\path[use as bounding box] (0,0) rectangle '+xy(w,h)+';\n'
end=r'\end{tikzpicture}'
def axes(left,bottom,right,top,xt,yt,inset=False):
    small=',cmb small' if inset else ''
    tick=2.3 if inset else 3.5
    s=r'\draw[cmb axis] '+xy(left,bottom)+' rectangle '+xy(right,top)+';\n'
    for x,l in xt:
        s+=r'\draw[cmb tick] '+xy(x,bottom)+' -- ++'+xy(0,tick)+' '+xy(x,top)+' -- ++'+xy(0,-tick)+';\n'
        s+=r'\node[anchor=north'+small+'] at '+xy(x,bottom-4)+' {$'+l+'$};\n'
    for y,l in yt:
        s+=r'\draw[cmb tick] '+xy(left,y)+' -- ++'+xy(tick,0)+' '+xy(right,y)+' -- ++'+xy(-tick,0)+';\n'
        s+=r'\node[anchor=east'+small+'] at '+xy(left-5,y)+' {$'+l+'$};\n'
    return s
# Figure 1. Both contributions have the same accumulated magnitude.
def half(u):return 1+u/sqrt(1+u*u)
def ray():
    s=start(370.6,229.056)
    x=lambda u:198+27*u
    y=lambda a:37+41*a
    s+=r"""% Units GM/b. Each half is 1+u/sqrt(1+u^2), u=z/b.
\draw[cmb guide] (36,119) -- (360,119) (36,201) -- (360,201);
"""
    s+=axes(36,33,360,222,[(x(u),str(u)) for u in range(-6,7,2)],[(y(a),str(a)) for a in range(5)])
    for m,sty in [(1,'cmb alt'),(2,'cmb main')]:
        s+=curve([(x(i/200),y(m*half(i/200))) for i in range(-1200,1201)],sty)
    return s+r"""\draw[fill=white,line width=.9bp] (198,119) circle[radius=2.15bp];
\node[anchor=east] at (185,136) {half by closest approach};
\node[anchor=west] at (258,177) {sum};
\node[anchor=west,black!72] at (258,98) {each half};
\node[anchor=east,black!72] at (351,211) {$4GM/b$};
\node[anchor=east,black!72] at (351,129) {$2GM/b$};
\node[cmb label] at (198,8) {position along the ray, $z/b$};
\node[cmb label,rotate=90] at (9,127.5) {accumulated deflection $[GM/b]$};
"""+end
# Figure 2. Use exact line segments to the source, with no extension behind it.
def efficiency():
    s=start(315,315)
    x=lambda t:44+252*t
    y=lambda a:37+246*a
    s+=axes(44,37,301,298,[(x(t),str(t)) for t in (0,.2,.5,.8,1.0)],[(y(a),'%.2f'%a) for a in (0,.25,.5,.75,1)])
    s+=r"""% W = 1 - chi/chi_s up to the source. Dashed line for last scattering.
\draw[cmb alt] (44,283) -- (296,37);
\foreach \endpoint in {94.4,170,245.6}{
  \draw[cmb main] (44,283) -- (\endpoint,37);
  \draw[fill=white,line width=.82bp] (\endpoint,37) circle[radius=1.9bp];
}
\node[cmb small] at (67,51) {$\chi_s{=}0.2\,\chi_*$};
\node[cmb small] at (131,51) {$\chi_s{=}0.5\,\chi_*$};
\node[cmb small] at (204,51) {$\chi_s{=}0.8\,\chi_*$};
\node[anchor=east,align=right,black!72] at (288,147) {last-scattering\\kernel};
\node[cmb label] at (172.5,10) {lens distance $\chi/\chi_*$};
\node[cmb label,rotate=90] at (10,167.5) {lensing efficiency $(\chi_s-\chi)/\chi_s$};
% Ratio of the two foreground integrals for 0.05 <= chi_s/chi_* <= 1.
\draw[cmb guide] (190,202) -- (288,202);
"""
    s+=axes(190,198,288,279,[(190,'0'),(239,'0.5'),(288,'1.0')],[(202,'1.0'),(239,'1.5'),(276,'2.0')],True)
    return s+r"""\draw[line width=1bp] (194.9,272.3) -- (288,202);
\node[cmb small] at (239,287) {foreground weight ratio};
\node[cmb small] at (239,179) {$\chi_s/\chi_*$};
"""+end
# Figure 3. Ranks are integers. Evaluate the brackets before taking any logs.
def coeff(l):
    n=F(2*(2*l*l+2*l-1),(2*l-1)*(2*l+3))
    den=(2*l-3)*(2*l-1)*(2*l+3)*(2*l+5)
    c=F(3*(4*l**4+8*l**3-11*l*l-15*l+6),den)
    r=F(l*(l+1),(2*l-1)*(2*l+3))
    if not (n==F((l+1)*(l+2),2*l+3)-F(l*(l-1),2*l-1)): raise ArithmeticError(f"Fig. 3, rank {l}")
    if not (c==F((l+1)*(l+2)*(l+3),(2*l+3)*(2*l+5))-F(l*(l-1)*(l-2),(2*l-1)*(2*l-3))): raise ArithmeticError(f"Fig. 3, rank {l}")
    if not (r==l*(F(l,2*l-1)-F((l+1)**2,(2*l+1)*(2*l+3))-F(l*l,(2*l-1)*(2*l+1)))): raise ArithmeticError(f"Fig. 3, rank {l}")
    d=r-(n-c)
    if not (d==F(4*(2*l*l+2*l-3),den)): raise ArithmeticError(f"Fig. 3, rank {l}")
    if not (.2055<n-c<F(1,4)<r<.2715 and 1e-7<d<.1): raise ArithmeticError(f"Fig. 3, rank {l}")
    return l,float(n-c),float(r),float(d)
data=[coeff(l) for l in range(3,2001)]
L=10**8
def threadings():
    s=start(289.068,418.255)
    s+=r"""% (a) Both ladders use the same vertical positions.
\node at (9,408) {(a)};
\node[cmb label] at (69,405) {Newtonian $A_a$};
\node[cmb label] at (220,405) {CDM $\sigma_{ab}$};
\foreach \yy/\rank/\lhs/\rhs in {380/{\ell+2}/28/63,346/{\ell+1}/63/28,
  278/{\ell-1}/63/28,244/{\ell-2}/28/63}{
  \draw[black!\lhs,line width=.78bp] (35,\yy) -- (103,\yy);
  \draw[black!\rhs,line width=.78bp] (186,\yy) -- (254,\yy);
  \node[anchor=east,black!78] at (28,\yy) {$\rank$};
  \node[anchor=west,black!78] at (261,\yy) {$\rank$};
}
\draw[line width=1.28bp] (35,312) -- (103,312) (186,312) -- (254,312);
\node[anchor=east] at (28,312) {$\ell$};
\node[anchor=west] at (261,312) {$\ell$};
\draw[cmb arrow] (84,314) .. controls (97,322) and (97,336) .. (84,344);
\draw[cmb arrow] (54,310) .. controls (41,302) and (41,288) .. (54,280);
\node at (70,329) {$+\ell/2$};
\node at (66,295) {$-\ell$};
\draw[cmb arrow] (236,314) .. controls (252,330) and (252,362) .. (236,378);
\draw[cmb arrow] (203,310) .. controls (187,294) and (187,262) .. (203,246);
\node at (222,363) {$+\ell/4$};
\node at (215,261) {$-\ell$};
\draw[cmb arrow] (209,313) .. controls (206,330) and (234,330) .. (231,313);
\node at (220,335) {$O(1)$};
\draw[{Stealth[length=4.6bp,width=4bp]}-{Stealth[length=4.6bp,width=4bp]},line width=.88bp]
  (116,312) -- (173,312);
\node at (144.5,326) {$\hat\tau=\tau-v_ae^a$};
\node[black!75] at (144.5,299) {one relabelling};
% (b) Horizontal axis logarithmic, vertical axis linear.
\node at (9,221) {(b)};
"""
    def logx(l):return log10(l/3)/log10(2000/3)
    x=lambda l:49+234*logx(l)
    y=lambda a:33+184*(a-.2055)/.066
    s+=axes(49,33,283,217,[(x(10**i),'10' if i==1 else '10^'+str(i)) for i in (1,2,3)],
            [(y(a),t) for a,t in [(.21,'0.210'),(.23,'0.230'),(.25,'1/4'),(.27,'0.270')]])
    for k in range(4):
        for m in range(2,10):
            l=m*10**k
            if 3<l<2000:s+=r'\draw[line width=.4bp] '+xy(x(l),33)+' -- ++(0,2) '+xy(x(l),217)+' -- ++(0,-2);\n'
    s+=r'\draw[cmb guide] '+xy(49,y(.25))+' -- '+xy(283,y(.25))+';\n'
    s+=curve([(x(l),y(r)) for l,n,r,d in data],'cmb alt')
    s+=curve([(x(l),y(n)) for l,n,r,d in data],'cmb main')
    s+=r"""\node[anchor=west,black!72] at (97,177) {rank-preserving coupling};
\node[anchor=west] at (72,113) {Newtonian less CDM};
\node[cmb label] at (166,8) {multipole $\ell$};
\node[cmb label,rotate=90] at (7,125) {$O(1)$ coefficient};
% Log-log inset. The full interval 3 to 2000 fits inside the vertical range.
"""
    xi=lambda l:189+83*logx(l)
    yi=lambda d:57+73*(log10(d)+7)/6
    s+=axes(189,57,272,130,[(xi(10),'10'),(xi(1000),'10^3')],[(yi(10**i),'10^{'+str(i)+'}') for i in (-6,-3)],True)
    s+=curve([(xi(l),yi(d)) for l,n,r,d in data],'line width=1bp')
    return s+r"""\node[cmb small] at (230.5,139) {difference $\to 1/(2\ell^2)$};
\node[cmb small] at (230.5,40) {$\ell$};
"""+end

def proof(figs):
    return r"""\documentclass{article}
\usepackage{lmodern,amsmath,amssymb}
"""+styles+r"""
\pagestyle{empty}
\begin{document}
\pdfhorigin=0pt\pdfvorigin=0pt
\newcommand{\cmbpage}[1]{%
  \setbox0=\hbox{#1}%
  \pdfpagewidth=\wd0\pdfpageheight=\dimexpr\ht0+\dp0\relax
  \shipout\box0}
"""+''.join('\\cmbpage{%\n'+s+'%\n}\n' for s in figs)+'\\end{document}\n'


if __name__ == "__main__":
    sys.exit(main())

