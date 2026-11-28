import pandas as pd, json
R='/mnt/project-files/discovery-vetting-tests/results/'
print('# Headline numbers (recomputed from the files named; regenerate with code/numbers.py after code/analyze.py dev and holdout)\n')
k=pd.read_csv('/tmp/vt/data/answer_key.csv'); print('Answer key (data/answer_key.csv): TOIs by subtype and split\n'); print(k.groupby(['subtype','split']).size().unstack().to_markdown()); print()
m=[json.loads(l) for l in open('/tmp/vt/data/measure_v1.jsonl')]; print(f'Measured TOIs (measure_v1.jsonl): {len(m)} rows, {sum(1 for x in m if "err" in x)} with errors\n')
for st in ['dev','holdout']:
    D=pd.read_csv(f'/tmp/vt/data/merged_{st}.csv'); D=D[D.split==st]
    print(f'- {st}: planets {int((D.label==1).sum())}, FPs {int(D.subtype.isin(["off_target","on_target_or_eb","fp_unspecified"]).sum())}, false alarms {int((D.subtype=="false_alarm").sum())}')
print()
for st in ['dev','holdout']:
    print(f'## Per-test table, {st} (test_table_{st}.csv)\n'); T=pd.read_csv(R+f'test_table_{st}.csv')
    print(T[['test','planet_fail','planet_n','planet_loss_%','fp_fail','fp_n','fp_catch_%','off_target_fail','off_target_n','on_target_or_eb_fail','on_target_or_eb_n','fp_gap_fail','fp_gap_n','fp_gapB_fail','fp_gapB_n']].to_markdown(index=False)); print()
    print(f'## Adoption criteria, {st} (adoption_{st}.csv)\n'); print(pd.read_csv(R+f'adoption_{st}.csv',index_col=0).to_markdown()); print()
    print(f'## Matched (Tmag x CROWDSAP) check, {st} (matched_{st}.csv)\n'); print(pd.read_csv(R+f'matched_{st}.csv',index_col=0).to_markdown()); print()
    n=json.load(open(R+f'n2a_null_{st}.json')); print(f'N2a null ({st}): real {n["real"]} of {n["n"]}; shuffled mean {n["null_mean"]:.2f}, max {n["null_max"]}\n')
print('## Redundancy on holdout (redundancy_holdout.txt)\n\n```'); print(open(R+'redundancy_holdout.txt').read()); print('```')
