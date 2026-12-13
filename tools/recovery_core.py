"""Core PCM recovery heuristics from the Blueshift case study.

Inputs are already aligned signed 16-bit channel samples, not EFM or CIRC data.
The flags distinguish potential concealment from direct observations.
Agreement is evidence, not proof of authenticity.

The case-specific group weighting below mirrors the archival v1 approach:
group 0 is the first GH41N; groups 1 and 2 are the other two physical drives.
"""
import numpy as np
from numba import njit
from scipy.ndimage import gaussian_filter1d, median_filter


def runs(b):
    z = np.flatnonzero(np.diff(np.r_[False, b, False]))
    return list(zip(z[::2], z[1::2]))


def suspect(x):
    """Flag sample holds (1) and near-linear concealment (2).

    Apply within independently identified suspect regions, not indiscriminately
    across healthy audio. Flag 3 is reserved for invalid timing.
    """
    x = x.astype(np.int32)
    f = np.zeros(len(x), np.uint8)
    f[1:][x[1:] == x[:-1]] = 1
    dd = 2*x[1:-1] - x[:-2] - x[2:]
    f[1:-1][(abs(dd) <= 1) & (f[1:-1] == 0)] = 2
    for a, b in runs(abs(dd) <= 2):
        if b-a >= 3:
            f[a+1:b+1][f[a+1:b+1] == 0] = 2
    return f


@njit(cache=True)
def vote(v, flags, groups):
    """Case-study v1 vote. Arrays v and flags have shape (rips, samples).

    Returns candidate, confidence class, direct support, physical drive
    diversity, runner-up support, raw support, and first direct source.
    Classes 0–2 are accepted heuristically; 3 is disputed; 4 is unknown.
    """
    R, L = v.shape
    res = np.zeros(L, np.int16)
    cl = np.zeros(L, np.uint8)
    sup = np.zeros(L, np.uint8)
    div = sup.copy()
    runner = sup.copy()
    rawsup = sup.copy()
    src = np.full(L, 255, np.uint8)
    for i in range(L):
        vals = np.empty(R, np.int16)
        counts = np.zeros((R, 3), np.int16)
        raw = np.zeros(R, np.uint8)
        sources = np.full(R, 255, np.uint8)
        nc = 0
        for r in range(R):
            if flags[r, i] == 3:
                continue
            x = v[r, i]
            k = 0
            while k < nc and vals[k] != x:
                k += 1
            if k == nc:
                vals[k] = x
                nc += 1
            raw[k] += 1
            if flags[r, i] == 0:
                counts[k, groups[r]] += 1
                if sources[k] == 255:
                    sources[k] = r
        best = -1
        score = -1
        second = -1
        secondcnt = 0
        bestcnt = 0
        bestdiv = 0
        ties = 0
        for k in range(nc):
            a, b, c = counts[k]
            n = a+b+c
            g = int(a>0)+int(b>0)+int(c>0)
            if n == 0:
                continue
            s = min(a,8)+b+c+2*g
            if s > score:
                second = score
                secondcnt = bestcnt
                best = k
                score = s
                bestcnt = n
                bestdiv = g
                ties = 0
            elif s == score:
                ties += 1
                second = s
                secondcnt = n
                if n > bestcnt or (n == bestcnt and raw[k] > raw[best]):
                    best = k
                    bestcnt = n
                    bestdiv = g
            elif s > second:
                second = s
                secondcnt = n
        if best < 0:
            cl[i] = 4
            continue
        res[i] = vals[best]
        sup[i] = bestcnt
        div[i] = bestdiv
        runner[i] = secondcnt
        rawsup[i] = raw[best]
        src[i] = sources[best]
        if bestcnt == R:
            cl[i] = 0
        elif bestcnt >= 2 and ties == 0 and (second < 0 or score-second >= 2):
            cl[i] = 1 if bestdiv >= 2 else 2
        else:
            cl[i] = 3
    return res, cl, sup, div, runner, rawsup, src


def impulse_metric(signal, donor):
    """Fourth finite difference of the residual, at interior samples only."""
    r = np.asarray(signal, float) - np.asarray(donor, float)
    return np.diff(r, n=4)


def repair_window(signal, donor, lo, hi, fade):
    """v8-style local residual repair for one aligned channel.

    lo/hi mark the approved repair core in this context array; fade gives
    the cosine transition length in samples on either side. The donor
    must already be time, amplitude and phase matched. Do not use this
    as an automatic whole-track filter. The caller must choose the windows.
    """
    z = np.asarray(signal, float)
    p = np.asarray(donor, float)
    if z.ndim != 1 or p.shape != z.shape or not 0 <= lo < hi <= len(z) or fade < 1:
        raise ValueError("Invalid aligned channel or repair window")
    residual = z-p
    smooth = gaussian_filter1d(median_filter(residual, size=5), 3.0)
    idx = np.arange(len(z))
    w = np.zeros(len(z), float)
    w[(idx >= lo) & (idx < hi)] = 1.0
    left, right = lo-fade, hi+fade
    fl = (idx >= left) & (idx < lo)
    fr = (idx >= hi) & (idx < right)
    w[fl] = 0.5-0.5*np.cos(np.pi*(idx[fl]-left)/fade)
    w[fr] = 0.5-0.5*np.cos(np.pi*(1-(idx[fr]-hi)/fade))
    return np.clip(np.rint(z+w*(smooth-residual)), -32768, 32767).astype(np.int16)
