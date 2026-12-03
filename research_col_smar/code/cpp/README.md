# cpp/ — the C++ long-double track

The analytic core in `long double`, plus the snapshot/ensemble reducers.

| File | Role |
|------|------|
| `sk_core.hpp` | Lilly/Pao/Heisenberg core (long double) |
| `p1_lilly.cpp` | quadrature verification of the Lilly relation (err ~3e-10) |
| `p2_closures.cpp` | Heisenberg/Pao closures + dissipation checks |
| `p3_apriori_cpp.cpp` | a-priori C_s on synthetic fields |
| `p5_regularity.cpp` | analytic block + snapshot reduce + mini-DNS 16³ |
| `p5c_stretch.cpp`, `p5d_qr.cpp` | tensor reduces (inputs dumped by the Python track) |

Build & run all: `make run` (writes `results/p*_cpp.json`).
Full documentation: see [../README.md](../README.md).
