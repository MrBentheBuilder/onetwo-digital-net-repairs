import Std
namespace Opt
abbrev Tab := Array Nat
@[inline] def rd (a : Tab) (i : Nat) : Nat := a[i]?.getD 0
def put (a : Tab) (key val : Nat) := a.setIfInBounds key (min (rd a key) val)
theorem put_le (a : Tab) (k v i : Nat) : rd (put a k v) i ≤ rd a i := by
  unfold put rd
  rw [Array.getElem?_setIfInBounds]
  split
  · subst k
    split <;> simp <;> omega
  · exact Nat.le_refl _
theorem put_here (a : Tab) (k v : Nat) : rd (put a k v) k ≤ v := by
  unfold put rd
  rw [Array.getElem?_setIfInBounds]
  simp
  split <;> simp <;> omega

def sweep (key value : Tab) (todo : List Nat) (a : Tab) :=
  todo.foldl (fun b i => put b (rd key i) (rd value i)) a

theorem sweep_le (k v : Tab) (is : List Nat) (a : Tab) (i : Nat) :
    rd (sweep k v is a) i ≤ rd a i := by
  induction is generalizing a with
  | nil => exact Nat.le_refl _
  | cons j js ih => exact Nat.le_trans (ih _) (put_le _ _ _ _)
theorem sweep_here (k v : Tab) (is : List Nat) (a : Tab) (i : Nat) (h : i ∈ is) :
    rd (sweep k v is a) (rd k i) ≤ rd v i := by
  induction is generalizing a with
  | nil => simp at h
  | cons j js ih =>
    rcases List.mem_cons.mp h with e|e
    · subst j
      exact Nat.le_trans (sweep_le k v js _ _) (put_here a _ _)
    · exact ih _ e

structure Edge where
  left : Tab
  right : Tab
  weight : Tab
  cap : Nat

def base (n : Nat) (v : Tab) := rd (sweep #[] v (List.range n) #[100000000]) 0
theorem base_le (v : Tab) {i n : Nat} (h : i < n) : base n v ≤ rd v i := by
  have t := sweep_here #[] v (List.range n) #[100000000] i (List.mem_range.mpr h)
  have q : rd #[] i = 0 := by simp [rd]
  rw [q] at t
  exact t
def penalty : Nat := 10381
def charge (e : Edge) (i j : Nat) := if rd e.left i = rd e.right j then 0 else penalty
def advance (n : Nat) (e : Edge) (v : Tab) : Tab :=
  let b := sweep e.left v (List.range n) (Array.replicate e.cap 100000000)
  let fallback := base n v + penalty
  Array.ofFn (n:=n) fun j => min (rd b (rd e.right j.val)) fallback + rd e.weight j.val

theorem advance_le (e : Edge) (v : Tab) {n i j : Nat} (hi : i<n) (hj : j<n) :
    rd (advance n e v) j ≤ rd v i + charge e i j + rd e.weight j := by
  unfold advance
  simp only [rd, Array.getElem?_ofFn, dif_pos hj, Option.getD_some]
  apply Nat.add_le_add_right
  unfold charge
  split
  next h =>
    rw [Nat.add_zero]
    apply Nat.le_trans (Nat.min_le_left _ _)
    have g := sweep_here e.left v (List.range n) (Array.replicate e.cap 100000000) i (List.mem_range.mpr hi)
    rw [h] at g
    exact g
  next => exact Nat.le_trans (Nat.min_le_right _ _) (Nat.add_le_add_right (base_le v hi) _)

def opt (n : Nat) (v : Tab) (es : List Edge) :=
  base n (es.foldl (fun a e => advance n e a) v)
inductive Walk (n : Nat) : List Edge → Nat → Nat → Prop where
  | stop (i : Nat) (hi : i<n) : Walk n [] i 0
  | next {es i j c} (e : Edge) (hi : i<n) (hj : j<n) (w : Walk n es j c) :
      Walk n (e::es) i (charge e i j + rd e.weight j + c)
theorem opt_le (v : Tab) {n es i c} (w : Walk n es i c) :
    opt n v es ≤ rd v i + c := by
  induction w generalizing v with
  | stop i hi => simpa [opt] using (base_le v hi)
  | @next es i j c e hi hj w ih =>
    have h := ih (advance n e v)
    change opt n (advance n e v) es ≤ _
    exact Nat.le_trans h (by have t := advance_le e v hi hj; omega)
end Opt
#print axioms Opt.opt_le

