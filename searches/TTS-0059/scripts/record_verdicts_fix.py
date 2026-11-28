import sys; sys.path.insert(0,'/mnt/project-files/shared-data'); import verdicts as vd
OLD='2026-11-28_etv-ncvz-sband-ebs_1be047'
run=vd.Run(sample='etv-ncvz-sband-ebs', code_version='TTS-0059/scripts@2026-11-28;model=claude-opus-5-5', threshold_version='etv-5x-own-fakes (step 8)', source='searches/TTS-0059/')
new={237290473:'Unconfirmed signal (case TTC-0026 Waltz): third star likely, LTTE orbit 1333+-6 d, 7.7 min, m3 >= ~0.5-0.6 Msun; Gaia acceleration; pixel test not run.',
     255921197:'Unconfirmed signal (case TTC-0027 Anchor): LTTE orbit 1040+-6 d, 10.3 min, m3 >= ~1.4 Msun whose light is unchecked; Gaia acceleration; one eclipse type; pixel test not run.',
     233193944:'Unconfirmed signal (case TTC-0028 Beacon, HD 160861): +-5 min wobble, orbit ~6-8 yr longer than data, m3 >= ~0.4 Msun; Gaia Acceleration9, RUWE 5.9; pixel test not run.'}
for t,why in new.items():
    vd.supersede('Tier corrected: site rules allow Weak candidate only for planet candidates; these triples are Unconfirmed signals until a pixel test.', run_id=OLD, test='verdict', star=t, by='claude-opus-5-5')
    run.add(t,'verdict','pass',reason=why)
run.flush(); print(run.run_id)
