import Depth
open Direct Depth Trial Opt
namespace Bridge
set_option maxRecDepth 50000
set_option maxHeartbeats 12000000
-- Low m bits carry the input combination, excluding column 16.
-- The high field holds a linear form in the editable entries followed by a constant (low bit).
def augmented (R : Array Tab) (d m off : Nat) : Tab := Id.run do
  let mut a := #[]
  for r in [:m-1] do
    let z := rd R[d]! r &&& ((1 <<< m)-1)
    let fixed := z &&& ((1 <<< m)-32769)
    let var := if r < 15 then 2 <<< (off+r) else 0
    let term := var ||| ((z >>> 15) &&& 1)
    a := a.push (fixed ||| (term <<< m))
  return a
def relation (rows : List Nat) (m : Nat) : Nat := Id.run do
  let mut b := Array.replicate m 0
  let mut eqn := 0
  let mut seen := false
  let mask := (1 <<< m)-1
  for x in rows do
    let z := elim b x mask
    if z &&& mask == 0 then
      if seen then return 1
      seen := true
      eqn := (z >>> m) ^^^ 1
    else
      b := b.setIfInBounds (z &&& mask).log2 z
  return eqn
def trans := sources.map fun c => transpose c 37 38
def pair (i m : Nat) : List Nat := Id.run do
  let x := (augmented trans (2*i) m 0).toList
  let y := (augmented trans (2*i+1) m 15).toList
  let mut eqs := []
  for a in [:m] do
    let z := relation (x.take a ++ y.take (m-1-a)) m
    if z != 0 then eqs := z :: eqs
  return eqs
def win (i : Nat) : List Nat := Id.run do
  let x := (augmented trans (2*i) 16 0).toList
  let y := (augmented trans (2*i+1) 16 15).toList
  let z := (augmented trans (2*i+2) 16 30).toList
  let w := (augmented trans (2*i+3) 16 45).toList
  let mut eqs := []
  for a in [:13] do
    for b in [:13-a] do
      for c in [:13-a-b] do
        let v := relation (x.take a ++ y.take b ++ z.take c ++ w.take (12-a-b-c)) 16
        if v != 0 then eqs := v :: eqs
  return eqs
def basis (old : Tab) (eqs : List Nat) : Tab := Id.run do
  let mut b := old
  for e in eqs do
    let v := elim b e ((1 <<< 61)-1)
    if v != 0 then b := b.setIfInBounds v.log2 v
  return b
def blank : Tab := Array.replicate 61 0
def component (ws : List Nat) (a b : Tab) :=
  basis (basis a (b.toList.map (fun x => x <<< 30))) ws
def census : Bool := Id.run do
  let ws := Array.ofFn (n:=345) fun i => win i.val
  if ws[0]! != [] then return false
  let mut acc := Array.replicate 346 blank
  for m in [16:39] do
    for i in [:346] do
      let g := pair i m
      if g.any (fun e => e%2 != 0) then return false
      let t := basis acc[i]! g
      if m == 38 && (t.filter (· != 0)).size != (if i==0 then 7 else 15) then return false
      acc := acc.setIfInBounds i t
    if m == 16 || m == 17 || m == 25 then
      let mut bad := []
      for j in [:345] do
        if rd (component ws[j]! acc[j]! acc[j+1]!) 0 != 0 then bad := (2*j+1) :: bad
      if bad.length != (if m == 16 then 63 else if m == 17 then 65 else 79) then return false
      if m == 25 then
        if matching.length != 61 || !(matching.all (fun x => bad.contains x)) then return false
        let mut last := 0
        for x in matching do
          if last+4 > x then return false
          last := x
  return true
theorem exclusions_and_ranks : census = true := by native_decide
end Bridge
#print axioms Bridge.exclusions_and_ranks
