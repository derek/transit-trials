"""Run tools/snr_fakes.py's run() on periodic_gates_v11 (the newest shipped; the tool's own entry point defaults to v8).
  python3 fakes_v11.py sample.csv K N PER SEED"""
import sys; sys.path.insert(0, '/home/user/transit-trials/tools')
import snr_fakes
snr_fakes.run(sys.argv[1], *map(int, sys.argv[2:6]), gates_version=11)
