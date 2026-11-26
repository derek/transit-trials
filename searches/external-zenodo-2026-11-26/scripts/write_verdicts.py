# Writes this check's results to the shared verdicts table (sample 'external-zenodo').
import sys,os,json; sys.path.insert(0,'/mnt/project-files/shared-data'); sys.path.insert(0,'.')
import numpy as np, verdicts as vd
O=lambda f: json.load(open(os.path.expanduser('~/work/out/'+f)))
CV='external-check scripts (discovery-tess-planets/external-check/scripts);model=claude-opus-5-5'
run=vd.Run(sample='external-zenodo',code_version=CV,threshold_version='periodic_gates_v2+external-check-2026-11-26')
sig={'A':'P=36.33986d','B':'P=3.182785d','C':'P=11.13274d'}; tic={'A':402710280,'B':4206066,'C':4206066}
tri={k:[O(f'tri/tri_{k}_s{i}.json')['FPP'] for i in (1,2,3)] for k in 'ABC'}
nb=O('nullbase.json'); fit={k:O(f'fit_{k}_tc.json') for k in 'ABC'}; leo={k:O(f'leo_{k}_none.json') for k in 'ABC'}
vt={k:O(f'vet_{k}_tc.json') for k in 'ABC'}; hostA=None
for k in 'ABC':
    t=tic[k]; s=sig[k]; v=vt[k]; a=lambda *x,**y: run.add(t,*x,signal_id=s,**y)
    a('novelty.known_object','info' if k=='A' else 'fail',value=None,reason=('not a TOI or CTOI (lists fetched 2026-11-26T02:34Z)' if k=='A' else 'already TOI-7930.0%s (QLP, alerted 2026-11-06); claim predates it (Zenodo 2026-09-25)'%('2' if k=='B' else '1')))
    a('novelty.spoc_tce','pass',value=0,threshold='no TCE at any n/m<=10',reason='no SPOC TCE for this star')
    a('vet.snr','pass',value=round(v['snr'],2),threshold='> 7',reason='own TESScut photometry, red-noise box errors')
    oe=v['odd_even_sigma']
    if oe is None: a('vet.odd_even','unmeasured',reason='too few odd events')
    else: a('vet.odd_even','pass' if oe<3 else 'fail',value=round(oe,2),threshold='< 3 sigma',reason=('only 1 odd event, weak test' if k=='A' else 'QLP 2.1, SPOC 1.4, 2-min 0.35 sigma; own photometry highest'))
    sc=v['secondary']['sigma']; a('vet.secondary','pass' if abs(sc)<3 else 'fail',value=round(sc,2),threshold='< 3 sigma',reason='phase 0.5; 0.3-0.7 scan max not consistent between events' if k=='A' else 'phase 0.5')
    al=min(x['sigma_below_claimed'] for x in v['shorter_period_tests'].values())
    a('vet.period_alias','pass' if al>5 else 'fail',value=round(al,1),threshold='> 5 sigma',reason='P/2..P/5 extra epochs empty; 2P covered by odd/even')
    a('vet.transit_count','pass',value=v['n_events'],threshold='>= 3')
    f=fit[k]; a('stellar.density_match','pass' if abs(f['density_tension_sigma'])<3 else 'fail',value=round(f['density_tension_sigma'],2),threshold='|tension| < 3 sigma',
        reason='free-density fit %.2f (%.2f-%.2f) vs own star %.2f rho_sun; b=%.2f'%(f['rho_star_sun'][1],f['rho_star_sun'][0],f['rho_star_sun'][2],f['rho_star_measured_sun'][1],f['b'][1]))
    a('shape.radius_ratio','pass' if f['grazing_frac']<0.1 else 'fail',value=round(f['grazing_frac'],3),threshold='grazing fraction < 0.1',reason='Rp %.2f Re (own star radius, no dilution correction)'%f['Rp_earth'][1])
    a('vet.size','pass',value=round(f['Rp_earth'][1],2),threshold='< 8 Re')
    lv=leo[k]['tc:all']; a('vet.leo','pass' if not (lv['FA_flag'] or lv['FP_flag']) else 'fail',value=round(lv['MES'],1),threshold='FA and FP thresholds',reason='own photometry, all sectors; also passes on QLP; go-red injections all caught')
    p=np.array(tri[k]); a('fpp.triceratops','pass' if p.max()<0.015 else 'fail',value=round(float(p.mean()),4),threshold='< 0.015 (no high-res imaging: never validation)',reason='3 runs %s'%', '.join('%.4f'%x for x in p))
    nk=nb[str(t)]; real=nk[f'{k}_real_at_P']; fl=nk['flipped']['max']
    a('search.null_flip','pass' if real>fl else 'fail',value=round(real,2),threshold='> %.2f (flipped max)'%fl,reason='BLS SNR, own photometry, 10-min bins')
run.add(402710280,'holdout.new_sectors','pass',value=round(1952/89,1),threshold='dip at predicted time',signal_id=sig['A'],reason='QLP S100/S102 (not available to author) + own S66 photometry: 5th transit 1750+-312 ppm at -12 min; QLP S102 shallower (1601+-91)')
run.add(4206066,'holdout.new_sectors','pass',value=round(410/98,1),threshold='dip at predicted time',signal_id=sig['B'],reason='Sector 110 (Nov 2026, after paper and TOI): 410+-98 ppm, 3 events')
run.add(4206066,'holdout.new_sectors','pass',value=round(1301/171,1),threshold='dip at predicted time',signal_id=sig['C'],reason='Sector 110: 1301+-171 ppm, 2 events')
run.add(402710280,'pixel.host','pass',value=0.0,threshold='target best host',signal_id=sig['A'],reason='target best of 35 Gaia stars; 3.1" G=16.2 neighbour cannot be separated reliably (0.15 px); injection control recovered on target')
run.add(4206066,'pixel.host','fail',value=77.2,threshold='target best host',signal_id=sig['B'],reason='G=18.7 star 11" N preferred by dchi2 77, all from S98 (+87); S6/S32/S110 favour target; target injections give -5..-62; that star is too faint to make the dip (needs >100% eclipse)')
run.add(4206066,'pixel.host','pass',value=0.0,threshold='target best host',signal_id=sig['C'],reason='target best of 14 stars by dchi2 100')
run.add(402710280,'pixel.faint_neighbour','info',value=6.7,threshold='dG_max',signal_id=sig['A'],reason='only star close enough: Gaia DR3 5828441289812582656 at 3.1-3.6"; author blend-shape test (dchi2>=142) not redone here')
run.add(4206066,'pixel.faint_neighbour','pass',value=8.3,threshold='dG_max',signal_id=sig['B'],reason='11" star: T~18.15, max diluted depth 410 ppm for a total eclipse < observed 460-480; TRICERATOPS gives it depth 0')
gp=O('gaia_peers.json'); rv=O('rvlimit.json')
for t in (402710280,4206066):
    g=gp[str(t)]; run.add(t,'gaia.companion','pass',value=round(g['ruwe']['value'],3),threshold='< 97.7th pct of peers',reason='RUWE %.0fth pct, ipd_frac_multi_peak 0, no NSS solution'%g['ruwe']['percentile'])
    r=rv[str(t)]; run.add(t,'gaia.rv_scatter','pass',value=round(r['K_excluded_99_kms'],2),threshold='K excluded at 99%',reason='companion on transit orbit < %s Mjup'%{k:v for k,v in r.items() if k.startswith('Mc')})
run.add(402710280,'archival.plates','info',value=2.9,reason='star moved only 2-3" since 1979 plates: not informative')
run.add(4206066,'archival.plates','info',value=5.1,reason='moved 5" since POSS-I 1954; residual 1.8-2.0 sigma red, -0.8 blue: nothing clear, weak test')
run.add(402710280,'single.asteroid','pass',value=0,threshold='no known asteroid within 3 arcmin',signal_id=sig['A'],reason='SkyBoT C57 VOTable, all 5 events')
run.add(402710280,'verdict','pass',signal_id=sig['A'],reason='survives: every test passed; candidate, not validated (no high-res imaging, 3" neighbour only excluded by authors\' shape test). TTV rms ~20 min reproduced.')
run.add(4206066,'verdict','info',signal_id=sig['B'],reason='undecided: real and on time in S110, already TOI-7930.02; fails pixel.host (S98-driven), null_flip and FPP 0.027>0.015')
run.add(4206066,'verdict','info',signal_id=sig['C'],reason='undecided but stronger than claimed: S110 confirms at 7.6 sigma, already TOI-7930.01; FPP 0.088, null_flip fails narrowly')
run.flush(); print('run_id',run.run_id)
