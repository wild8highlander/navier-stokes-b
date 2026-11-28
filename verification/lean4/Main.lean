import Foundation
import Basic
import BrakingForm
import ProofChain
import Soliton
import KleinQuartic
import InfiniteTime
import Bridge3D
import Screw3D
import LagrangeScrew
import Stability3D

/- `totalVerifiedTheorems` — статический подсчёт объявлений `theorem`
в восьми основных модулях пакета (Foundation, Basic, BrakingForm,
ProofChain, Soliton, InfiniteTime, Bridge3D, KleinQuartic). Значение
обновляется вручную вместе с модулями; динамический контроль —
`python3 tools/audit/audit_lean.py` (считает то же самое из исходников). -/
def totalVerifiedTheorems : Nat := 175

def main : IO Unit := do
  IO.println "Lean 4 type-check OK"
  IO.println s!"Modules: Foundation, Basic, BrakingForm, ProofChain, Soliton, InfiniteTime, Bridge3D, KleinQuartic, Screw3D, LagrangeScrew, Stability3D"
  IO.println s!"Total formal theorems: {totalVerifiedTheorems}"
