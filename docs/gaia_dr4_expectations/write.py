import json, os, re
R='/home/user/transit-trials'; P=json.load(open('docs/gaia_dr4_expectations/planets.json')); G=json.load(open('docs/gaia_dr4_expectations/gaia.json'))
CHECK='2026-12-09'; WHEN='"2 Dec 2026, Gaia DR4"'
def q(s): return '"'+s.replace('"','\\"')+'"'
def nextid(text):
    ids=[int(x) for x in re.findall(r'^\s+- id: P(\d+)',text,re.M)]; return max(ids)+1 if ids else 1
def append(case, preds, basis):
    f=f'{R}/cases/{case}/case.yaml'; t=open(f).read()
    os.makedirs(f'{R}/cases/{case}/predictions',exist_ok=True)
    json.dump(basis,open(f'{R}/cases/{case}/predictions/gaia_dr4.json','w'),indent=1)
    if not re.search(r'^predictions:',t,re.M):
        t=t.rstrip('\n')+'\npredictions:   # what the follow-up checks should show (site/README.md, "Predictions")\n'
    else: t=t.rstrip('\n')+'\n'
    n=nextid(t)
    for p in preds:
        t+=f"  - id: P{n}\n    made: 2026-11-28\n"
        if p.get('first'): t+=f"    first_stated: {{date: 2026-11-26, source: {p['first']}}}\n"
        t+=f"    check_by: {CHECK}\n    when: {WHEN}\n    claim: {q(p['claim'])}\n    who: data\n    how: {q(p['how'])}\n    basis: {q(p['basis'])}\n    blind: {p.get('blind','full')}\n"
        if p.get('note'): t+=f"    blind_note: {q(p['note'])}\n"
        t+="    status: pending\n"; n+=1
    open(f,'w').write(t)
def r1(x): return f"{x:.1f}"
for n,d in P.items():
    case=d['case']; basis=f"Gaia DR3 {d['gaia_dr3']} and the case's period, depth and star mass ({d['inputs_source']}); numbers in cases/{case}/predictions/gaia_dr4.json"
    preds=[]
    if n=='Solo':
        preds.append(dict(first='discovery-gaia-dr4/companion_predictions.md (project files)',
          claim="Gaia DR4 finds no orbit for this star with a period of 118 to 166 days, and its dated speeds stay flat to about 1 km/s. A planet of the dip's size (up to 13 Jupiter masses) would move the star by under 0.05 milliarcseconds and swing its speed by under 0.6 km/s, too little to see; a brown dwarf of 50 Jupiter masses would swing it by about 2 km/s, and a small star by more than 3 km/s.",
          how="Gaia DR4's orbit table and dated speeds. An orbit or a speed swing above 2 km/s at 118 to 166 days means a brown dwarf or a star, not a planet, and counts against it. Gaia DR3 had only 3 speed measurements (spread 0.12 km/s), too few to say. No orbit is what a planet predicts but does not prove one.",
          basis=basis))
    else:
        ruwe=d['ruwe_dr3']; rnote = f" Gaia DR3's RUWE (how well a single star fits) was {ruwe:.2f}" + (", already above the usual 1.4 limit, so a wider companion or a close neighbour may be there; that alone does not count against the dip." if ruwe>1.4 else ".")
        preds.append(dict(
          claim=f"Gaia DR4 finds no orbit for this star at the dip's period ({d['P_days']:g} days) or twice it with a speed swing of {d['K_0p08_kms']:.1f} km/s or more, which is the least a companion star (0.08 Suns) on that orbit would cause. A planet of up to 13 Jupiter masses would swing the speed by at most {d['K_13MJ_kms']:.1f} km/s and move the star by at most {max(d['wobble_13MJ_uas'],0.1):.1f} micro-arcseconds, too little for Gaia.",
          how="Gaia DR4's orbit table (two-body orbits) and dated speeds, where Gaia publishes them for a star this bright. An orbit at the dip's period, or twice it, with a swing at or above that size means a star on the target makes the dip, and counts against the planet. No orbit fits a planet but does not prove one, and if DR4 gives no speeds for this star the claim is not checkable."+rnote,
          basis=basis))
    if d['snr_one_snapshot']>=2 and n!='Solo':
        lo,hi=d['gaia_depth_range_ppm']
        p=dict(claim=f"Gaia's own snapshots of this star that fall inside a predicted dip show it {lo/1e4:.2f}% to {hi/1e4:.2f}% fainter than in snapshots outside the dips. Each snapshot is good to about {d['snapshot_noise_ppm']/1e4:.2f}%, so one snapshot in a dip is a {d['snr_one_snapshot']:.0f}-sigma drop.",
          how="Gaia DR4 brightness snapshots (epoch photometry) at the times the TESS schedule, carried back to 2014-2020, puts inside a dip; the list of which snapshots those are is made separately before release (discovery-gaia-dr4/n6_windows.csv). Gaia sees this star separately from neighbours more than about 1 arcsecond away, so in-dip snapshots that are not fainter mean the dip comes from a neighbour. If no snapshot lands inside a dip, or the carried-back schedule is too uncertain, the result is unmeasured, not a pass.",
          basis=basis+". The range is the TESS depth plus or minus two error bars, widened by 10% each way because Gaia sees bluer light than TESS; the snapshot noise is estimated from Gaia DR3's mean brightness error")
        if d['dr3_epoch_photometry_public']:
            p['blind']='partial'; p['note']="Gaia DR3 published this star's 2014-2017 snapshots (its own transit search flagged it), and those are inside DR4 too. The 2017-2020 snapshots are unseen."
        preds.append(p)
    append(case,preds,d)
    print(case,n,len(preds))
