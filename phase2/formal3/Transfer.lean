import Std
-- Logical bridge from the bounded certificate to the unbounded optimum.
namespace Transfer
variable {α : Type} {F G : α → Prop} {hits cost : α → Nat}

def optimal (f : α → Prop) (a b : α → Nat) (s : α) :=
  f s ∧ ∀ x, f x → a x < a s ∨ (a x = a s ∧ b s ≤ b x)

theorem transfer (inc : ∀ x, G x → F x)
    (extendable : ∀ x, optimal F hits cost x → G x)
    (s : α) (hs : optimal F hits cost s) (x : α) :
    optimal G hits cost x ↔ optimal F hits cost x := by
  constructor
  · intro gx
    refine ⟨inc x gx.1, ?_⟩
    have le := gx.2 s (extendable s hs)
    have ge := hs.2 x (inc x gx.1)
    intro y hy
    have yb := hs.2 y hy
    omega
  · intro fx
    exact ⟨extendable x fx, fun y hy => fx.2 y (inc y hy)⟩

-- Iterated congruence reducing the first exponent by three.
theorem residues3 (R : Nat → Prop) (step : ∀ n, R n → R (n+3))
    (base : ∀ n, n < 3 → R n) (n : Nat) : R n := by
  induction n using Nat.strongRecOn with
  | ind n ih =>
    by_cases lt : n < 3
    · exact base n lt
    · have p := step (n-3) (ih (n-3) (by omega))
      rw [Nat.sub_add_cancel (by omega : 3 ≤ n)] at p
      exact p

-- The two-column edit is a composition of binary shears. Compose the
-- later shear first in function notation so the masks refer to original columns.
def action (k u n : Nat) := if n.testBit k then n ^^^ u else n
theorem inverse {k u : Nat} (b : u < 2^k) (n : Nat) :
    action k u (action k u n) = n := by
  cases e : n.testBit k <;> simp [action,e,Nat.testBit_xor,Nat.testBit_lt_two_pow b,Nat.xor_assoc]
def doubleAction (a b n : Nat) := action 15 b (action 14 a n)
theorem twoInverse {a b : Nat} (ha : a < 16384) (hb : b < 32768) (n : Nat) :
    action 14 a (action 15 b (doubleAction a b n)) = n ∧
      doubleAction a b (action 14 a (action 15 b n)) = n := by
  unfold doubleAction
  rw [inverse (k:=15) hb, inverse (k:=14) ha, inverse (k:=14) ha, inverse (k:=15) hb]
  exact ⟨rfl,rfl⟩

theorem twoPrefix {a b : Nat} (ha : a < 16384) (hb : b < 32768)
    {n m : Nat} (hn : n < 2^m) : doubleAction a b n < 2^m := by
  have small : ∀ k u x, u < 2^k → x < 2^m → action k u x < 2^m := by
    intro k u x hu hx
    unfold action
    by_cases h : x < 2^k
    · simp [Nat.testBit_lt_two_pow h,hx]
    · split
      · exact Nat.xor_lt_two_pow hx (by omega)
      · exact hx
  exact small 15 b _ hb (small 14 a n ha hn)

theorem fixedEarly {n : Nat} (h : n < 16384) (a b : Nat) : doubleAction a b n = n := by
  have p : n < 2^14 := h
  have q : n < 2^15 := by omega
  simp [doubleAction, action, Nat.testBit_lt_two_pow p, Nat.testBit_lt_two_pow q]

theorem col15 {a : Nat} (ha : a < 16384) (b : Nat) :
    doubleAction a b 16384 = 16384 ^^^ a := by
  have l : 16384 ^^^ a < 2^15 := Nat.xor_lt_two_pow (by decide) (by omega)
  have q : (16384 : Nat).testBit 14 = true := by decide
  simp [doubleAction,action,q,Nat.testBit_lt_two_pow l]
theorem col16 (a b : Nat) : doubleAction a b 32768 = 32768 ^^^ b := by
  have p : (32768 : Nat).testBit 14 = false := by decide
  have q : (32768 : Nat).testBit 15 = true := by decide
  simp [doubleAction,action,p,q]
end Transfer
#print axioms Transfer.transfer
#print axioms Transfer.twoInverse
#print axioms Transfer.twoPrefix

