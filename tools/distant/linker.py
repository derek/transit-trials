"""Link one-off detections from several nights into orbits beyond Neptune (hunt Q-0128).

Method (heliocentric linking, built from the public description of the DISC1 search, own code):
1. clean():   drop flagged/extended dots, dots that repeat at one sky spot on another night,
              repeating detector pixels, and dense bursts round bright stars.
2. link():    for each trial distance r from the barycentre, place every dot at that distance along
              its line of sight. A real object near that distance then moves almost uniformly.
              Take pairs of dots from different nights whose implied speed is below escape speed,
              predict where the object would be on every other night, and keep pairs that pick up
              dots on enough other nights.
3. fit:       six-parameter orbit fit to each surviving set, harvest every dot the orbit passes
              within `harvest` arcsec, refit, and keep bound orbits with small residuals.
Every cutoff is a field of `Cuts`; the frozen values live in calibration/ once the self-check is done.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict
import numpy as np
from scipy.spatial import cKDTree
from . import orbit as ob

ARCSEC = ob.ARCSEC


@dataclass
class Cuts:
    r_min: float = 22.0           # au
    r_max: float = 250.0
    n_gamma: int = 60             # trial distances, uniform in 1/r
    pair_next_nights: int = 3     # pair each night with this many following nights
    pair_max_days: float = 40.0
    coarse_arcsec: float = 45.0   # night-level search radius before the exact check
    tol_arcsec: float = 4.0       # exact match tolerance at a trial distance
    min_nights: int = 4           # final: nights an accepted link must cover
    link_min_nights: int = 3      # while linking (after the same-night step); harvest then needs min_nights
    min_dets: int = 4
    harvest_arcsec: float = 1.5
    harvest_first_arcsec: float = 6.0
    max_rms: float = 0.55
    max_resid: float = 1.0
    min_class_star: float = 0.30
    static_arcsec: float = 1.5
    hot_px: float = 1.5
    burst_n: int = 15
    burst_deg: float = 0.04
    max_fits: int = 8000
    use_tracklets: bool = True    # keep only dots with a same-night partner on another exposure
    max_rate_arcsec_hr: float = 8.0
    tracklet_slack: float = 0.6   # arcsec added to the allowed same-night motion
    min_tracklet_min: float = 3.0 # partner must be at least this many minutes apart


def night_of(mjd_utc) -> np.ndarray:
    """Chilean observing night number (local noon is about 16-17 h UTC)."""
    return np.floor(np.asarray(mjd_utc) - 0.7).astype(int)


def to_arrays(rows: list[dict], exptime: dict[str, float], exposure_of: list[str]) -> dict:
    """rows: catalogue dicts (strings ok); exposure_of[i] names row i's exposure. Times become mid-exposure."""
    f = lambda k: np.array([float(r[k]) for r in rows])
    mjd = f("mjd") + np.array([exptime[e] for e in exposure_of]) / 172800.0
    uniq = sorted(set(exposure_of))
    idx = {e: i for i, e in enumerate(uniq)}
    return dict(ra=f("ra"), dec=f("dec"), mjd=mjd, mag=f("mag_auto"), ccd=f("ccdnum").astype(int), x=f("x"), y=f("y"),
                class_star=f("class_star"), flags=f("flags").astype(int), exp=np.array([idx[e] for e in exposure_of]),
                exp_names=np.array(uniq), measid=np.array([r["measid"] for r in rows]))


def subset(d: dict, keep) -> dict:
    return {k: (v if k == "exp_names" else v[keep]) for k, v in d.items()}


def clean(d: dict, cuts: Cuts = Cuts()) -> tuple[dict, dict]:
    n = len(d["ra"])
    counts = {"raw": n}
    keep = (d["flags"] == 0) & (d["class_star"] >= cuts.min_class_star) & np.isfinite(d["mag"]) & (d["mag"] < 30)
    counts["after_quality"] = int(keep.sum())
    uvec = ob.unit(d["ra"], d["dec"])
    night = night_of(d["mjd"])
    tree = cKDTree(uvec)
    pairs = tree.query_pairs(2 * np.sin(cuts.static_arcsec * ARCSEC / 2), output_type="ndarray")
    if len(pairs):
        diff = night[pairs[:, 0]] != night[pairs[:, 1]]
        bad = np.unique(pairs[diff].ravel())
        keep[bad] = False
    counts["after_static"] = int(keep.sum())
    # repeating detector pixels on 3+ exposures
    key = d["ccd"].astype(np.int64) * 10_000_000_000 + np.round(d["x"] / (2 * cuts.hot_px)).astype(np.int64) * 100_000 \
        + np.round(d["y"] / (2 * cuts.hot_px)).astype(np.int64)
    order = np.argsort(key)
    ks, starts, cnt = np.unique(key[order], return_index=True, return_counts=True)
    for s, c in zip(starts[cnt >= 3], cnt[cnt >= 3]):
        ii = order[s:s + c]
        if len(set(d["exp"][ii])) >= 3:
            keep[ii] = False
    counts["after_hot_pixels"] = int(keep.sum())
    # bursts: too many dots close together on one exposure
    rad = 2 * np.sin(np.radians(cuts.burst_deg) / 2)
    for e in np.unique(d["exp"]):
        ii = np.where(d["exp"] == e)[0]
        if len(ii) > cuts.burst_n:
            t = cKDTree(uvec[ii])
            nn = np.array([len(x) for x in t.query_ball_point(uvec[ii], rad)])
            keep[ii[nn > cuts.burst_n]] = False
    counts["after_bursts"] = int(keep.sum())
    return subset(d, keep), counts


def tracklets(d: dict, cuts: Cuts = Cuts()) -> tuple[dict, dict]:
    """Keep only dots that have a partner on a different exposure the same night, close enough that the
    pair could be an object beyond Neptune (at most max_rate_arcsec_hr of sky motion plus slack).
    This removes the large majority of lone noise dots before linking. Nights where an object was
    caught on only one exposure are lost: a stated limitation of this step."""
    uvec = ob.unit(d["ra"], d["dec"])
    night = night_of(d["mjd"])
    keep = np.zeros(len(night), bool)
    max_dt_days = 0.25
    reach = 2 * np.sin((cuts.max_rate_arcsec_hr * max_dt_days * 24 + cuts.tracklet_slack) * ARCSEC / 2)
    for n in np.unique(night):
        ii = np.where(night == n)[0]
        if len(ii) < 2:
            continue
        pairs = cKDTree(uvec[ii]).query_pairs(reach, output_type="ndarray")
        if not len(pairs):
            continue
        a, b = ii[pairs[:, 0]], ii[pairs[:, 1]]
        dt = np.abs(d["mjd"][a] - d["mjd"][b])
        sep = np.linalg.norm(uvec[a] - uvec[b], axis=1) / ARCSEC
        ok = (d["exp"][a] != d["exp"][b]) & (dt >= cuts.min_tracklet_min / 1440.0) & \
             (sep <= cuts.max_rate_arcsec_hr * dt * 24 + cuts.tracklet_slack)
        keep[a[ok]] = True; keep[b[ok]] = True
    return subset(d, keep), {"before": int(len(keep)), "after": int(keep.sum())}


def _prep(d: dict) -> dict:
    g = dict(d)
    g["t"] = ob.tdb_days(d["mjd"])
    g["obs"] = ob.observer(d["mjd"])
    g["u"] = ob.unit(d["ra"], d["dec"])
    g["night"] = night_of(d["mjd"])
    return g


def link(d: dict, cuts: Cuts = Cuts(), log=None, full: dict | None = None) -> tuple[list[dict], dict]:
    """Returns (links, stats). Each link: indices into `full` if given, else into d; fitted state, rms, elements.
    `d` is what gets linked (e.g. after tracklets()); `full` is the cleaned set used to harvest extra dots, so
    nights lost by the same-night step can still add detections to a link that is already found."""
    g = _prep(d)
    t, O, U, night = g["t"], g["obs"], g["u"], g["night"]
    nights = np.unique(night)
    stats = dict(n_dets=len(t), n_nights=len(nights), pairs=0, sets=0, fits=0)
    if len(nights) < cuts.link_min_nights:
        return [], stats
    members = {n: np.where(night == n)[0] for n in nights}
    sky_tree = {n: cKDTree(U[members[n]]) for n in nights}
    t_night = {n: float(np.mean(t[members[n]])) for n in nights}
    O_night = {n: np.mean(O[members[n]], axis=0) for n in nights}
    coarse = 2 * np.sin(cuts.coarse_arcsec * ARCSEC / 2)
    tol = cuts.tol_arcsec * ARCSEC
    gammas = np.linspace(1 / cuts.r_max, 1 / cuts.r_min, cuts.n_gamma)
    od = np.einsum("ij,ij->i", O, U)
    o2 = np.einsum("ij,ij->i", O, O)
    found: dict[frozenset, tuple] = {}
    for gam in gammas:
        r = 1.0 / gam
        rho = -od + np.sqrt(od ** 2 - o2 + r * r)
        P = O + rho[:, None] * U
        vmax = 1.02 * np.sqrt(2 * ob.MU_BARY / r)
        ptree = {n: cKDTree(P[members[n]]) for n in nights}
        for ia, na in enumerate(nights):
            for nb in nights[ia + 1: ia + 1 + cuts.pair_next_nights]:
                span = t[members[nb]].max() - t[members[na]].min()
                if span > cuts.pair_max_days:
                    continue
                sdm = ptree[na].sparse_distance_matrix(ptree[nb], vmax * span, output_type="ndarray")
                if not len(sdm):
                    continue
                i = members[na][sdm["i"]]; j = members[nb][sdm["j"]]
                dtp = t[j] - t[i]
                V = (P[j] - P[i]) / dtp[:, None]
                ok = np.einsum("ij,ij->i", V, V) <= vmax ** 2
                i, j, V = i[ok], j[ok], V[ok]
                stats["pairs"] += len(i)
                if not len(i):
                    continue
                acc = -ob.MU_BARY * P[i] / r ** 3
                hit_nights = np.full(len(i), 2)
                best = {}
                for nc in nights:
                    if nc == na or nc == nb:
                        continue
                    tau = (t_night[nc] - t[i])[:, None]
                    Pc = P[i] + V * tau + 0.5 * acc * tau ** 2
                    w = Pc - O_night[nc]
                    w /= np.linalg.norm(w, axis=1, keepdims=True)
                    dist, idx = sky_tree[nc].query(w, k=4, distance_upper_bound=coarse)
                    valid = np.isfinite(dist)
                    if not valid.any():
                        continue
                    rows, cols = np.where(valid)
                    c = members[nc][idx[rows, cols]]
                    tau = (t[c] - t[i[rows]])[:, None]
                    Pc = P[i[rows]] + V[rows] * tau + 0.5 * acc[rows] * tau ** 2
                    w = Pc - O[c]
                    w /= np.linalg.norm(w, axis=1, keepdims=True)
                    sep = np.linalg.norm(w - U[c], axis=1)
                    good = sep < tol
                    if not good.any():
                        continue
                    rg, cg, sg = rows[good], c[good], sep[good]
                    o = np.lexsort((sg, rg))
                    rg, cg = rg[o], cg[o]
                    first = np.concatenate([[True], rg[1:] != rg[:-1]])
                    hit_nights[rg[first]] += 1
                    best[nc] = (rg[first], cg[first])
                sel = np.where(hit_nights >= cuts.link_min_nights)[0]
                if not len(sel):
                    continue
                selset = set(sel.tolist())
                extra = {s: [] for s in selset}
                for nc, (rg, cg) in best.items():
                    for a_, b_ in zip(rg.tolist(), cg.tolist()):
                        if a_ in selset:
                            extra[a_].append(b_)
                for s in sel.tolist():
                    key = frozenset([int(i[s]), int(j[s]), *extra[s]])
                    if key not in found:
                        found[key] = (np.concatenate([P[i[s]], V[s]]), float(t[i[s]]))
    stats["sets"] = len(found)
    if getattr(cuts, "debug", False):
        stats["_found"] = found
    if log:
        log(f"  linking: {stats['pairs']} pairs tested, {len(found)} candidate sets")
    # fit, harvest, refit
    links, seen, claimed = [], set(), set()
    attempted: dict[int, list[int]] = {}
    attempted_n: list[int] = []
    attempt_state: list[str] = []
    h = _prep(full) if full is not None else g
    if full is not None:
        assert list(full["exp_names"]) == list(d["exp_names"])
    order = sorted(found.items(), key=lambda kv: -len(kv[0]))
    stats["sets_fitted_cap"] = cuts.max_fits   # cap counts fits actually run, not sets skipped as look-alikes
    harvest = cuts.harvest_arcsec * ARCSEC
    for key, (st0, t0) in order:
        if stats["fits"] >= cuts.max_fits:
            stats["stopped_at_cap"] = True
            break
        ii = np.array(sorted(key))
        if frozenset(ii.tolist()) in seen or sum(1 for q in key if q in claimed) >= 3:
            stats['skip_claimed'] = stats.get('skip_claimed', 0) + 1
            continue
        # skip near-duplicates of a larger set already fitted (same object, different seed pair or distance)
        overlap: dict[int, int] = {}
        for q in key:
            for sid in attempted.get(q, ()):
                overlap[sid] = overlap.get(sid, 0) + 1
        need = max(3, int(0.75 * len(key)))
        # a near-duplicate is skipped once its family succeeded, died in the first cheap fit, or failed 3 times
        if any(c >= need and (attempt_state[sid_] in ("ok", "fit1") or attempt_state[sid_] == "fail3")
               for sid_, c in overlap.items()):
            stats['skip_dup'] = stats.get('skip_dup', 0) + 1
            continue
        fam = [sid_ for sid_, c in overlap.items() if c >= need]
        if len(fam) >= 3:
            stats['skip_dup'] = stats.get('skip_dup', 0) + 1
            continue
        sid = len(attempted_n); attempted_n.append(len(key)); attempt_state.append("pending")
        for q in key:
            attempted.setdefault(q, []).append(sid)
        stats["fits"] += 1
        try:
            st, rms, res = ob.fit_kepler(st0, t0, t[ii], O[ii], U[ii])
        except Exception:
            continue
        if not np.isfinite(rms) or rms > 3 * cuts.max_rms:
            stats['fail_fit1'] = stats.get('fail_fit1', 0) + 1
            attempt_state[sid] = "fit1"
            continue
        # harvest: nearest dot on every exposure, widening first then tightening, refitting each time
        jj = None
        ok_h = True
        for rad in (cuts.harvest_first_arcsec, cuts.harvest_first_arcsec / 2, cuts.harvest_arcsec):
            pu = ob.predict(st, t0, h["t"], h["obs"])
            sep = np.linalg.norm(pu - h["u"], axis=1)
            cand = np.where(sep < rad * ARCSEC)[0]
            pick = {}
            for c in cand:
                e = h["exp"][c]
                if e not in pick or sep[c] < sep[pick[e]]:
                    pick[e] = c
            jj = np.array(sorted(pick.values()))
            if len(jj) < cuts.min_dets or len(np.unique(h["night"][jj])) < cuts.min_nights:
                ok_h = False
                break
            try:
                last = rad == cuts.harvest_arcsec
                use = jj if (last or len(jj) <= 30) else jj[np.linspace(0, len(jj) - 1, 30).astype(int)]
                st, rms, res = ob.fit_kepler(st, t0, h["t"][use], h["obs"][use], h["u"][use], max_nfev=25 if last else 40)
                if not last and len(jj) > 30:
                    rms = float("nan")
            except Exception:
                ok_h = False
                break
        if not ok_h:
            stats['fail_harvest'] = stats.get('fail_harvest', 0) + 1
            attempt_state[sid] = "failed"
            continue
        fk = frozenset(jj.tolist())
        if fk in seen:
            continue
        # trim the worst dot while the fit is too loose, as long as the link keeps enough dots and nights
        while (len(jj) > cuts.min_dets and
               (np.sqrt(np.mean(np.sum(res ** 2, axis=1))) > cuts.max_rms or np.max(np.linalg.norm(res, axis=1)) > cuts.max_resid)):
            worst = int(np.argmax(np.linalg.norm(res, axis=1)))
            jj2 = np.delete(jj, worst)
            if len(np.unique(h["night"][jj2])) < cuts.min_nights:
                break
            jj = jj2
            try:
                st, rms, res = ob.fit_kepler(st, t0, h["t"][jj], h["obs"][jj], h["u"][jj], max_nfev=20)
            except Exception:
                break
        fk = frozenset(jj.tolist())
        if fk in seen:
            continue
        el = ob.elements(st)
        rmax = float(np.max(np.linalg.norm(res, axis=1)))
        if not (np.isfinite(rms) and rms <= cuts.max_rms and rmax <= cuts.max_resid and el["bound"]):
            stats['fail_final'] = stats.get('fail_final', 0) + (1 if el['bound'] else 0)
            stats['fail_unbound'] = stats.get('fail_unbound', 0) + (0 if el['bound'] else 1)
            attempt_state[sid] = "failed"
            continue
        attempt_state[sid] = "ok"
        seen.add(fk); seen.add(frozenset(ii.tolist()))
        claimed.update(jj.tolist())
        links.append(dict(idx=jj, state=st, t0=t0, rms=rms, max_resid=rmax, n_dets=len(jj),
                          n_nights=int(len(np.unique(h["night"][jj]))), arc_days=float(h["t"][jj].max() - h["t"][jj].min()),
                          mag=float(np.median(h["mag"][jj])), **el))
    # merge links that share most of their dots: keep the one with more dots, then lower rms
    links.sort(key=lambda L: (-L["n_dets"], L["rms"]))
    final = []
    for L in links:
        s = set(L["idx"].tolist())
        if any(len(s & set(F["idx"].tolist())) >= 2 for F in final):
            continue
        final.append(L)
    stats["links"] = len(final)
    return final, stats


def cuts_dict(cuts: Cuts) -> dict:
    return asdict(cuts)
