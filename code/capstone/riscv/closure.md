# Coverage closure — RV32I core (Track A) · Brandon Zabawa & Leo

Drafted by Claude (AI) from our measured runs; edited by the team. See CONTRIBUTIONS.md.

> Coverage is a measure of what you *looked at*, never of what is *correct*.
> A closed model with a weak checker reports 100% and proves nothing. This file
> is the argument that your number means something — and the honest list of
> what it still cannot mean.

## 1. The number

| | |
|---|---|
| Coverpoints closed | 9 / 9 |
| Crosses closed | 5 / 5: `rv.kind_x_dest` 20/20, `rv.beq_taken_x_dir` 4/4, `rv.imm_kind_x_band` 20/20, `rv.mem_op_x_wrap` 4/4, `rv.beq_taken_x_regs` 3/3 |
| Target declared in my vplan | 100% (84 bins; 5 ignored bins defended in section 3) |
| Reached | **100% (84 / 84 bins)**, `coverage.yml` |
| Reached by constrained-random alone | 81% (seed 0xC0FFEE, 30 programs, 1652 instructions); 71/84 bins at the end of `test_loop_backward` |
| Vectors to closure | 1652 random instructions + 4 directed programs (`test_loop_backward` 6, `test_jal_backward` 3, `test_memory_wrap` 7, `test_immediate_corners` 15 instructions) |
| Vectors soaked past closure | `rv.kind_x_dest` closed at 325 instructions (program 6); the random test runs to 1652, about 5× past it |

**How the report was produced:**

```bash
cd code && export PYTHONPATH="$PWD/lib"
make -s -C capstone/riscv SIM=icarus        # report printed by test_loop_backward and by
                                            # test_outside_the_table_subcodes (last test),
                                            # which exports capstone/riscv/coverage.yml
cd capstone/riscv && python plot_curve.py   # curve.csv -> closure_curve.svg
```

## 2. The convergence argument

![Coverage convergence per cross, constrained-random test only](closure_curve.svg)

**Shape of the curve:** `rv.kind_x_dest` climbs fast: 55% after the first program, 100% by
program 6 (325 instructions), because 63 random instructions per program spread over 12 rows and
two destination classes. `rv.mem_op_x_wrap` steps to 75% early and closes at program 15
(825 instructions): the random registers start at 0, 1 or 0xFFFFFFFF, so almost every address
wraps (258 of 270 memory instructions) and an *in-range* `sw` is the rare cell (4 hits). Two
crosses go **flat**: `rv.beq_taken_x_dir` sits at 50% for all 30 programs, and
`rv.imm_kind_x_band` sits at 40–45%. The overall figure stalls at 81% after program 19.

**The last bins to close, and what it took:**

| Bin | Why it was rare | What I changed to hit it |
|-----|-----------------|--------------------------|
| `rv.beq_taken_x_dir` (taken, backward), (not taken, backward) | impossible for the stimulus: `shape_c` forces `hop > 0`, so every random branch jumps forward (backward jumps could loop forever) | directed `test_loop_backward` (guide section 5) |
| `rv.imm_kind_x_band` min and max, ×4 rows (8 bins) | the immediate is uniform over 4096 values, so −2048 or 2047 has a 1-in-2048 chance; `probe.py` counted 0 in 1100 instructions | directed `test_immediate_corners`: addi/andi/ori/lw at −2048 and 2047 |
| `rv.imm_kind_x_band` zero, for addi, ori, lw (3 bins) | imm == 0 exactly is 1 in 4096 (hit once, for andi) | the same directed test also uses imm = 0 |
| (backward jal: not a bin) | the model has no jal-direction bin; the plan row F12 asked for it | directed `test_jal_backward` |

**Why I stopped where I stopped:** the flat lines would never move with more of the same stimulus.
`beq` backward is forbidden by a constraint, and the immediate corners are too rare to wait for.
Doubling the programs would buy no new bins and about 13 s of run time, so we closed both from the
plan with directed tests instead. We soak the random test about 5× past the point where its
fastest cross closes, so a corruption that only appears several instructions after its cause
still has time to reach a checked register, pc or memory word: `check()` compares all three after
*every* instruction, not only at the end.

## 3. Bin justification

| Bin | illegal / ignore | The claim | Authority (spec line, or the argument) |
|-----|------------------|-----------|----------------------------------------|
| `rv.kind_x_dest` (sw, x0), (sw, other) | ignore | sw has no destination register | SPEC.md contract table: sw is S-type, which has no rd field |
| `rv.kind_x_dest` (beq, x0), (beq, other) | ignore | beq has no destination register | SPEC.md contract table: beq is B-type, which has no rd field |
| `rv.beq_taken_x_regs` (not taken, rs1 == rs2) | ignore | beq comparing a register with itself is always taken | SPEC.md beq row: `if (rs1 == rs2) pc += sext(imm)`; a value always equals itself |

**Corner bins that are legal and must be covered, not excluded:** `rv.dest` = x0 for every row with
an rd (writes to x0 are legal and must be ignored, F14); immediates at −2048 and 2047 (legal
12-bit values, F6–F9); memory addresses past word 63 and negative addresses (legal, they wrap,
F15); `beq` backward, taken and not taken (legal, F11). None of these is ignored; all are covered.

## 4. What the cross is aimed at

A cross earns its place only if the interaction is where a bug would hide.

**The bug `rv.imm_kind_x_band` is aimed at:** a sign-extension or immediate-routing error that
shows on one row only, for example a zero-extended I-type immediate (`imm_i_zero_extended` in
`mutants_mine.yaml`), which is wrong only when the immediate is negative.

**A bug it would *not* see, even fully closed:** a wrong *result* for a value inside a covered bin.
The bin `(addi, neg)` fills on the first negative addi; if the adder were wrong for one specific
pair of operands, the bin would read 100% and only the scoreboard could notice. Likewise
`rv.beq_taken_x_dir` closes on one backward branch of −4; a bug in a high offset bit (as with
`beq_offset_bit11_lost`) needs pc to be compared, not more bins.

## 5. Coverage vs. correctness — the blind spots

My model is closed and my suite is green. That still establishes nothing about:

1. **Operand values.** No bin looks at rs1/rs2 values beyond "same register or two". Carries,
   overflow at 0x7FFFFFFF, and all-ones operands are reached only by chance (the random registers
   start at 0, 1 or 0xFFFFFFFF), and no bin says whether they were.
2. **Instruction sequences.** Every bin is about one instruction. A hazard-style bug, such as a load
   followed by a dependent instruction, or two stores to the same word, ticks no bin. `probe.py`
   counted only 2 loads of a word an earlier store wrote, in 1100 instructions.
3. **Words outside the contract.** The model returns early for any word `kind_of()` does not know,
   so the 1000 of 1045 table-opcode subcode words that **do** change state (`test_outside_the_table_subcodes`)
   are invisible to coverage. The security finding came from a sweep, not from a bin.
4. **Reset and the register file's power-on state.** Coverage samples only instructions; nothing
   samples reset, and every program starts with all registers loaded by the back door.

**Transients in particular:** the core is single-cycle, and `check()` compares registers, pc and
all of memory at the falling edge after every instruction. A one-instruction glitch in
architectural state is therefore caught when it happens, even if a later instruction would have
overwritten it. A glitch *inside* a cycle (a combinational spike between edges) is invisible to
both coverage and the scoreboard; only an assertion on every clock, or a waveform, would see it.

## 6. Correlation with mutation

Cross-reference `FINDINGS.md`. Measured on `mutants_mine.yaml` (14 bugs).

| | found / total |
|---|---|
| Before closing holes (guide suite, scoreboard widened to pc and memory) | 12 / 14 |
| After closing holes (+ `test_jal_backward`, `test_immediate_corners`, `test_memory_wrap`) | 13 / 14 |
| After the x0 check (+ `test_x0_hardwired`) | 14 / 14 |

**Did closing holes raise the score?**

- **Yes, for one hole:** the backward-jal stimulus found `jal_backward_wrong`, a **reachability**
  gap: no earlier program jumped backward with jal.
- **No, for the immediate hole:** closing `rv.imm_kind_x_band` (9/20 to 20/20) found nothing new.
  The one immediate bug in our pool, `imm_i_zero_extended`, was already found by random negative
  immediates. Closing that hole removed a stimulus gap, but our pool had no bug inside it, so the
  score could not show it.
- **The remaining survivor, `x0_writable`, is a bug the coverage model cannot see.** The bin
  `rv.dest = x0` filled with 173 hits, so stimulus reached it, but no check compared x0: an
  **observability** gap, closed by `test_x0_hardwired` (14/14), not by coverage.
