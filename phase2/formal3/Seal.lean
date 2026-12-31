import Data
open Opt Direct Trial
set_option maxRecDepth 50000
set_option maxHeartbeats 8000000

-- The finite dynamic program is instantiated on the pinned prefix,
-- with loss 10381 per failed window and one unit per flipped bit.
theorem rootCost : solve raw 345 = 821301 := by native_decide
theorem every_path {i c : Nat} (h : Walk 32768 (edges raw 345) i c) :
    79 * 10381 + 1202 ≤ rd (costTable raw 0) i + c := by
  have h' := opt_le (costTable raw 0) h
  change solve raw 345 ≤ _ at h'
  rw [rootCost] at h'
  exact h'
theorem lower_bound {i c losses edits : Nat} (h : Walk 32768 (edges raw 345) i c)
    (price : rd (costTable raw 0) i + c = 10381 * losses + edits)
    (size : edits ≤ 10380) : losses ≥ 79 ∧ (losses = 79 → edits ≥ 1202) := by
  have b := every_path h
  omega
def basic : Bool :=
  raw.size == 11072 && [single,pairsA,pairsB,flipsA,flipsB].all (fun x => x.size == 346 && x.all (· < 32768)) &&
    [pairsA,flipsA].all (fun x => x.all (· < 16384))
theorem pinned : basic = true := by native_decide
theorem fixedCount : direct raw #[] #[] = 9 := by native_decide
theorem oneCount : direct raw #[] single = 266 ∧ cost raw single = 1202 := by native_decide
theorem twoCount : direct raw pairsA pairsB = 345 ∧ cost raw pairsA = 170 ∧
    cost raw pairsB = 5134 ∧ (pairsA.filter (· != 0)).size = 61 := by native_decide
theorem altCount : direct raw flipsA flipsB = 345 ∧ cost raw flipsA = 166 ∧
    cost raw flipsB = 5253 ∧ (flipsA.filter (· != 0)).size = 63 := by native_decide
#print axioms lower_bound
#print axioms oneCount
#print axioms twoCount
#print axioms altCount
