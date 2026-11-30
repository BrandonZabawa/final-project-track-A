# FINDINGS — Final project, Track A (RV32I core) · Brandon Zabawa & Leo

Drafted by Claude (AI) from our measured runs; edited by the team. See CONTRIBUTIONS.md.

> The number is the start of the argument, not the end of it. This file is
> where you say what the number means and what it does not cover.

## Score

| Pool | found | total | % |
|------|------:|------:|--:|
| released (practice) | 8 | 8 | 100 |
| hidden (reported at grading) | 17 | 20 | 85.0 (standard 8/8 · hard 7/8 · very hard 2/4; detection speed 62.6/100) |
| ours (`mutants_mine.yaml`) | 14 | 14 | 100 |

**Command run** (from `code/`, `PYTHONPATH="$PWD/lib"`, default seed 0xC0FFEE):

```bash
python -m craft_mutate.mutate --tb capstone/riscv --sim icarus \
    --pool capstone/riscv/mutants_released.yaml --dut-dir capstone/riscv
python -m craft_mutate.mutate --tb capstone/riscv --sim icarus \
    --pool capstone/riscv/mutants_mine.yaml --dut-dir capstone/riscv
```
```text
==== found/total = 8/8  =  100.0%  (threshold 90%) ====
==== found/total = 14/14  =  100.0%  (threshold 90%) ====
```

## Survivors

**Released pool: no survivors** (8/8 with the final suite and with every earlier version).

| Mutant | What it changes | Reachable by my stimulus? | Observable by my checks? | Why it survived |
|--------|-----------------|---------------------------|--------------------------|-----------------|
| (none) | | | | |

**Hidden pool: 3 of 20 not found** (1 hard, 2 very hard). Gradescope publishes per-mutant rows
only when grades are released, so we cannot name them yet. Our hypotheses for where they hide
are residual risks 1, 2 and 5 below.

### Our own pool: bugs that survived an earlier version of the suite

All 14 of our bugs are found by the final suite. This table records each one that survived an
earlier version, and how the gap was classed.

| Mutant | What it changes | Reachable by my stimulus? | Observable by my checks? | Why it survived |
|--------|-----------------|---------------------------|--------------------------|-----------------|
| `x0_writable` (ours; found by change 4) | removes the `rd != 0` guard, so writes to x0 land in `regs[0]` | **yes**: `rv.dest = x0` has 173 hits | **no**: `check()` compares x1–x31, and reads of x0 go through the `rs1 == 0 ? 0` mux, so the stored value never shows | **observability.** `test_x0_hardwired` now reads `regs[0]` by the back door after every rd = 0 write |
| `beq_offset_bit11_lost` (ours; found by change 1) | drops bit 11 of the branch offset | **yes**: `test_loop_backward`'s `beq −4` sets bit 11 | **no**, until pc was compared: the wrong target 0xFFFFF804 wraps to the same word as 0x04, so every register matched | **observability** |
| `jal_backward_wrong` (ours; found by change 2) | uses the I-type immediate for a jal with a negative offset | **no**: random programs only jump forward (`shape_c`: `hop > 0`) | yes, once reached (with the pc compare) | **reachability** |

**Reachability or observability?** Two of three survivors were reached but not seen. In this
design, memory ignores address bits [1:0] and wraps both memories mod 64, so many wrong
addresses alias the right word. A check on registers alone misses them; checking pc and memory
catches them.

## What I changed, and what it bought

| Change | Score before | Score after | Which survivors it caught |
|--------|-------------:|------------:|---------------------------|
| 1. `CoreEnv.check()` compares pc and all 64 data-memory words, not only registers | 11/14 | 12/14 | `beq_offset_bit11_lost` |
| 2. `test_jal_backward`: a directed backward jal, with pc checked each step | 12/14 | 13/14 | `jal_backward_wrong` |
| 3. `test_immediate_corners`, `test_memory_wrap` (coverage holes closed) | 13/14 | 13/14 | none: no bug in our pool sat in those holes (closure.md section 6) |
| 4. `test_x0_hardwired` | 13/14 | 14/14 | `x0_writable` |

Released pool: 8/8 before and after every change.

## Residual risk

What this suite still cannot catch, stated plainly.

1. **Words outside the contract that the core and the ISS treat the same way.** A table opcode with
   an unlisted funct3, or an R-type word with a funct7 other than 0 or 0x20, runs as an ordinary
   instruction on both, so the scoreboard is silent. Only the no-op sweep sees it: 1000 of 1045
   such words change state on the shipped core, and 58 disagree with the ISS. Our suite *measures*
   this; it cannot *pass or fail* on it without failing the clean baseline.
2. **Bugs that need a sequence.** Every directed test checks one feature, and random programs rarely
   read back a word they stored (2 times in 1100 instructions). A bug that needs a particular pair
   of instructions in a row, such as forwarding-style or store-then-load-the-same-word bugs, is
   reached only by chance.
3. **Faults in the harness memories.** The index arithmetic (F15) lives in `rv32i_dmem.sv` and
   `rv32i_imem.sv`, which no pool mutates. `test_memory_wrap` checks it against the spec, but no
   bug measures that test.
4. **Reset and power-on state.** We test only that pc returns to 0. Behavior while reset is held,
   and the register file's undefined power-on contents, are not verified.

5. **Comparisons on values that differ only in some bits.** Random registers start at 0, 1 or
   0xFFFFFFFF, so two operands almost never agree in their low bits while differing in their high
   bits. We confirmed it with a probe bug: a beq that compares only bits 15:0 survives the whole
   suite. A second probe confirmed residual risk 1: an unlisted R-type funct3 that runs as sub
   instead of add also survives, because the subcode sweep logs changes but does not fail on them.
   (Probes on high immediate bits of beq/jal and on ALU bit slices were found, so those are not gaps.)

**If I had another day:** a bind-attached assertion checker on the decoder (`funct7` legal for each
R-type row, no register write unless the row has an rd). It would turn residual risk 1 from a
logged count into a check that fires on the first illegal decode, on every clock, without
depending on what the ISS does.
