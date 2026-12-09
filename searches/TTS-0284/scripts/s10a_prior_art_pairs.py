"""TTS-0284 step 10a: the pair list for the prior-art look-up, in the CATALOGUE's own order (swarm_catalog.json). The first run built it from pairs.json
in file order, which numbered the pairs differently from the catalogue (found 9 Dec 2026 when hand-matching); always run this before s10_prior_art.py."""
import json
cat = json.load(open('searches/TTS-0284/data/swarm_catalog.json'))
json.dump([dict(id=g['id'], star_a=g['star_a'], star_b=g['star_b'], pair_numbers=g['pair_numbers']) for g in cat], open('searches/TTS-0284/data/pairs_for_prior_art.json', 'w'))
