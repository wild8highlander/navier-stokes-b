# pygyre — high-performance Python engines of the Phase Gyre Atlas 3D lab.
#
# from pygyre import GyreGrid, DipoleRun, TaylorGreenRun
# grid = GyreGrid(128)                       # any power of two, not pinned 32
# run = DipoleRun(grid, Ro=0.6, Re=1000, mode="pulsed_bkm").run_all()
# print(run.finish()["Omega_peak"])

__version__ = "1.2.0"

from .spectral import GyreGrid, THETA_B, C_BKM
from .initfields import init_dipole, init_taylor_green
from .runs import DipoleRun, TaylorGreenRun, make_run
from .forecast import GyreForecaster

__all__ = [
    "GyreGrid", "THETA_B", "C_BKM",
    "init_dipole", "init_taylor_green",
    "DipoleRun", "TaylorGreenRun", "make_run",
    "GyreForecaster",
]
