import json,sys
for t in sys.argv[1:]:
    for tag in ['none','target','nbr']:
        try: d=json.load(open(f'/root/work/rv/{t}/pix_{tag}.json')); s=d['summary']
        except Exception as e: print(t,tag,'missing'); continue
        if 'best_host' not in s: print(t,tag,'UNMEASURED',s.get('reason')); continue
        nr=[x.get('noise_ratio_emp_over_white') for x in d['sectors']]
        print(t,tag,'n',len(s['sectors_used']),'crowded',sum(x.get('crowded',0) for x in d['sectors']),'off %.1f+-%.1f (%.1fs) chi2r %.1f'%(s['offset'],s['err'],s['offset_sigma'],s['chi2r']),
              'best',s['best_host']['is_target'],'G%.1f@%.1f"'%(s['best_host']['G'],s['best_host']['sep']),'tgt d%.0f'%s['target_dchi2_vs_best'],
              'next G%.1f@%.1f" d%.0f'%(s['next_best_other']['G'],s['next_best_other']['sep'],s['next_best_other']['dchi2_vs_best']),
              'NB',s['neighbour'] and '%.1f@%.0f'%(s['neighbour']['G'],s['neighbour']['sep']),'dep %.0f+-%.0f'%(s['psf_depth_ppm'],s['psf_depth_err_ppm']),'det %.0f'%s['dip_detected_dchi2'],
              'noise x%.1f'%(sorted([v for v in nr if v is not None] or [0])[len([v for v in nr if v is not None])//2]), 'notexcl',[(round(x['phot_g_mean_mag'],1),round(x['sep'],1)) for x in s['not_excluded_dchi2_lt9']][:5])
