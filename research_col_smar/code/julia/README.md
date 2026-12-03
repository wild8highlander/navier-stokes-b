# julia/ — the Julia verification track

Parity mirror of the Python analytics, zero external dependencies
(hand-rolled radix-2 FFT and canonical JSON writer).

| File | Role |
|------|------|
| `sk_core.jl` | shared constants & spectra (GAMMA23, Lilly, Pao β, Heisenberg) |
| `p1_p2_julia.jl` | P1+P2 verification → `results/p1_p2_julia.json` |
| `p5_regularity.jl` | P5: BigFloat analytic block + snapshot reduce + mini 16³ DNS → `results/p5_julia.json` |
| `p5c_stretch.jl` | P5c ensemble reduce |
| `p5d_qr.jl` | P5d ensemble reduce |

Run: `julia p1_p2_julia.jl ../../results` and `julia p5_regularity.jl ../..`
Full documentation: see [../README.md](../README.md).
