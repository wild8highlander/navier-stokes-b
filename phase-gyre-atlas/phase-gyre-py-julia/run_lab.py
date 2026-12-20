#!/usr/bin/env python3
# run_lab.py — thin CLI entry over pygyre.cli.
#   python run_lab.py run --family dipole --N 128 --Ro 0.6 --Re 1000 \
#       --mode pulsed_bkm --out out/dipole128 --html --slices --figures --progress
#   python run_lab.py verify
#   python run_lab.py sweep --family taylor_green --N 32 --out out/sweep_tg
#   python run_lab.py forecast --family dipole --Ro 0.9 --mode const_bkm
import sys

from pygyre.cli import main

if __name__ == "__main__":
    sys.exit(main())
