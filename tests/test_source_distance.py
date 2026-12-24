"""The source-distance record's split and assembly (functions/spectra/source_distance.py)."""

from __future__ import annotations

import dataclasses
import functools

import numpy as np
import pytest

from functions.spectra import interface as s24
from functions.spectra import source_distance as sd

K_MAX = 8.0
ELLS = np.array([2, 3, 4, 5, 6, 8, 10, 12, 14, 17, 20, 24])
LENSING_ELLS = np.array([2, 3, 4, 5, 6, 8, 10, 12, 14, 17, 20, 24, 28, 33, 40])


@functools.lru_cache(maxsize=1)
def _computed() -> sd.ShellTransfers:
    return sd.shell_transfers("PLANCK", ells=ELLS, lensing_ells=LENSING_ELLS, k_max=K_MAX)


def test_the_split_runs_from_recombination_to_the_observer():
    env = s24.environment("PLANCK", s24.RELEASED, K_MAX)
    sp = sd.split(env)
    assert np.all(np.diff(sp.edges) > 0.0)
    assert sp.edges[-1] == env.eta[-1]
    opacity = np.asarray(env.opacity)
    edge = int(np.searchsorted(env.eta, sp.edges[0]))
    assert opacity[edge] >= 1.0 - sd.RECOMBINATION_TAIL > opacity[edge - 1]
    for level in sp.levels:
        chi = sp.distances(level)
        assert chi[0] == sp.chi_star and np.all(np.diff(chi) < 0.0) and chi[-1] > 0.0
    with pytest.raises(ValueError):
        sd.split(env, levels=(3, 8))


def test_the_shells_sum_to_the_released_transfer_and_chi_star_is_the_production_kernel():
    st = _computed()
    released = s24.transfer("PLANCK", configuration=s24.RELEASED, ells=ELLS, k_max=K_MAX,
                            lensing_ells=LENSING_ELLS)
    assert st.closure < 1e-12
    scale = np.max(np.abs(released.values))
    assert np.max(np.abs(st.temperature.sum(axis=0) - released.values)) <= 1e-12 * scale
    assert np.array_equal(st.lensing[0], released.lensing)


def test_every_shell_lensed_at_chi_star_records_nothing():
    st = _computed()
    same = dataclasses.replace(st, lensing=np.repeat(st.lensing[:1], st.lensing.shape[0], axis=0))
    for level in sd.LEVELS:
        found = sd.record(same, level=level)
        assert np.max(np.abs(found.record)) < 1e-12
        assert found.partition < 1e-12


def test_a_chunked_computation_merges_to_the_whole():
    st = _computed()
    n = st.k.size
    parts = [sd.shell_transfers("PLANCK", ells=ELLS, lensing_ells=LENSING_ELLS, k_max=K_MAX,
                                modes=np.arange(c, n, 2)) for c in (0, 1)]
    merged = parts[0].merged(parts[1])
    assert np.all(merged.computed)
    assert np.array_equal(merged.temperature, st.temperature)
    assert np.array_equal(merged.lensing, st.lensing)
    with pytest.raises(ValueError):
        parts[0].merged(parts[0])


def test_the_recombination_shell_splits_at_the_visibilitys_quantiles():
    """v1.7.0's primary source-distance bias: the parts' edges lie inside the shell, on the grid, at W_r i/8; each level's
    distances fall from far to near and bracket chi_*; the parts sum to the shell."""
    env = s24.environment("PLANCK", s24.RELEASED, K_MAX)
    sp = sd.split(env)
    assert sp.part_edges.size == max(sd.PARTS) - 1
    assert np.all(np.diff(sp.part_edges) > 0.0) and sp.part_edges[-1] < sp.edges[0]
    assert np.all(np.isin(sp.part_edges, env.eta))
    for n in sd.PARTS:
        chi = sp.part_distances[n]
        assert chi.size == n and np.all(np.diff(chi) < 0.0)
        assert chi[-1] > sp.chi_recombination
    assert sp.part_distances[2][0] > sp.chi_star > sp.part_distances[2][-1]
    st = _computed()
    gap = np.abs(st.recombination_parts.sum(axis=0) - st.temperature[0])
    assert gap.max() <= 1e-12 * np.abs(st.temperature[0]).max()


def test_every_part_lensed_at_chi_star_records_nothing():
    st = _computed()
    same = dataclasses.replace(st, lensing=np.repeat(st.lensing[:1], st.lensing.shape[0], axis=0))
    for n in sd.PARTS:
        found = sd.primary_record(same, parts=n)
        assert np.max(np.abs(found.record)) < 1e-12
        assert found.partition < 1e-12
