# Push Package No. 7 — Code: Ensemble Robustness

`07_ensemble_robustness.py` — the executable of Research No.7: the ensemble
robustness of the coherence response, the statistical follow-up to No.2/No.3.

The script reruns the No.2 synthetic protocol on 16 fresh realizations
(8 gaussian + 8 coherent, seed 20261211, the same K41-Pao protocol and
machinery) with the full response measurement per realization, turning the
realization-level findings of No.2/No.3 into ensemble statistics: the
`w^3`-turnover coefficient `c3` (universality candidate) and the even
`s^2`-channel of the Germano numerator.

Companions in this package: `../theory/07_ensemble_robustness.md` and
`../data/p7g_ensemble_robustness.json`. Byte-identical copy of the module's
`code/07_ensemble_robustness.py`.
