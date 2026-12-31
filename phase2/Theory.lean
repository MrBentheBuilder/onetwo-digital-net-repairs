import Std
namespace Repair

-- bit k selects whether to add an earlier index mask.
def shear (k u n : Nat) := if n.testBit k then n ^^^ u else n

theorem involution {k u : Nat} (small : u < 2^k) (n : Nat) :
    shear k u (shear k u n) = n := by
  have t := Nat.testBit_lt_two_pow small
  unfold shear
  cases h : n.testBit k <;> simp [Nat.testBit_xor, h, t, Nat.xor_assoc]

theorem fixed {k n : Nat} (small : n < 2^k) (u : Nat) : shear k u n = n := by
  simp [shear, Nat.testBit_lt_two_pow small]

theorem stays {k m u n : Nat} (hu : u < 2^k) (hn : n < 2^m) :
    shear k u n < 2^m := by
  by_cases h : n < 2^k
  · rwa [fixed h]
  unfold shear
  split
  · exact Nat.xor_lt_two_pow hn (by omega)
  · exact hn

-- Aligned blocks of length 2^m are described by the bits above the cut.
theorem same_high {k u j : Nat} (hu : u < 2^k) (hj : k ≤ j) (n : Nat) :
    (shear k u n).testBit j = n.testBit j := by
  have lt : u < 2^j := Nat.lt_of_lt_of_le hu (Nat.pow_le_pow_right (by decide) hj)
  unfold shear
  split <;> simp [Nat.testBit_xor, Nat.testBit_lt_two_pow lt]

def edited (C : Nat → Nat) (k u n : Nat) :=
  if n.testBit k then C n ^^^ C u else C n

theorem reindex (C : Nat → Nat) (lin : ∀ x y, C (x ^^^ y) = C x ^^^ C y)
    (k u n : Nat) : edited C k u n = C (shear k u n) := by
  unfold edited shear
  split <;> simp [lin]

theorem pair_permutation (A B : Nat → Nat)
    (a : ∀ x y, A (x ^^^ y) = A x ^^^ A y)
    (b : ∀ x y, B (x ^^^ y) = B x ^^^ B y)
    {k u : Nat} (hu : u < 2^k) (m : Nat) :
    ∃ f : Nat → Nat, (∀ n, f (f n) = n) ∧ (∀ n, n < 2^m → f n < 2^m) ∧
      (∀ n, (edited A k u n, edited B k u n) = (A (f n), B (f n))) :=
  ⟨shear k u, involution hu, fun _ hn => stays hu hn,
   fun n => by rw [reindex A a, reindex B b]⟩

-- For a row stack, r ranges over XORs of selected rows, including the empty set.
-- old r is their sum on fixed columns. bit r is the appended component.
def Independent (old : Nat → Nat) (bit : Nat → Bool) : Prop :=
  ∀ r, r ≠ 0 → ¬ (old r = 0 ∧ bit r = false)

theorem one_column (old : Nat → Nat) (bit : Nat → Bool) :
    Independent old bit ↔ (∀ r, r ≠ 0 → old r = 0 → bit r = true) := by
  unfold Independent
  constructor
  · intro h r hr ho
    cases hb : bit r
    · exact False.elim (h r hr ⟨ho,hb⟩)
    · rfl
  · intro h r hr z
    have t := h r hr z.1
    simp [t] at z

theorem two_relations (old : Nat → Nat) (bit : Nat → Bool)
    (lin : ∀ x y, bit (x ^^^ y) = (bit x ^^ bit y))
    (x y : Nat) (hx : x ≠ 0) (hy : y ≠ 0) (hz : x ^^^ y ≠ 0)
    (ox : old x = 0) (oy : old y = 0) (oz : old (x ^^^ y) = 0) :
    ¬ Independent old bit := by
  rw [one_column]
  intro h
  have t := h _ hz oz
  simp [lin,h _ hx ox,h _ hy oy] at t

-- Packed affine equation. Bit 0 stores the RHS. Other positions select flips.
def parity (s : List Nat) (w : Nat) : Bool :=
  s.foldr (fun i v => w.testBit i ^^ v) false

theorem parity_add (s : List Nat) (x y : Nat) :
    parity s (x ^^^ y) = (parity s x ^^ parity s y) := by
  induction s with
  | nil => rfl
  | cons a t ih =>
    simp only [parity, List.foldr_cons, Nat.testBit_xor] at *
    rw [ih]
    generalize x.testBit a = p
    generalize y.testBit a = q
    generalize List.foldr (fun i v => x.testBit i ^^ v) false t = r
    generalize List.foldr (fun i v => y.testBit i ^^ v) false t = s
    cases p <;> cases q <;> cases r <;> cases s <;> rfl

def total (xs : List Nat) := xs.foldr (fun x z => x ^^^ z) 0

theorem obstruction (xs : List Nat) (cert : total xs = 1)
    (s : List Nat) (rhs : parity s 1 = true) :
    ¬ ∀ x ∈ xs, parity s x = false := by
  intro sat
  have h : parity s (total xs) = false := by
    clear cert
    induction xs with
    | nil =>
      have e := parity_add s 0 0
      simpa using e
    | cons x ys ih =>
      change parity s (x ^^^ total ys) = false
      rw [parity_add, sat x (by simp), ih (fun a ha => sat a (by simp [ha]))]
      rfl
  rw [cert,rhs] at h
  contradiction

-- A relative shear between adjacent pairs has no global compatibility cost on a path.
theorem shear_comp {k u v : Nat} (hv : v < 2^k) (n : Nat) :
    shear k u (shear k v n) = shear k (v ^^^ u) n := by
  have h := Nat.testBit_lt_two_pow hv
  unfold shear
  cases e : n.testBit k <;> simp [Nat.testBit_xor,h,e,Nat.xor_assoc]

def links (u : Nat) : List Nat → List Nat
  | [] => []
  | v :: vs => (u ^^^ v) :: links v vs

def integrate (u : Nat) : List Nat → List Nat
  | [] => []
  | d :: ds => (u ^^^ d) :: integrate (u ^^^ d) ds

theorem path_lift (u : Nat) (ds : List Nat) :
    links u (integrate u ds) = ds := by
  induction ds generalizing u with
  | nil => rfl
  | cons d ds ih =>
    simp [links,integrate,← Nat.xor_assoc,ih]

theorem path_small {k u : Nat} {ds : List Nat} (hu : u < 2^k)
    (hd : ∀ d ∈ ds, d < 2^k) : ∀ v ∈ integrate u ds, v < 2^k := by
  induction ds generalizing u with
  | nil => simp [integrate]
  | cons d ds ih =>
    have p := Nat.xor_lt_two_pow hu (hd d (by simp))
    simp only [integrate,List.mem_cons]
    intro v hv
    rcases hv with rfl | t
    · exact p
    · exact ih p (fun w hw => hd w (by simp [hw])) _ t

-- When block length is at most 2^k, the selected input bit is constant
-- across the block, hence every point receives the same digital shift.
theorem block_shift (C : Nat → Nat) (u k a b : Nat)
    (hh : a.testBit k = b.testBit k) :
    edited C k u a ^^^ edited C k u b = C a ^^^ C b := by
  unfold edited
  rw [hh]
  split
  · rw [Nat.xor_assoc,← Nat.xor_assoc (C u),Nat.xor_comm (C u) (C b),
        Nat.xor_assoc (C b),Nat.xor_self,Nat.xor_zero]
  · rfl

end Repair
#print axioms Repair.pair_permutation
#print axioms Repair.obstruction
#print axioms Repair.one_column

