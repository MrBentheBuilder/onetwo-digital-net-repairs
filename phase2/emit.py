import json
from pathlib import Path
Z=json.load(open('xor.json'))
with open('Checks.lean','w',encoding='utf8')as f:
 f.write(Path('Theory.lean').read_text(encoding='utf-8-sig')+'\nopen Repair\nset_option maxRecDepth 10000\nset_option maxHeartbeats 9000000\n')
 for m in range(16,34):
  a=[(s,x) for h,s,x in Z if h==m]
  assert len(a)==len(set(s for s,x in a)) and all(s%2==1 and s<=689 for s,x in a)
  f.write(f'def batch{m} : List (Nat × List Nat) := '+str(a)+'\n')
  f.write(f'''theorem sealed{m} :
    (batch{m}.map Prod.fst).Nodup ∧ batch{m}.length = {len(a)} ∧
    ∀ e ∈ batch{m}, ¬ ∃ s, parity s 1 = true ∧ ∀ x ∈ e.2, parity s x = false := by
  have check : batch{m}.all (fun e => decide (total e.2 = 1)) = true := by decide +kernel
  refine ⟨by decide +kernel, by decide +kernel, ?_⟩
  intro e he sol
  obtain ⟨s,rhs,sat⟩ := sol
  exact obstruction e.2 (of_decide_eq_true (List.all_eq_true.mp check e he)) s rhs sat
''')
 f.write('#print axioms sealed33\n')
print(len(Z),'obstructions')
