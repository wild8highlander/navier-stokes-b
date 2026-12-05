#!/usr/bin/env python3
"""python3 run_lab.py --self-test | --demo [--png tower.png]"""
import sys

from triad_lab import gates


def main(argv):
    if "--self-test" in argv or len(argv) == 0:
        res = gates.run_all(verbose=True)
        return 0 if not any(g.status == "FAIL" for g in res) else 1
    if "--demo" in argv:
        from triad_lab import viz
        png = argv[argv.index("--png") + 1] if "--png" in argv else "tower.png"
        viz.demo(png)
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
