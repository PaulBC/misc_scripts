import StillLifeFinitization

/-!
There are uncountably many seeds (pairs of rows) that force every later row of a still life in Conway's Game of Life for ever.

Written by Claude (Anthropic's AI model), working with Paul Callahan.  It is a short addition to the proof by rbgran,
https://github.com/rbgran/life2d-conjectures (MIT License), which does the hard part: `sigmaPlus_forced_forever` shows that every
member of the crystal family forces every row.  That file calls the family uncountable in its comments but doesn't state it as a theorem.

Here A, B, C are rbgran's three 3 x 3 tiles.  They make the S-Y crystals of the README one folder up.
Rows are added upward, as in rbgran's file.

The idea: build a strip from blocks A A B C and A B B C, choosing freely each time.  Every choice gives a crystal, and row 0 shows
which choices were made.  So for any list of rows there is a crystal whose row 0 is not on it (Cantor's diagonal argument).

Note: S blocks for ever on one side are already enough to force every row up to the last S block.  That is not proved here.
See README.md.
-/

namespace UncountableCrystals
open StillLifeFinitization

/-- blocks of four tiles: A A B C or A B B C, one choice for each -/
def choose (f : Int → Bool) (b : Int) : Tile :=
  if b % 4 = 0 then .A
  else if b % 4 = 1 then (if f (b / 4) then .B else .A)
  else if b % 4 = 2 then .B
  else .C

private theorem c0 (f) (n : Int) : choose f (4*n) = .A := by
  simp [choose, show (4*n) % 4 = 0 by omega]
private theorem c1 (f) (n : Int) : choose f (4*n+1) = if f n then .B else .A := by
  simp [choose, show (4*n+1) % 4 = 1 by omega, show (4*n+1) / 4 = n by omega]
private theorem c2 (f) (n : Int) : choose f (4*n+2) = .B := by
  simp [choose, show (4*n+2) % 4 = 2 by omega]
private theorem c3 (f) (n : Int) : choose f (4*n+3) = .C := by
  simp [choose, show (4*n+3) % 4 = 3 by omega]

/-- every choice gives a self-forcing sequence -/
theorem choose_isSigmaPlus (f : Int → Bool) : isSigmaPlus (choose f) := by
  have ab : ∀ n : Int, ∃ b', 4*n ≤ b' ∧ b' ≤ 4*n+1 ∧ choose f b' = .A ∧ choose f (b'+1) = .B := by
    intro n
    cases h : f n
    · exact ⟨4*n+1, by omega, by omega, by simp [c1, h], by rw [show 4*n+1+1 = 4*n+2 by omega, c2]⟩
    · exact ⟨4*n, by omega, by omega, c0 f n, by simp [c1, h]⟩
  have bc : ∀ n : Int, choose f (4*n+2) = .B ∧ choose f (4*n+2+1) = .C := fun n =>
    ⟨c2 f n, by rw [show 4*n+2+1 = 4*n+3 by omega, c3]⟩
  have ca : ∀ n : Int, choose f (4*n+3) = .C ∧ choose f (4*n+3+1) = .A := fun n =>
    ⟨c3 f n, by rw [show 4*n+3+1 = 4*(n+1) by omega, c0]⟩
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · intro b
    have h : b = 4*(b/4) ∨ b = 4*(b/4)+1 ∨ b = 4*(b/4)+2 ∨ b = 4*(b/4)+3 := by omega
    generalize b/4 = n at h
    rcases h with h | h | h | h <;> subst h
    · rw [c0, c1]; cases f n <;> rfl
    · rw [show 4*n+1+1 = 4*n+2 by omega, c1, c2]; cases f n <;> rfl
    · rw [(bc n).1, (bc n).2]; rfl
    · rw [(ca n).1, (ca n).2]; rfl
  · intro b; obtain ⟨x, _, h2, h3, h4⟩ := ab (b/4 - 1); exact ⟨x, by omega, h3, h4⟩
  · intro b; exact ⟨4*(b/4-1)+2, by omega, bc _⟩
  · intro b; exact ⟨4*(b/4-1)+3, by omega, ca _⟩
  · intro b; obtain ⟨x, h1, _, h3, h4⟩ := ab (b/4 + 1); exact ⟨x, by omega, h3, h4⟩
  · intro b; exact ⟨4*(b/4+1)+2, by omega, bc _⟩
  · intro b; exact ⟨4*(b/4+1)+3, by omega, ca _⟩

/-- the choice can be read off row 0 -/
theorem row0_reads (f : Int → Bool) (n : Int) : tileGrid (choose f) (12*n+3) 0 = f n := by
  unfold tileGrid
  rw [show (12*n+3) / 3 = 4*n+1 by omega, show ((12*n+3) % 3).toNat = 0 by omega, c1]
  cases f n <;> rfl

/-- No list, even an endless one, contains row 0 of every self-forcing strip. -/
theorem sigmaPlus_uncountable (list : Nat → (Int → Bool)) :
    ∃ seq, isSigmaPlus seq ∧ ∀ k : Nat, list k ≠ fun x => tileGrid seq x 0 := by
  let f : Int → Bool := fun n => !(list n.toNat (12*n+3))
  refine ⟨choose f, choose_isSigmaPlus f, fun k h => ?_⟩
  have h1 := congrFun h (12*(k:Int)+3)
  simp only [row0_reads] at h1
  simp only [f, Int.toNat_natCast] at h1
  revert h1; cases list k (12*(k:Int)+3) <;> simp

/-- Uncountably many seeds force every row for ever.  For any list of rows there is a still life whose row 0 is not on the list,
    and anything stable from row 1 up that starts with the same two rows is equal to it in every row. -/
theorem uncountably_many_forced (list : Nat → (Int → Bool)) :
    ∃ seq, (∀ k : Nat, list k ≠ fun x => tileGrid seq x 0) ∧ isStillLife (tileGrid seq) ∧
      ∀ g : Grid, (∀ x, g x 0 = tileGrid seq x 0) → (∀ x, g x 1 = tileGrid seq x 1) → isUpperStillLife g 1 →
        ∀ (n : Nat) (x : Int), g x n = tileGrid seq x n := by
  obtain ⟨seq, h, hl⟩ := sigmaPlus_uncountable list
  exact ⟨seq, hl, tileGrid_isStillLife seq, fun g a b c => sigmaPlus_forced_forever seq h g a b c⟩

#print axioms uncountably_many_forced
end UncountableCrystals
