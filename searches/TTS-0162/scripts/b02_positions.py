"""DR4 position, G and BP-RP for the 3 stars whose Gaia eclipse period equals the speed-only orbit period
(bulk_dr4.answer: range reads of all_source_astrometry / all_source_photometry). Writes data/eb3_pos.csv."""
import bulk_dr4 as b
ids = '2951130032622172544,6138145639130739584,5817287603328976512'
a = b.answer(f'SELECT source_id, ra, dec, parallax, pmra, pmdec FROM gaiadr4.all_source_astrometry WHERE source_id IN ({ids})')
p = b.answer(f'SELECT source_id, phot_g_mean_mag, bp_rp FROM gaiadr4.all_source_photometry WHERE source_id IN ({ids})')
a.merge(p, on='source_id').to_csv('eb3_pos.csv', index=False)
