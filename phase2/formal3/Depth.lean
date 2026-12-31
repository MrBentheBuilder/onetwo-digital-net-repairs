import DepthData
open Opt Direct Trial
set_option maxRecDepth 50000
set_option maxHeartbeats 12000000
namespace Depth
def rev (n k : Nat) := (List.range k).foldl (fun x j => (x <<< 1) ||| ((n >>> j) &&& 1)) 0
def seedArray : Array Tab := #[#[1,0,1]] ++ ((seeds.splitOn ";").map vec).toArray
def poly (i : Nat) :=
  let a := seedArray[i]!
  if i == 0 then 2 else (1 <<< rd a 0) ||| (rd a 1 <<< 1) ||| 1
def mul (p q : Nat) : Nat := Id.run do
  let mut z := 0
  for j in [:q.log2+1] do
    if q.testBit j then z := z ^^^ (p <<< j)
  return z
def apply (a : Tab) (u : Nat) : Nat := Id.run do
  let mut z := 0
  for j in [:u.log2+1] do
    if u.testBit j then z := z ^^^ rd a j
  return z
def make (i : Nat) : Tab := Id.run do
  let a := seedArray[i]!
  let e := rd a 0
  let lo := poly i ^^^ (1 <<< e)
  let mut c := #[]
  for j in [:e] do
    c := c.push (rev (rd a (j+2)) (j+1))
  for j in [:80-e] do
    let next := (rd c j <<< e) ^^^ apply c (lo <<< j)
    c := c.push next
  return c
def sources := Array.ofFn (n:=692) fun i => make i.val
def validate : Bool := Id.run do
  if seedArray.size != 692 then return false
  for i in [:692] do
    let c := sources[i]!
    let d := rd seedArray[i]! 0
    if d == 0 || d > 32 || seedArray[i]!.size != d+2 || (poly i).log2 != d then return false
    for j in [:80] do
      if (rd c j >>> j) != 1 then return false
    for j in [:16] do
      if rev (rd c j) 16 != rd raw (16*i+j) then return false
    if i%2 == 0 && i != 0 then
      let p := poly i
      if d > 16 || poly (i+1) != (mul p p ^^^ p ^^^ 1) then return false
  return poly 0 == 2 && poly 1 == 3

def transpose (c : Tab) (nr nc : Nat) : Tab := Id.run do
  let mut a := #[]
  for r in [:nr] do
    let mut x := 0
    for j in [:nc] do
      if (rd c j).testBit r then x := x ||| (1 <<< j)
    a := a.push x
  return a

def elim (b : Tab) (v m : Nat) : Nat := Id.run do
  let mut x := v
  for _ in [:b.size] do
    if x &&& m == 0 then break
    let t := rd b (x &&& m).log2
    if t == 0 then break
    x := x ^^^ t
  return x
def residual (a b : Tab) (r s : Nat) : Bool := Id.run do
  let mask := (1 <<< (r+s+1))-1
  let mut bs := Array.replicate (r+s+1) 0
  for k in [:r+s] do
    let row := if k<r then rd a k else rd b (k-r)
    let z := elim bs (row &&& mask) mask
    if z == 0 then return false
    bs := bs.setIfInBounds z.log2 z
  return true
def finiteReduction : Nat := Id.run do
  let mut cnt := 1
  for i in [1:346] do
    let p := poly (2*i)
    let e := p.log2
    let a := transpose sources[2*i]! e (3*e)
    for h in [1,p,mul p p] do
      let c := Array.ofFn (n:=3*e) fun j => apply sources[2*i+1]! (h <<< j.val)
      let b := transpose c (2*e) (3*e)
      for r in [:e] do
        for s in [:2*e] do
          if !(residual a b r s) then return 0
          cnt := cnt+1
  return cnt
theorem sourceIdentity : validate = true := by native_decide
theorem residues : finiteReduction = 497461 := by native_decide
theorem newA : direct raw pairsA pairsT = 345 ∧ cost raw pairsT = 1637 := by native_decide
theorem newB : direct raw flipsA flipsT = 345 ∧ cost raw flipsT = 1621 := by native_decide
end Depth
#print axioms Depth.sourceIdentity
#print axioms Depth.residues
#print axioms Depth.newA
#print axioms Depth.newB
