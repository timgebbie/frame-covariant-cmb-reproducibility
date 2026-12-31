#!/usr/bin/env python3
"""Conformity gate for the supplement's voice, the README's maths spans and
notation leakage.  Standard library only.

It gates four things, each of which has already cost this bundle something:

  D  no maths span in the README files is butted against a letter, a digit or
     a dash -- GitHub's renderer reads the pair as one token
  E  the D check's own regex cannot straddle two spans -- the control, which is
     T-44's requirement and the defect that produced a false 91 on 2026-10-28
  F  the supplement's own voice, on the sections listed below
  G  no notation leaks in from a first-order gauge-invariant formalism -- the
     PI's ruling of 26 November 2026, with a control on its own patterns; in
     the documents since v1.5.2, and in the code since 2 December

NO PROJECT CODE IS IMPORTED.  Nothing here is a physics claim and this file is
not a frame instrument: `run_all.py` globs `c<digit>*.py` and will not collect
it, which is deliberate -- the instrument count is a count of physics.

    python tests/frame/conformity.py            # gate; exit 1 on any failure
"""
import ast
import re
import sys
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]

# The supplement is read as LaTeX reads it, through P1-B's readers, so that F
# and G read the whole document in either layout: the single root file, or the
# split tree under `supplementary-materials/` whose master is `main.tex`
# (the split's guards, `438740e`). A root glob would find, after the move, the
# single file kept as history and gate the past.
sys.path.insert(0, str(ROOT / 'scripts'))
from _supplement import supplement_text  # noqa: E402
from _versions import supplement_source  # noqa: E402

README = ROOT / 'README.md'

FAILED = []
PASSED = []


def report(name, ok, detail=''):
    (PASSED if ok else FAILED).append(name)
    print('  %-4s %s' % ('ok' if ok else 'FAIL', name))
    if detail:
        for line in detail.splitlines():
            print('       %s' % line)
    return ok


# ---------------------------------------------------------------------------
# Markdown stripping.  A maths span quoted inside backticks is an EXAMPLE, not
# an instance -- both handoff files quote the bad pattern on purpose -- and a
# fenced block is code.  Checking either would make the gate unusable, which is
# how a gate gets switched off.
# ---------------------------------------------------------------------------
def strip_code(text):
    """Blank fenced blocks and inline code, preserving line structure."""
    out, fenced = [], False
    for line in text.splitlines():
        if line.lstrip().startswith('```'):
            fenced = not fenced
            out.append('')
            continue
        out.append('' if fenced else re.sub(r'`[^`]*`', lambda m: ' ' * len(m.group(0)), line))
    return '\n'.join(out)


DASHES = '\u2013\u2014'          # en dash, em dash


def blank_display_math(text):
    """Blank ``$$...$$`` blocks.  Display maths is block-level: nothing is
    adjacent to it in the sense the rule is about, and its delimiters would
    otherwise corrupt the open/close alternation for everything after it."""
    return re.sub(r'\$\$.*?\$\$', lambda m: ' ' * len(m.group(0)), text, flags=re.S)


def inline_spans(text):
    """Index pairs of the inline maths spans across the WHOLE document.

    THIS IS THE WHOLE POINT OF THE FILE.  A regex of the form ``\\$[^$]+\\$``
    has no way to know which delimiter opened the span it is looking at, so it
    pairs the CLOSE of one span with the OPEN of the next and matches the
    ordinary prose between them.  That produced 91 false positives on the root
    README on 2026-10-28 and nearly became a reported finding.  Delimiters
    alternate, so the spans are (p0,p1), (p2,p3), ... and nothing else is one.

    Pairing runs over the whole text rather than line by line because a span
    may legitimately wrap a line, and a per-line parse reports every wrapped
    span as unbalanced -- a false alarm that is how a gate gets switched off.
    """
    pos = [m.start() for m in re.finditer(r'(?<!\\)\$', text)]
    return list(zip(pos[0::2], pos[1::2])), len(pos) % 2


def rendering_violations(text):
    """P1-B's narrowed rule, gated at b682800, applied without straddling.

    A letter or digit immediately after the closing delimiter, or an en/em dash
    touching either delimiter.  NOT every adjacency: a hyphen after a span is
    everywhere in this bundle's prose and was never among the evidence.
    """
    clean = blank_display_math(strip_code(text))
    starts = [0] + [m.end() for m in re.finditer(r'\n', clean)]

    def lineno(off):
        lo, hi = 0, len(starts) - 1
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if starts[mid] <= off:
                lo = mid
            else:
                hi = mid - 1
        return lo + 1

    spans, odd = inline_spans(clean)
    bad = []
    if odd:
        bad.append((lineno(len(clean) - 1),
                    'the document carries an odd number of maths delimiters, so '
                    'at least one span never closes', ''))
    for a, b in spans:
        after = clean[b + 1] if b + 1 < len(clean) else ''
        before = clean[a - 1] if a > 0 else ''
        ctx = clean[max(0, a - 12):b + 14].replace('\n', ' ')
        if after and (after.isalnum() or after in DASHES):
            bad.append((lineno(b), 'closing delimiter butted against %r' % after, ctx))
        elif before and before in DASHES:
            bad.append((lineno(a), 'opening delimiter butted against %r' % before, ctx))
    return bad




# ---------------------------------------------------------------------------
# D  the rendering rule, on the files P1-T writes
# ---------------------------------------------------------------------------
def check_rendering():
    targets = [HERE / 'README.md', README]
    bad = []
    for p in targets:
        if not p.exists():
            continue
        for n, why, ctx in rendering_violations(p.read_text(encoding='utf-8')):
            bad.append('%s:%d  %s  ... %s ...' % (p.relative_to(ROOT), n, why, ctx.strip()))
    return report('D  no maths span butted against a letter, digit or dash',
                  not bad, '\n'.join(bad[:20]) +
                  ('\n... and %d more' % (len(bad) - 20) if len(bad) > 20 else ''))


# ---------------------------------------------------------------------------
# E  THE CONTROL.  Without it this file is decoration: an instrument that
#    cannot fail on a case it should catch has not been tested, and the naive
#    regex is the specific error that produced a false 91 on 2026-10-28.
# ---------------------------------------------------------------------------
NAIVE = re.compile(r'\$[^$\n]+\$[A-Za-z0-9]')
PROBE_STRADDLE = r'The $\ell$ column reproduces the released spectrum to $1$ part.'
PROBE_REAL     = r'A run on $\Lambda$CDM.'
PROBE_HYPHEN   = r'An $\ell$-dependent coefficient.'


def check_control():
    problems = []
    if not NAIVE.search(PROBE_STRADDLE):
        problems.append('the naive regex no longer straddles, so this control '
                        'tests nothing and must be re-pointed')
    if rendering_violations(PROBE_STRADDLE):
        problems.append('the span-paired check reports the straddling probe, '
                        'which is the false positive it exists to avoid')
    if not rendering_violations(PROBE_REAL):
        problems.append('the span-paired check misses a real violation, so it '
                        'would pass a file carrying the class')
    if rendering_violations(PROBE_HYPHEN):
        problems.append('a hyphen after a span is flagged; that is the widening '
                        'P1-B refused on evidence and must stay refused')
    return report('E  control: the naive regex straddles and this one does not',
                  not problems, '\n'.join(problems))


# ---------------------------------------------------------------------------
# F  THE SUPPLEMENT'S VOICE, which is the failure mode that keeps coming back.
#
# `claude/style-supplementary-materials-voice.md` is thorough, has mechanical
# tests, and ends by naming its own cause: "The count that predicts the drift
# is the one nobody was running."  The rule was never missing.  The running
# was.  So the counts run here.
#
# THE RULE IS THE PI'S OF 4 NOVEMBER, AND IT IS ONE RULE AT EVERY LEVEL.
# With the author's style profile v2.0 the PI decided that headings at every
# level, `\paragraph` included, are short and object-centred, and that a claim
# a heading carried moves into the paragraph's first sentence.  That replaces
# the rule of 26-27 October this check first encoded, under which a
# `\paragraph` title read as a sentence and ended in a full stop, so three of
# the verdicts that rule's exemplars asserted are reversed below and say so.
#
# SCOPE IS EVERY SECTION.  The first version gated only `Discussion` and
# `Implications`, because the voice document said "correct mine, not his".
# The sequential style audit the PI asked for on 4 November and again on
# 10 November ("some of the later sections seem to have reverted") brought
# every section to the profile, v1.3.x Part I first and v1.4.2-v1.4.5 the
# rest, so the gate now covers every section and a section it does not gate
# is named in EXCLUDED_SECTIONS with its reason and printed on every run.
#
# WHAT IT CANNOT SEE.  A heading is judged by its words, not its meaning: a
# claim made without a finite verb from the list passes, and a noun spelt like
# a verb fails.  The exemplars below are the control on both directions, and
# `The hold and the peaks.` is in them because a first version of the list
# condemned it.  A green F is the absence of the named failure modes, not a
# verdict on the voice.
# ---------------------------------------------------------------------------
def _supplement():
    """The live supplement as (name, text): the whole document, each prose
    piece inlined where it is input, in either layout; (None, None) if there is
    none. The name is the file that states the edition."""
    try:
        source = supplement_source(ROOT)
    except RuntimeError:
        return None, None
    if not source.is_file():
        return None, None
    return source.relative_to(ROOT).as_posix(), supplement_text(ROOT)

#: Sections the gate does not read, each with its reason.  Meant to shrink.
EXCLUDED_SECTIONS = {
    # empty since 18 November: the captions were restyled in captions/*.md and
    # Evidence regenerated from them, so every section is read.
}

BANNED = ('worth naming', 'worth saying', 'worth stating', 'worth drawing',
          'and that is the point', 'not a hypothetical', 'There is one',
          'and it is the one', 'closes the loop', 'operationally relevant',
          'natural framework', 'provides a way to', 'deliberately modest',
          'quite specific')

#: Titles already landed and not yet repaired.  Each needs a reason, and the
#: list is meant to shrink.  An empty entry is not allowed.
TITLE_DEBT = {
    # empty, and it is meant to stay empty: a title is repaired, not recorded.
}

#: Finite verbs that turn a heading into a claim: the auxiliaries, copulas and
#: modals, and the third-person forms of the verbs the audit found in failing
#: headings.  Base forms that are also nouns (hold, count, return, fix) are
#: left out on purpose, and so is `bounds`, which a first version condemned in
#: `The almost-EGS bounds`; the exemplars carry the control.
FINITE = frozenset('''is are was were be been has have had does do did can
cannot could must should would will may might shall gives holds fails carries
shows says moves needs makes stands closes sits lands returns reads puts takes
keeps leaves enters differs depends agrees survives requires follows remains
becomes fixes lives supplies decides answers replaces explains counts compares
cancels removes suffices performs freezes'''.split())

#: More words than this and a heading is summarising rather than naming.
TITLE_MAX_WORDS = 8


def _words(text):
    t = re.sub(r'\$[^$]*\$|\\\(.*?\\\)', ' X ', text)
    t = re.sub(r'\\(?:eqref|ref|S|texttt|emph|textit|textbf)\{[^{}]*\}', ' X ', t)
    t = re.sub(r'\\[a-zA-Z]+\*?', ' ', t)
    t = re.sub(r'[{}~]', ' ', t)
    return [w for w in re.split(r'\s+', t.strip()) if w]


def title_failures(title):
    """The 4 November rule, at every heading level: short and object-centred.

    A heading fails if it runs past TITLE_MAX_WORDS, carries a finite verb,
    opens with an interrogative, joins a second clause, or names a category
    in place of its object.  The last three are the patterns of the voice
    document's section 6, which the 4 November rule keeps.

    The PI's rule of 25 December adds four: a heading carries no status
    (*The test, scored*: the content says it is scored), no contrast
    (*Suppression, not truncation*), no parallel (*Two weights, two jobs*)
    and no count in place of naming its object (*Three repairs*).

    And his of 29 December, two more: no label (*Criterion 5b's tolerance*,
    *Finding T-17*) and no equation number (*The operation in (102)*) in a
    heading, since the reader would have to look either up. Labels and
    equation numbers are cited in the text.

    And his of 31 December: no shorthand for a paper (*Paper 1's source*,
    *Annals II*) and no citation in a heading. In the text a paper is cited
    author--year, and a gate or diagnostic is named by what it tests, its
    label beside it as a link to the register.
    """
    ws = _words(title)
    bad = []
    if len(ws) > TITLE_MAX_WORDS:
        bad.append('%d words; a heading names its object' % len(ws))
    verbs = sorted({w.strip('.,;:()').lower() for w in ws} & FINITE)
    if verbs:
        bad.append('finite verb (%s): the claim belongs in the first sentence'
                   % ', '.join(verbs))
    if re.match(r'(What|Why|Where|How|Whether|When|Which)\b', title):
        bad.append('opens with an interrogative')
    if re.search(r',\s*(and|which|so|but)\b|;|---', title):
        bad.append('joins a second clause')
    if re.match(r'(The scope of|The nature of|A note on|The question of|On the)\b', title):
        bad.append('names a category instead of its object')
    plain = re.sub(r'\$[^$]*\$', ' X ', title)
    if re.search(r'\b(registered|scored|restated|withdrawn|ruled|clarified|'
                 r'predicted|undecomposed|not yet)\b|,\s*(\w+ed|kept|built|'
                 r'switched)\b', plain, re.I):
        bad.append('carries a status: that belongs to the content')
    if re.search(r'\bnot\b|\brather than\b|\bnever\b', plain, re.I):
        bad.append('a contrast: name the object')
    if re.match(r'(\w+)\s+\w+,\s+\1\b', plain, re.I):
        bad.append('a parallel: name the object')
    if re.match(r'(The\s+)?(one|two|three|four|five|six|seven|eight|nine|ten)'
                r'\s+\w', plain, re.I):
        bad.append('a count in place of the object')
    if (re.match(r'(Criterion|Criteria|Finding|Approximation|Gate|Score)\b', plain)
            or re.search(r'\b[ABDGNT]-\d+[a-z]?\b', plain)):
        bad.append('a label: name the physics, and cite the label in the text')
    if re.search(r'\bPapers?\s*~?\s*\d|\bAnnals\b|\bMGE\d*\b|associated paper|\\cite',
                 title):
        bad.append('a paper by shorthand or citation: name the physics, and cite in the text')
    if re.search(r'\(\d+[a-z]?\)|\([A-J]\.?\d+\)|\bEqs?\.', plain):
        bad.append('an equation number: name the physics, and cite the equation in the text')
    return bad


#: Every verdict the rule states, as the control for the test above.  The
#: second, fourth and fifth were GOOD under the rule of 26-27 October and are
#: BAD under the PI's of 4 November; the supplement now carries
#: `The deflection response.` and `The kernels, not a solver.` in their place.
#: The PI's rule of 25 December reverses three more: `The kernels, not a
#: solver.`, `Suppression, not truncation` and `Asserted, not gated` were GOOD
#: and are BAD; the supplement carries `The kernels.`, `Thomson damping of the
#: multipoles` and `Ungated assertions.` in their place.
TITLE_EXEMPLARS = (
    ('What this establishes, and what it does not.', False),
    ('What cancels is the deflection response, and variance conservation is not established.', False),
    ('The scope of this statement, which is the kernels and not any solver.', False),
    ('This is a statement about the kernels and not about any solver.', False),
    ('Criterion 5b compares against CAMB and CLASS. It does not port them.', False),
    ("The repair with Paper~1's source.", False),
    ('Annals II and the source.', False),
    ("The rank-one source's sign and the monopole term.", True),
    ('A note on the damping coefficient.', False),
    ('Why the peak moves.', False),
    ('What gates this, and what each gate can and cannot see', False),
    ('The kernel is the cascade', False),
    ('The monopole and the dipole carry the dynamics, and the quadrupole is not negligible.', False),
    ('The deflection response.', True),
    ('The kernels, not a solver.', False),      # GOOD until the PI's rule of 25 December
    ('Suppression, not truncation', False),     # likewise
    ('The kernels.', True),
    ('Thomson damping of the multipoles', True),
    ('The test, scored', False),
    ('Test scores', True),
    ('The registered test', False),
    ('The test', True),
    ("v1.5.1: the photons' exit, registered", False),
    ('v1.5.1: the photon exit', True),
    ('Two weights, two jobs', False),
    (r'The roles of $W$ and $\mathcal V$', True),
    ('Three repairs', False),
    ('The four items', False),
    ('Candidate repairs', True),
    ('Rank two.', True),
    ('Two-frame spectra.', True),
    ('Tight coupling, recombination and free streaming', True),
    ('Open finding: Figure~3\'s signed residual.', True),
    ('The hold and the peaks.', True),
    ('The number of terms.', True),
    ('Open questions', True),
    (r"The $\kappa'$ ledger", True),
    ('Asserted, not gated', False),            # likewise
    ('Ungated assertions.', True),
    ('The almost-EGS bounds', True),
    ("Criterion 5b's tolerance", False),       # the PI's rule of 29 December
    ('Finding T-17.', False),
    ('T-105 and T-107.', False),
    ('The collision term and A-5.', False),
    ('Underflow in the harmonic normalisation (T-17).', False),
    ("B-8: the constant term of \\emph{Annals~II}'s (181).", False),
    ('The operation in (102)', False),
    ('The acoustic pair and Eq.~(154)', False),
    ('Underflow in the harmonic normalisation.', True),
    ('The weight outside the derivative', True),
    ('Markovianity and memory', True),
)

#: Bold in prose: a short tag is the convention, a sentence is the failure.
BOLD_MAX_WORDS = 3
BOLD_EXEMPLARS = (
    (r'\textbf{T-57}', True),
    (r'\textbf{S4c}', True),
    (r'\textbf{A-n}', True),
    (r'\textbf{What carries to those sectors is the geometric statement}', False),
    (r'\textbf{Refuted by measurement, 2026-10-25}', False),
)

_TABLE = re.compile(r'\\begin\{(tabularx|longtable|tabular)\}.*?\\end\{\1\}', re.S)
_HEAD = re.compile(r'\\(section|subsection|subsubsection|paragraph)\{'
                   r'((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*)\}')
_BOLD = re.compile(r'\\textbf\{((?:[^{}]|\{[^{}]*\})*)\}')

#: A float's bold lead is its title, a heading in form, and not prose: it is
#: set apart from the bold-sentence count. Caption titles come from
#: captions/*.md and are not under the heading test here.
_CAPTION_TITLE = re.compile(r'(\\caption(?:\[[^\]]*\])?\{)\\textbf\{(?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*\}')


def bold_sentences(prose):
    return [b for b in _BOLD.findall(prose) if len(_words(b)) > BOLD_MAX_WORDS]


def _regions(text):
    """Every section's body, by \\section title."""
    heads = [(m.start(), m.group(1)) for m in re.finditer(r'\\section\{([^}]*)\}', text)]
    out = {}
    for i, (pos, title) in enumerate(heads):
        end = heads[i + 1][0] if i + 1 < len(heads) else len(text)
        out[title] = text[pos:end]
    return out


def check_voice():
    doc_name, text = _supplement()
    if text is None:
        return report('F  the supplement keeps its own voice', True,
                      'no supplement in the tree; nothing to gate')
    regions = _regions(text)

    bad = []
    stale = [s for s in EXCLUDED_SECTIONS if s not in regions]
    if stale:
        bad.append('excluded section(s) not found in %s, so the exclusion is '
                   'stale: %s' % (doc_name, ', '.join(stale)))
    n_heads = 0
    for name, body in regions.items():
        if name in EXCLUDED_SECTIONS:
            print('       excluded  %s: %s' % (name, EXCLUDED_SECTIONS[name]))
            continue
        prose = _CAPTION_TITLE.sub(r'\1', _TABLE.sub('', body))
        for b in bold_sentences(prose):
            bad.append('%s: bold sentence in prose -- a short tag is the '
                       'convention, a sentence is the failure\n         %s'
                       % (name, re.sub(r'\s+', ' ', b)[:76]))
        for b in BANNED:
            if b in body:
                bad.append('%s: banned construction %r' % (name, b))
        grammars = {m.group(1) for m in re.finditer(r'\\begin\{(tabularx|longtable)\}', body)}
        if len(grammars) > 1:
            bad.append('%s: %d table grammars in one section (%s); one per section'
                       % (name, len(grammars), ', '.join(sorted(grammars))))
        for m in _HEAD.finditer(body):
            n_heads += 1
            title = re.sub(r'\s+', ' ', m.group(2)).strip()
            why = title_failures(title)
            if not why:
                continue
            if title in TITLE_DEBT:
                print('       debt  %s: %s  [%s]' % (name, title[:56], TITLE_DEBT[title]))
                continue
            bad.append('%s: %s title -- %s\n         %s'
                       % (name, m.group(1), '; '.join(why), title))

    # the controls: the tests must reproduce every verdict stated above
    wrong = [tl for tl, good in TITLE_EXEMPLARS if bool(title_failures(tl)) == good]
    wrong += [b for b, good in BOLD_EXEMPLARS if bool(bold_sentences(b)) == good]
    # the caption exemption sets aside the title and nothing else
    probe = (r'\caption[x]{\textbf{F1 --- A title of many words in a row.} '
             r'Body text \textbf{and a bold sentence of many words} after.}')
    left = bold_sentences(_CAPTION_TITLE.sub(r'\1', probe))
    if len(left) != 1 or not left[0].startswith('and a bold sentence'):
        wrong.append('caption exemption: %r' % (left,))
    if wrong:
        bad.append('CONTROL FAILED -- the tests no longer reproduce the stated '
                   'verdicts on %d exemplar(s). They are measuring something '
                   'else and must not be trusted:\n         %s'
                   % (len(wrong), '\n         '.join(t[:76] for t in wrong)))

    detail = '\n'.join(bad) if bad else ('%s: %d sections, %d headings read'
                                         % (doc_name, len(regions) - len(EXCLUDED_SECTIONS),
                                            n_heads))
    return report('F  the supplement keeps its own voice', not bad, detail)


# ---------------------------------------------------------------------------
# G  NOTATION LEAKAGE.  The PI's ruling of 26 November 2026: first-order
#    notational alignment between the 1+3 covariant and the gauge-invariant
#    formalisms is not covariance at higher order.
#
# A symbol from a gauge-invariant metric formalism brings with it an
# identification with a 1+3 variable, and the supplement's
# eq:theta-dictionary says what that identification is: a matching made at
# FIRST order, which holds at l >= 2 in every frame only because eq:gde37
# leaves those multipoles unmoved at that order.  At second order the 1+3
# variables are still defined exactly and the comparator's are constructed
# objects, so the identification fails at O(eps^2 l), where v1.6.0 computes.
# A leaked symbol compiles, keeps the right limits and agrees with every
# first-order comparator, so no first-order gate can see it.  The
# supplement's `Notation leakage` paragraph states the failure mode and the
# three rules this check stands behind.
#
# THE PATTERNS are the symbols that have leaked, or nearly leaked, each named
# by what it carries:
#   \Theta_l            the expansion's letter on a multipole: withdrawn on
#                       2 November, and back in v1.5.1 as \Theta_2
#   \sigma_l            the shear's letter on a photon multipole: v1.5.1's
#                       solver phase (CLAUDE.md 3: sigma is the shear and
#                       nothing else)
#   \theta_g, \theta_b  a comparator's velocity divergence, defined on a
#                       gauge's slicing
#   F_l, G_l            a comparator's hierarchy coefficients
# LaTeX and Unicode spellings are both read.
#
# A QUOTED SITE -- a comparator quoted where it is compared, attributed there,
# or the withdrawal that names the symbol it withdraws -- is allowed, and is
# listed in LEAK_QUOTED with its reason.  The quotation is blanked before the
# patterns run, so it excuses itself and nothing near it, and an entry that no
# longer matches anything FAILS: an allowance cannot outlive its site.
#
# THE SCOPE is the latest supplement, both READMEs and the instruments'
# AUDIT_TITLE and AUDIT_PROSE, read from their source text with `ast` as
# gen_theory_audit.py reads them; nothing is imported.  SINCE 2 DECEMBER IT
# READS CODE TOO, at P1-B's agreement (T-210): every module under functions/
# and scripts/, and the frame instruments' whole source, this file excepted
# because it carries the patterns.  A docstring is where code keeps its prose,
# and T-210 found the solver's phase under the shear's letter in one, with a
# first-order matching written as an identity beside it.  In code the LaTeX
# spellings are read with Python's doubled backslashes undone, and the
# plain-text spellings comments use (sigma_l, Theta_{l-1}, theta_b, F_l) are
# read as well.  A module that IS a comparator's hierarchy in its author's
# notation is allowed whole, in LEAK_QUOTED_FILES, and must still carry what
# it is allowed for.
#
# WHAT IT CANNOT SEE.  An identification written in the 1+3 symbols
# themselves -- tau_2 used at second order through a first-order dictionary --
# passes, because the symbol is right and the order is wrong.  It sees symbols
# and not identifications: the three rules are the guard, and this is a
# tripwire.
# ---------------------------------------------------------------------------
LEAKS = (
    ("the expansion's letter with a multipole index",
     re.compile(r'(?:\\Theta|Θ)_\{?(?:\\ell|ℓ|l\b|[0-9])')),
    ("the shear's letter on a photon multipole",
     re.compile(r'(?:\\sigma|σ)_\{?(?:\\ell|ℓ|[0-9])')),
    ("a comparator's velocity divergence",
     re.compile(r'(?:\\theta|θ)_\{?(?:\\gamma|γ|b\b)')),
    ("a comparator's hierarchy coefficient",
     re.compile(r'(?<!\\mathcal )(?<![A-Za-z\\])[FG]_\{?(?:\\ell|ℓ)')),
)

#: Quoted sites, each allowed with its reason.  Matched exactly, blanked
#: before the patterns run, and every entry must still match somewhere.
LEAK_QUOTED = {
    r'\paragraph{The symbol $\Theta_\ell$.}':
        'the withdrawal of 2 November names the symbol it withdraws',
    r'coefficients above were written $\Theta_\ell$, the symbol of the':
        "the same withdrawal, quoting the symbol's history",
    r'$F_\ell=j_\ell(kr)$. Their coefficients therefore sit at':
        "Ma & Bertschinger's own definition, quoted where their phase is read",
    r'$\Theta_\ell = i^\ell\delta_\ell$ recovers the real, opposite-sign':
        "F1's caption: Wilson's phase against Hu & Sugiyama's coefficient, both "
        "named in the same sentence",
}

#: The plain-text spellings, read in code only: the supplement's own comments
#: name withdrawn symbols in plain text on purpose (its edition notes).
LEAKS_PLAIN = (
    ("the expansion's letter with a multipole index",
     re.compile(r'(?<![A-Za-z\\])Theta_\{?(?:l|ell|[0-9])(?![A-Za-z])')),
    ("the shear's letter on a photon multipole",
     re.compile(r'(?<![A-Za-z\\])sigma_\{?(?:l|ell|[0-9])(?![A-Za-z])')),
    ("a comparator's velocity divergence",
     re.compile(r'(?<![A-Za-z\\])theta_\{?(?:gamma|b)(?![A-Za-z])')),
    ("a comparator's hierarchy coefficient",
     re.compile(r'(?<![A-Za-z\\_.])[FG]_\{?(?:l|ell)(?![A-Za-z])')),
)

#: Where code is read: every module under these, and the frame instruments.
CODE_ROOTS = ('functions', 'scripts')

#: Modules that are a comparator's hierarchy in its author's notation, allowed
#: whole, each with its reason.  An entry whose file has gone, or no longer
#: carries any of the patterns, FAILS.
LEAK_QUOTED_FILES = {
    'functions/harmonics/external.py':
        "the comparators' own hierarchies, each transcribed from its paper in its "
        "author's notation and attributed at the site (Appendix F's match, F1)",
}

#: The control on the code spellings, in both directions.
LEAK_EXEMPLARS_CODE = (
    ('sigma_l', True),
    ("sigma_l' = k [w_l sigma_{l+1} - sigma_{l-1}]", True),
    ('sigma_2', True),
    ('sigma_ell', True),
    ('Theta_l^dot', True),
    ('Theta_{l-1}', True),
    ('theta_gamma', True),
    ('theta_b', True),
    ('F_l', True),
    ('G_{l-1}', True),
    ('"$\\\\Theta_\\\\ell$"', True),     # a non-raw docstring's doubled escapes
    ('sigma_T', False),
    ('sigma_ab', False),
    ('sigma_lambda', False),
    ('kappa_p', False),
    ('F2_DEFAULT', False),
    ('self.F_l', False),
    ('theta_s', False),
    ('tau_l', False),
    ('s_l = (-1)^(l+1) tau_l', False),
    ('Theta_lambda', False),
)

#: The control, in both directions: the patterns must reproduce every verdict.
LEAK_EXEMPLARS = (
    (r'$\Theta_2$', True),
    (r'$\Theta_{\ell}$', True),
    (r'$\Theta_l$', True),
    ('Θ_ℓ', True),
    (r'$\sigma_\ell=(-1)^{\ell+1}\tau_\ell$', True),
    (r'$\sigma_{2}$', True),
    ('σ_2', True),
    (r'$\theta_\gamma$', True),
    (r'$\theta_b$', True),
    (r'$F_\ell$', True),
    (r'$G_{\ell}$', True),
    (r'$\Theta$', False),
    (r'$\mathrm D_a\Theta$', False),
    (r'$\sigma_{ab}$', False),
    (r'$\sigma_{\rm T}$', False),
    (r'$\sigma_T n_e$', False),
    (r'$\theta_{\rm s}$', False),
    (r'$\mathcal F_\ell$', False),
    (r'$\tau_\ell$', False),
    (r'$\mathcal L^{\rm ext}_2$', False),
    (r'$T_\ell(k;\eta)$', False),
    (r'$C_\ell$', False),
)


def _audit_strings():
    """Each instrument's AUDIT_TITLE and AUDIT_PROSE, from its SOURCE text."""
    out = []
    for p in sorted(HERE.glob('c*.py')):
        if not p.name[1:2].isdigit():
            continue
        tree = ast.parse(p.read_text(encoding='utf-8'), filename=str(p))
        for node in tree.body:
            if not isinstance(node, ast.Assign):
                continue
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id in ('AUDIT_TITLE', 'AUDIT_PROSE'):
                    out.append(('%s %s' % (p.relative_to(ROOT).as_posix(), t.id),
                                ast.literal_eval(node.value)))
    return out


def leak_sites(text, code=False):
    """Every leak in TEXT as (offset, what, symbol), with the quoted sites
    blanked first; the set of quoted sites that were found; and the text the
    offsets index.  With `code`, Python's doubled backslashes are undone first,
    which keeps every newline, and the plain-text spellings are read too."""
    if code:
        text = text.replace('\\\\', '\\')
    used = set()
    for q in LEAK_QUOTED:
        if q in text:
            used.add(q)
            text = text.replace(q, ' ' * len(q))
    pats = LEAKS + (LEAKS_PLAIN if code else ())
    found = [(m.start(), what, m.group(0))
             for what, pat in pats for m in pat.finditer(text)]
    return sorted(found), used, text


def _code_files():
    """Every module G reads as code: functions/, scripts/, the instruments."""
    files = [p for root in CODE_ROOTS for p in sorted((ROOT / root).rglob('*.py'))]
    files += [p for p in sorted(HERE.glob('c*.py')) if p.name[1:2].isdigit()]
    return files


def check_leakage():
    docs = [(p.relative_to(ROOT).as_posix(), strip_code(p.read_text(encoding='utf-8')))
            for p in (README, HERE / 'README.md') if p.exists()]
    doc_name, text = _supplement()
    if text is not None:
        docs.append((doc_name, text))
    audit = _audit_strings()
    code = [(p.relative_to(ROOT).as_posix(), p.read_text(encoding='utf-8'))
            for p in _code_files()]
    bad, used = [], set()
    for name, text, is_code in ([(n, t, False) for n, t in docs + audit]
                                + [(n, t, True) for n, t in code]):
        sites, found, scanned = leak_sites(text, code=is_code)
        used |= found
        if name in LEAK_QUOTED_FILES:
            continue
        for off, what, sym in sites:
            bad.append('%s:%d  %s  -- %s' % (name, scanned.count('\n', 0, off) + 1, sym, what))
    for q in LEAK_QUOTED:
        if q not in used:
            bad.append('quoted site no longer found, so its allowance is stale:\n         %s' % q)
    read = dict(code)
    for name in LEAK_QUOTED_FILES:
        if name not in read or not leak_sites(read[name], code=True)[0]:
            bad.append('quoted module gone or no longer quoting, so its allowance is '
                       'stale:\n         %s' % name)

    # the controls: every stated verdict, and an allowance that excuses only itself
    wrong = [s for s, fires in LEAK_EXEMPLARS if bool(leak_sites(s)[0]) != fires]
    wrong += [s for s, fires in LEAK_EXEMPLARS_CODE
              if bool(leak_sites(s, code=True)[0]) != fires]
    wrong += [s for s, _ in LEAK_EXEMPLARS_CODE[:10]
              if leak_sites(s)[0]]               # plain spellings are code's alone
    probe = r'\paragraph{The symbol $\Theta_\ell$.} Elsewhere $\Theta_2$ again.'
    if len(leak_sites(probe)[0]) != 1:
        wrong.append('the quoted-site allowance: %s' % probe)
    if wrong:
        bad.append('CONTROL FAILED -- the patterns no longer reproduce %d stated '
                   'verdict(s) and must not be trusted:\n         %s'
                   % (len(wrong), '\n         '.join(wrong)))

    detail = ('%d documents, %d audit strings and %d modules of code read; %d quoted '
              'sites and %d quoted module allowed, each found'
              % (len(docs), len(audit), len(code), len(LEAK_QUOTED),
                 len(LEAK_QUOTED_FILES)))
    if bad:
        detail = '\n'.join(bad[:30]) + ('\n... and %d more' % (len(bad) - 30)
                                        if len(bad) > 30 else '')
    return report('G  no notation leakage from first-order gauge-invariant formalisms',
                  not bad, detail)


def main():
    print('Conformity gate -- %s' % ROOT)
    print()
    check_rendering()
    check_control()
    check_voice()
    check_leakage()
    print()
    print('  %d passed, %d failed' % (len(PASSED), len(FAILED)))
    return 1 if FAILED else 0


if __name__ == '__main__':
    sys.exit(main())
