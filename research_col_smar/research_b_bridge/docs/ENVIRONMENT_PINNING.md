# ENVIRONMENT_PINNING.md — numerical environments and the bitwise claims

> Added in v4 (the review's points 5/11). The module's DNS studies are
> deterministic **within** a numerical environment and chaotic **across**
> them: last-ulp differences of the FFT/BLAS results are amplified
> exponentially by the dynamics. Every bitwise claim of the module is
> therefore environment-qualified, and this document records the
> environment each protocol was produced in.

## 1. The observed environments

| environment | Python | numpy | BLAS/LAPACK | where |
|---|---|---|---|---|
| producing (pinned protocols №1–№12) | the maintainer's run environment | the recorded pins of each protocol | recorded per protocol | the original runs |
| v4 extension (№13–№18 DNS studies) | 3.12.16 | 2.1.3 | OpenBLAS 0.3.27 (scipy-openblas64, HASWELL kernels) | the v4 execution sandbox |
| v4 post-processing (№15/№18, engine, tests) | 3.12.16 | 2.1.3 | same | the v4 execution sandbox |

Every new DNS protocol (№13, №14, №16, №17) carries an
`provenance.environment` block with its exact `python`/`numpy` versions.

## 2. The bitwise claims and their qualifiers

* **№5 gate G1 / №9 V1 / №11 K1**: bitwise in the producing environment;
  in another environment the same computations agree to machine
  precision (measured 8.5·10⁻¹⁴) — recorded in the protocols since v2.
* **№13 W0a/W0b and №16 F1**: the v4 studies re-run the pinned 48³
  trajectories in the v4 sandbox and reproduce the pinned rows **bitwise
  (dev 0.0)** — the v4 environment is bit-compatible with the producing
  one for this engine. The re-registered gate band (№13 W0b: 1e-2) is
  kept for other environments.
* **The checkpoint round-trips** (№13 W0c, №14 Y0, №16 G0, №17 R1): the
  npz field+rng round-trip is bitwise in any single environment — this
  is what makes the resumable `--budget` runners exact.

## 3. How to reproduce the numbers

1. Pin the environment: `python 3.12`, `numpy==2.1.3` (see
   `requirements.txt`; the full observed stack is in
   `environment.lock.txt`). CPU with AVX2-class kernels (the recorded
   BLAS uses HASWELL kernels).
2. Run the studies through the Makefile (`make studies-v4-dns`) or the
   resumable budget runners directly.
3. Verify: `cd engine && python bb_cli.py verify && python bb_cli.py
   selftest` — the registry re-derives every gate and every claim from
   the protocols, and the claims ledger re-derives every README number.

If your environment differs, expect: the DNS-side bitwise gates to
degrade to machine precision (the K1 precedent), the *statistical*
results to survive (they are ensemble properties), and the post-
processing studies (№10, №15, №18) to remain exact (pure functions of
the committed protocols).

## 4. What is NOT environment-sensitive

* the synthetic-class studies (№1–№3, №7): deterministic functionals of
  seeded fields, verified by machine-precision theorem identities;
* the interval machinery (№10/№15/№18): pure arithmetic on committed
  rows;
* the claims ledger: any environment re-derives the same values.
