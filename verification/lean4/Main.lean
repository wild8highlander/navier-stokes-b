import Foundation
import Basic
import BrakingForm
import CaptureCycle
import WaveCoupling
import FluxIdentity
import ProofChain
import Soliton
import KleinQuartic
import InfiniteTime
import Bridge3D
import Screw3D
import LagrangeScrew
import Stability3D
import Weak3D

/- `totalVerifiedTheorems` — статический подсчёт объявлений `theorem`
во всех четырнадцати модулях пакета NsbCore (Foundation, Basic, BrakingForm,
CaptureCycle, WaveCoupling, ProofChain, Soliton, InfiniteTime, Bridge3D,
KleinQuartic,
Screw3D, LagrangeScrew, Stability3D, Weak3D — ровно список `roots` в lakefile.lean,
тот же список CORE_MODULES в verification/tests/test_lean_core.py). Значение
обновляется вручную вместе с модулями; динамический контроль —
`python3 tools/audit/audit_lean.py` (считает то же самое из исходников). -/
def totalVerifiedTheorems : Nat := 352

def main : IO Unit := do
  IO.println "Lean 4 type-check OK"
  IO.println s!"Modules: Foundation, Basic, BrakingForm, CaptureCycle, WaveCoupling, FluxIdentity, ProofChain, Soliton, InfiniteTime, Bridge3D, KleinQuartic, Screw3D, LagrangeScrew, Stability3D, Weak3D"
  IO.println s!"Total formal theorems: {totalVerifiedTheorems}"
