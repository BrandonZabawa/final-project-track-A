# Strategies: Track A (RV32I core), Brandon Zabawa & Leo

> Two strategies our team used on this design. A strategy is a way to find
> bugs, or a way to show that a kind of bug is not there. Both are part of
> our core, and the work behind both is in this upload.
>
> Drafted by Claude (AI) from our measured runs; edited by the team. See CONTRIBUTIONS.md.

## Strategy 1: A reference model checked after every instruction, on registers, pc, and memory

**What it is, and why here.** After every instruction, the scoreboard compares the core's
architectural state with the instruction-set simulator (`lib/models/rv32i_model.py`). The
plan calls for it on every feature row F1-F16 ("random vs. the ISS"). The guide's scoreboard
compared registers only. We widened it to pc and all 64 data-memory words, because our plan's
risk list names two ways a wrong result can leave every register correct: a wrong jump target
that fetches the same word (memory ignores address bits [1:0] and wraps mod 64), and a wrong
store that no later load reads back.

**What we did.** `env/core_env.py` (`CoreEnv.check()`: registers x1-x31, `pc`, `dmem[0..63]`),
called by `CoreEnv.run()` after every instruction of every test in `test_final.py`,
`test_yours.py` and `test_claude.py`. Measured with `mutants_mine.yaml` (14 bugs, one per feature).

**What it showed.** Widening the check found one more of our own bugs with no new stimulus.
`beq_offset_bit11_lost` drops bit 11 of the branch offset. On `test_loop_backward`'s
`beq -4`, the core jumps to 0xFFFFF804 instead of 0x04, which wraps to the same instruction
word, so every register matched and the bug survived. Comparing pc found it on the first step.

```text
registers only:            ==== found/total = 11/14  =  78.6%  (threshold 90%) ====
                           [SURVIVED] beq_offset_bit11_lost (passed)
                           [SURVIVED] jal_backward_wrong   (passed)
                           [SURVIVED] x0_writable          (passed)
registers + pc + memory:   ==== found/total = 12/14  =  85.7%  (threshold 90%) ====
                           [SURVIVED] jal_backward_wrong   (passed)
                           [SURVIVED] x0_writable          (passed)
released pool, both ways:  ==== found/total = 8/8  =  100.0%  (threshold 90%) ====
```
Cost: the clean suite went from about 9 s to 14 s on our development machine
(eustis: 30 s with the registers-only check, 38 s with the widened check and the new tests), well under the 90 s target.

**What it cannot show.** It only sees bugs that the stimulus makes happen (it caught
`jal_backward_wrong` only after a directed test jumped backward with jal). It is blind
wherever the ISS shares the core's mistake: both treat a table opcode with an unlisted
funct3 as an ordinary instruction instead of a no-op, so the scoreboard stays quiet on
1000 of 1045 such words (see the security verdict). It does not compare x0 (it starts at x1),
which is why `x0_writable` survives it.

## Strategy 2: Coverage holes turned into directed tests

**What it is, and why here.** We measured where the constrained-random stimulus spends its time
(functional coverage, and a probe that runs the stimulus on the ISS with no simulator), found
the plan cells it never reaches, and wrote a short directed program for each. The plan called
for it on F6-F10 (immediates at both ends of their 12-bit range), F11 (beq backward), and
F12 (jal backward), which `shape_c` makes unreachable: random programs only jump forward.

**What we did.** Coverage model in `env/coverage.py` (crosses `rv.kind_x_dest`,
`rv.beq_taken_x_dir`, `rv.imm_kind_x_band`, `rv.mem_op_x_wrap`, `rv.beq_taken_x_regs`);
corner counters in `probe.py`; directed tests `test_loop_backward`, `test_jal_backward`,
`test_immediate_corners`, and `test_memory_wrap`.

**What it showed.** The probe counted zero immediates at either end of the range in 1100 random
instructions, and coverage agreed: `rv.imm_kind_x_band` stopped at 9 of 20 bins. One
15-instruction directed program closed it. Overall coverage went from 71 of 84 bins (random
alone, seed 0xC0FFEE) to 84 of 84. The directed backward jal was the only stimulus that
reached `jal_backward_wrong`, taking our own pool from 12/14 to 13/14.

```text
probe.py:  imm at an end of its range               0     (of 1100 instructions run)
random:    rv : coverage=71, size=84
           rv.imm_kind_x_band : coverage=9, size=20
+ directed rv : coverage=84, size=84
           rv.imm_kind_x_band : coverage=20, size=20
mutants_mine with test_jal_backward:  ==== found/total = 13/14  =  92.9%  (threshold 90%) ====
```

**What it cannot show.** Coverage records what ran, not what was checked: a full bin means
an instruction happened, not that a wrong result would be noticed (strategy 1 is what notices).
100% here is 84 bins that we chose. The model does not look at operand values beyond these
bands, at sequences of instructions, or at reset. A directed test covers the one case it was
written for and nothing near it.

## What each one found that the other could not

The widened scoreboard found `beq_offset_bit11_lost` with no new stimulus (11/14 to 12/14): the
bug already ran in `test_loop_backward`, but nothing compared pc. That is an
**observability** gap, and coverage could not show it, because the backward-beq bin was already full.
Coverage-directed stimulus found `jal_backward_wrong` (12/14 to 13/14): no program had ever
jumped backward with jal. That is a **reachability** gap, and the scoreboard could not show it,
because it never saw the bug happen. `jal_backward_wrong` needed both: the directed program to
make the jump, and the pc compare to notice that the wrong target fetched the same word.
