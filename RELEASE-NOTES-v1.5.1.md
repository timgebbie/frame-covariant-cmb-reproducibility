# v1.5.1 — the photons' exit decided over a period

This release is a patch to v1.5.0. It puts no term back and makes no new
claim: it corrects one property of v1.5.0's computation. On v1.5.0 the solved
potential dropped the photons from its constraints at the first instant their
share of the momentum budget fell below $10^{-4}$. That instant could be a
trough less than a hundredth of an oscillation wide, found or missed by where
the integrator's steps landed (T-217, T-219). Between $k\simeq899$ and $901$
the exit fell at $\eta=0.113$ or near $0.22$ by the last bit, and the transfer
moved by $1.2\times10^{-4}$ of its maximum. v1.5.1 decides the exit from the
share's mean over the coming period $2\pi/k$, in one helper,
`functions/spectra/photon_exit.py`, which the radiation-era solve and the
tight-coupling transition both call. Its test was registered in supplement
v1.5.5 before it was built, and v1.5.6 scores it: it passes, and no gate's
verdict changed. The patch comes before v1.6.0 so that v1.6.0, with its new
terms switched off, reproduces a tagged release bit for bit.

## The registered test, scored

The registration is the supplement's `sec:release-v151`. D48 measures (i) and
(ii) on F9's grid of 4481 modes, on the predecessor's path, which gate *(k)*
holds, and on A-5's, F9's own.

| score | instrument | result |
|---|---|---|
| *(i-a)* the exit is the mode's, not the integration path's | **D48** | the exit moves by at most $5.0\times10^{-11}$ when the tolerances tighten a decade, $1.4\times10^{-11}$ when the steps change and $1.7\times10^{-5}$ when the quadrature doubles to 128 samples a period, against $10^{-6}$, $10^{-6}$ and $2\times10^{-5}$; under A-5, $5.9\times10^{-12}$, $9.3\times10^{-14}$ and $7.4\times10^{-6}$ |
| *(i-b)* every place the exit moves to a later crossing, listed and counted | **D48** | 51 places on the predecessor's path and 3 under A-5, all below $k=330$, the numbers registered, and the same on two machines |
| *(ii)* the transfer against the photons kept to $\eta_0$ | **D48** | at most $1.65\times10^{-5}$ of its maximum over 109 modes ($k=710.2$), and $1.41\times10^{-6}$ over 14 under A-5, against the tolerance $10^{-4}$; v1.5.0's exit moved it by up to $2.0\times10^{-4}$ |
| *(iii)* the transfer identity at $k=900$ beside 910 | the suite | the predecessor returns step 2's record, made again with this exit and nothing else, to the last bit at all six points |
| *(iv)* every gate of v1.5.0 keeps its verdict | every gate | none changed |

From $k=899$ to 901 the exit now moves smoothly, from $\eta=0.3764$ to
$0.3758$. Under the quadrature leg ten place modes cross at another minimum,
nine on the predecessor's path and one under A-5; they are *(i-b)*'s, as
registered.

## Score (i), restated after the build

Supplement v1.5.5 registered *(i)* as the exit epoch continuous in $k$ on
F9's grid. A finite grid cannot hold or fail continuity without a scale, and
the scale first written, no jump larger than one period, had been dropped.
Restored, it is failed by the patch as built, and it stays on the record,
failed. A period's mean removes the fast oscillation T-217 found and keeps a
slower modulation; where one of its minima touches the threshold, the exit
moves to the next crossing. On the predecessor's path that happens by up to
20.3 periods ($k=1401.2$), and under A-5 by 1.26, 0.99 and 0.51 periods. Any
rule that thresholds a quantity that is not monotonic in $\eta$ has such
places. What *(i)* was registered to catch, an exit that depends on where an
integrator step lands, is scored directly by *(i-a)*, and *(i-b)* keeps the
places in view.

## What the regeneration moved

Every stamped artefact was regenerated under the new exit.

- **F9, F10 and F11 move at no printed figure.** Under A-5 the photons leave
  at the read end above $k\simeq400$ under either criterion, and below it the
  transfer moves by under $10^{-6}$ of its maximum.
- **Four numbers the supplement quotes**, each restated where it stands:
  gate *(l)*, $1.74\times10^{-8}\to1.79\times10^{-8}$ (quoted
  $1.8\times10^{-8}$); D44's rank-zero frame shift on ΛCDM,
  $1.8\times10^{-14}\to1.9\times10^{-14}$; D44's *(b)*,
  $4.1\times10^{-16}\to4.3\times10^{-16}$; D45's five slots against three in
  the band $k=2$ to 100, $4.02\to4.05$ on ΛCDM and $4.00\to4.02$ on Planck.
- **On the predecessor's path** (D46), the exit epoch: at $k=459$ from 0.229
  to 0.503, at 829 from 0.264 to 0.329, at 1500 from 0.215 to 0.349, and
  below $k=30$, where a period runs past $\eta_0$, earlier: at $k=4.01$ from
  2.587 to 2.091. Halving $\eta_i$ moves $D_\ell$ by $1.49\times10^{-7}$ of its
  maximum ($1.77\times10^{-7}$), and the frame gap is
  $1.86\times10^{-15}$ ($2.52\times10^{-15}$). With $\Phi_A=-\Phi_H$, the
  contrast to the stress, the energy constraint at the exit fails by at most
  $5.7\times10^{-4}$ ($4.0\times10^{-4}$).

## Stated limits

- **The polarised sensitivity falls outside its expectation**
  (`sec:a5-scored`). With the polarised $\bar f_2=\tfrac14$ in place of the
  released $\tfrac1{10}$, the released spectrum over the polarised one is
  1.0028, 1.0155, 1.0422 and 1.0025 at the four maxima. That is below both of
  the rows the registration expected it between, at all four, in both
  estimators, and furthest below at $\ell=840$. The rows bracket the damping
  alone, and the in-scattered slot carries $\bar f_2$ too. v1.5.0's notes did
  not state this.
- **Photons are the only radiation, and they are unpolarised.**
  $N_{\rm eff}=0$, as in the CAMB and CLASS runs drawn beside the spectrum.
  The polarised collision term is a measured sensitivity, not released.
- **The places are recorded, not removed.** On the predecessor's path they
  move with the hierarchy's closure: in the bands about them D48 counts 7, 3
  and 7 at $\ell_{\max}=32$, 48 and 64, at other $k$ each time, so they are
  the truncation's. Under A-5 it counts 3, 0 and 3, and the three return at
  64 with the same moves, so their origin is not settled. Which closure
  replaces Ma and Bertschinger's, if any, is for the v1.6.0 line, because any
  would move numbers.
- **Below $k=30$, outside *(ii)*'s sample,** the transfer moves by up to
  $3.5\times10^{-5}$ of its maximum ($k=7.25$; v1.5.0, $3.0\times10^{-5}$),
  within the tolerance. The sample gains those modes at the next
  regeneration.
- **D48's header quotes gate *(l)* at v1.5.0's $1.7\times10^{-8}$**, where
  D47 reads $1.79\times10^{-8}$. The header is in the script D48's stamp
  covers, so it is corrected at the next regeneration.
- **No claim to match CAMB or CLASS.** They are context, and the distance is
  measured, not minimised.

## Also in this release

- **The release archive is one file on every machine** (T-218). Its members
  are stored, and every header names one system. v1.5.0's archive held the
  same 357 files on Windows and on Linux but was two different files. The
  archive is now 14.3 MB where it was 10.0, and its digest is the same
  wherever it is built.
- **A resumed computation on Windows** stopped at its first checkpoint,
  because `np.load` held its cache open (T-220). The run package works around
  it, and the scripts are corrected at the next regeneration.
- **The release status shows every release its register names** (T-221).
  Its list of releases was typed and stopped at v1.5.0, so v1.5.1's row never
  appeared; the list is now read from the register.
- **The regeneration ran as the bundle's first local run package**, on six
  workers on Windows, and was gated on Linux. D48 counts the same places on
  both machines.
- The supplement's edition for this release is **v1.5.6**, and it carries its
  own revision history.

## Reproducing

```bash
python scripts/run_all.py --strict     # regenerate, fail on any drift
pytest -q
```

F9 to F11 and D44 to D48 checkpoint outside the tree and resume. D48's parts
are listed by `python scripts/diagnostic_d48_the_photons_exit.py --help`; the
harness reads its stamped record with `--replot`.

## The archive

`frame-covariant-cmb-reproducibility-v1.5.1.zip` is built by
`scripts/make_release_archive.py`. The script extracts the archive and runs
the portability and manifest gates inside it. Built from the same tree on any
machine, it is the same file, and its SHA-256 is recorded with the tag.
