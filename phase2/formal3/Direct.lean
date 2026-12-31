import Bellman
open Opt
namespace Direct
-- Leading 16 columns, originally packed with first output bit most significant.
def vec (str : String) : Tab := ((str.splitOn " ").map String.toNat!).toArray
def ix : List Nat := List.range 15
def cols (src : Tab) (d : Nat) := src.extract (16*d) (16*d+16)
def rows (c : Tab) : List Nat :=
  (List.range 12).map fun r =>
    (List.range 16).foldl (fun x i => x ||| (((rd c i >>> (15-r)) &&& 1) <<< i)) 0

def slices (r : Array (List Nat)) (i : Nat) : List (List Nat) := Id.run do
  let mut out := []
  for a in [:13] do
    for b in [:13-a] do
      for c in [:13-a-b] do
        let d := 12-a-b-c
        let t := (r[2*i]!.take a ++ r[2*i+1]!.take b)
        let u := (r[2*i+2]!.take c ++ r[2*i+3]!.take d)
        out := (t ++ u.map (fun x => x ||| (x <<< 16))) :: out
  return out

-- Keep the other pair in bits 16..31 when reducing leading columns.
def reduce (b : Tab) (x mask : Nat) : Nat := Id.run do
  let mut v := x
  for _ in [:17] do
    if v &&& mask == 0 then break
    let y := rd b (v &&& mask).log2
    if y == 0 then break
    v := v ^^^ y
  return v

def independent (xs : List Nat) : Bool := Id.run do
  let mut b := Array.replicate 16 0
  for x in xs do
    let v := (reduce b x 65535) &&& 65535
    if v == 0 then return false
    b := b.setIfInBounds v.log2 v
  return true

-- lower 15 bits are fixed-column residuals. For corank one retain
-- rhs in bit 15 and right-pair coefficient mask in bits 0..14 of the result.
def equations (ss : List (List Nat)) : List Nat := Id.run do
  let mut eqs := []
  for xs in ss do
    let mut b := Array.replicate 15 0
    let mut lost := false
    for x in xs do
      let v := reduce b x 32767
      if v &&& 32767 == 0 then
        if lost then return [32768]
        lost := true
        let y := ((v >>> 16) &&& 32767) ||| ((v &&& 32768) ^^^ 32768)
        if !eqs.contains y then eqs := y :: eqs
      else
        b := b.setIfInBounds (v &&& 32767).log2 v
  return eqs

-- Tabulate the image of all subsets by linearity.
def images (basis : List Nat) (bias : Nat := 0) : Tab := Id.run do
  let mut a := #[bias]
  for v in basis do
    let n := a.size
    for j in [:n] do
      let x := rd a j ^^^ v
      a := a.push x
  return a

def combine (c : Tab) (u : Nat) : Nat := Id.run do
  let mut y := 0
  for j in [:15] do
    if u.testBit j then y := y ^^^ rd c j
  return y

def bitCost (v : Nat) : Nat := Id.run do
  let mut c := 0
  let mut x := v
  for _ in [:32] do
    if x == 0 then break
    x := x &&& (x-1)
    c := c+1
  return c

def costTable (src : Tab) (i : Nat) : Tab :=
  let x := cols src (2*i)
  let y := cols src (2*i+1)
  (images (ix.map (fun j => rd x j ||| (rd y j <<< 16)))).map bitCost

def mkEdge (es : List Nat) (w : Tab) : Edge :=
  let col := fun j => es.foldl (fun a x => (a <<< 1) ||| ((x >>> j) &&& 1)) 0
  let t := images (ix.map col)
  let c := col 15
  ⟨t,t.map (fun x => x ^^^ c),w,2^es.length⟩
def edges (src : Tab) (n : Nat) : List Edge :=
  let R := Array.ofFn (n:=692) (fun d => rows (cols src d.val))
  (List.range n).map fun i => mkEdge (equations (slices R i)) (costTable src (i+1))
def solve (src : Tab) (n : Nat) := opt 32768 (costTable src 0) (edges src n)
def act (c : Tab) (v u : Nat) : Tab :=
  (c.setIfInBounds 14 (rd c 14 ^^^ combine c v)).setIfInBounds 15 (rd c 15 ^^^ combine c u)
def direct (src a b : Tab) : Nat :=
  let R := Array.ofFn (n:=692) fun d => rows (act (cols src d.val) (rd a (d.val/2)) (rd b (d.val/2)))
  ((List.range 345).filter fun i => (slices R i).all independent).length
def cost (src a : Tab) : Nat :=
  (List.range 692).foldl (fun s i => s + bitCost (combine (cols src i) (rd a (i/2)))) 0
end Direct

