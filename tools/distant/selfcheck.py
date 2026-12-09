"""Self-check tools for the distant-object linker (hunt Q-0128): jumbled-night null runs and planted fakes.

- jumble(): shifts every night's dots by its own random offset (1 to 10 arcmin). Within-night
  structure and density stay; no real object can still line up across nights. Whatever the linker
  returns on jumbled data is a chance link.
- plant(): adds dots along made-up bound orbits to the real dots of a field. This tests the
  LINKING step only. It cannot test whether the camera would have detected the object; a planted
  dot is kept only if brighter than the exposure's catalogue depth and it survives a fixed loss
  rate for chip gaps.
"""
from __future__ import annotations
import numpy as np
from . import orbit as ob, linker as lk


def jumble(d: dict, seed: int) -> dict:
    rng = np.random.default_rng(seed)
    out = {k: (v.copy() if hasattr(v, "copy") else v) for k, v in d.items()}
    night = lk.night_of(d["mjd"])
    for n in np.unique(night):
        m = night == n
        amp = rng.uniform(60, 600) / 3600.0
        pa = rng.uniform(0, 2 * np.pi)
        out["dec"][m] = d["dec"][m] + amp * np.cos(pa)
        out["ra"][m] = d["ra"][m] + amp * np.sin(pa) / np.cos(np.radians(d["dec"][m]))
    return out


def plant(d: dict, exposures: list[dict], n: int, seed: int, r_range=(25.0, 185.0), mag_range=(21.5, 24.5),
          jitter_arcsec: float = 0.14, keep_prob: float = 0.88, fov_deg: float = 1.05) -> tuple[dict, list[dict]]:
    """exposures: dicts with exposure, ra, dec, mjd (start), exptime, depth95. Returns (dots with fakes, truth list)."""
    rng = np.random.default_rng(seed)
    name_to_idx = {nm: i for i, nm in enumerate(d["exp_names"])}
    ex = [e for e in exposures if e["exposure"] in name_to_idx]
    mjd = np.array([e["mjd"] + e["exptime"] / 172800.0 for e in ex])
    t = ob.tdb_days(mjd); O = ob.observer(mjd)
    cen = ob.unit(np.array([e["ra"] for e in ex]), np.array([e["dec"] for e in ex]))
    depth = np.array([e["depth95"] for e in ex])
    add = {k: [] for k in ("ra", "dec", "mjd", "mag", "exp", "measid")}
    truth = []
    for k in range(n):
        a0 = rng.integers(len(ex))
        # random sky position inside the anchor exposure's field
        off = fov_deg * 0.9 * np.sqrt(rng.uniform()); pa = rng.uniform(0, 2 * np.pi)
        ra0 = ex[a0]["ra"] + off * np.sin(pa) / np.cos(np.radians(ex[a0]["dec"])); dec0 = ex[a0]["dec"] + off * np.cos(pa)
        u0 = ob.unit(ra0, dec0)
        r = rng.uniform(*r_range); e = rng.uniform(0, 0.7); f = rng.uniform(0, 2 * np.pi)
        p = r * (1 + e * np.cos(f)); sm = np.sqrt(ob.MU_BARY / p)
        vr, vt = sm * e * np.sin(f), sm * (1 + e * np.cos(f))
        od = O[a0] @ u0; rho = -od + np.sqrt(od ** 2 - O[a0] @ O[a0] + r * r)
        pos = O[a0] + rho * u0
        rhat = pos / np.linalg.norm(pos)
        e1 = np.cross(rhat, [0, 0, 1.0]); e1 /= np.linalg.norm(e1); e2 = np.cross(rhat, e1)
        th = rng.uniform(0, 2 * np.pi)
        vel = vr * rhat + vt * (np.cos(th) * e1 + np.sin(th) * e2)
        state = np.concatenate([pos, vel])
        mag = rng.uniform(*mag_range)
        pu = ob.predict(state, t[a0], t, O)
        inside = np.einsum("ij,ij->i", pu, cen) > np.cos(np.radians(fov_deg))
        det = inside & (mag < depth - 0.2) & (rng.uniform(size=len(ex)) < keep_prob)
        ra, dec = ob.radec(pu[det])
        ra = ra + rng.normal(0, jitter_arcsec, det.sum()) / 3600 / np.cos(np.radians(dec))
        dec = dec + rng.normal(0, jitter_arcsec, det.sum()) / 3600
        ids = np.where(det)[0]
        nights = len(np.unique(lk.night_of(mjd[ids]))) if len(ids) else 0
        el = ob.elements(state)
        truth.append(dict(k=k, r=r, mag=mag, n_dets=int(det.sum()), n_nights=int(nights), inc=el["inc"], a=el["a"], e=el["e"]))
        for q, i in enumerate(ids):
            add["ra"].append(ra[q]); add["dec"].append(dec[q]); add["mjd"].append(mjd[i]); add["mag"].append(mag)
            add["exp"].append(name_to_idx[ex[i]["exposure"]]); add["measid"].append(f"FAKE.{k}.{q}")
    m = len(add["ra"])
    out = {}
    for key, v in d.items():
        if key == "exp_names":
            out[key] = v
        elif key in add:
            out[key] = np.concatenate([v, np.array(add[key], dtype=v.dtype if key != "measid" else object)])
        elif key == "class_star":
            out[key] = np.concatenate([v, np.full(m, 0.6)])
        elif key in ("x", "y"):
            out[key] = np.concatenate([v, rng.uniform(0, 1e7, m)])      # never a repeating pixel
        else:
            out[key] = np.concatenate([v, np.zeros(m, dtype=v.dtype)])
    return out, truth


def score_fakes(d: dict, links: list[dict], truth: list[dict], min_nights: int = 4) -> dict:
    ids = d["measid"]
    got, mixed = set(), 0
    for L in links:
        tags = [str(ids[i]).split(".")[1] if str(ids[i]).startswith("FAKE.") else None for i in L["idx"]]
        fk = [x for x in tags if x is not None]
        if not fk:
            continue
        top = max(set(fk), key=fk.count)
        if fk.count(top) >= 4 and fk.count(top) >= 0.75 * len(tags):
            got.add(int(top))
        else:
            mixed += 1
    findable = [tr for tr in truth if tr["n_nights"] >= min_nights]
    return dict(planted=len(truth), findable=len(findable), recovered=sum(1 for tr in findable if tr["k"] in got),
                recovered_ids=sorted(got), mixed_links=mixed, findable_truth=findable)
