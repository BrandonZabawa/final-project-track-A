---
title: "Sign-off report — RV32I core (Track A)"
subtitle: "[team name] · [your name], [teammate name] · EEE 4701/5703 Final Project · [date]"
---

*Drafted by Claude (AI) from our measured runs; edited by the team (CONTRIBUTIONS.md).*

## Verdict: **NO-GO** [team: confirm, or argue GO with waivers]

The core implements the 12-instruction contract correctly under everything we ran: every test
passes, the released pool is 8/8, the hidden pool is 17/20, our own pool is 14/14, and coverage is 84/84 bins.
But it **fails the track's security requirement**. SPEC.md says every word outside the contract
is a no-op; on the shipped core, **1000 of 1045** words that use a contract opcode with an
unlisted funct3/funct7 change architectural state, and for **58** of them the core and the
reference ISS disagree. A GO with waivers would need a written guarantee that no program ever
contains such a word. Nothing in the spec gives one.

## Dashboard

| Row | Result | Source |
|---|---|---|
| Verdict | NO-GO (security requirement F13 fails) | this report |
| Lint | 4 warnings: 3 waived with reasons (imem/dmem unused address bits by the memory map; `mem_read` unused because memory reads every cycle), **1 open**: `funct7`[6,4:0] unused, which is the root cause of the security finding | `lint.log`, `lint_waivers.vlt` |
| Coverage | 84/84 bins (100%); 5 crosses closed: `kind_x_dest` 20/20 by 325 instr.; `beq_taken_x_dir` 4/4 and `imm_kind_x_band` 20/20 only with directed tests; `mem_op_x_wrap` 4/4 by 825 instr.; `beq_taken_x_regs` 3/3. Random alone: 81% | `coverage.yml`, `closure.md` |
| Released pool | 8/8 (100%), seed 0xC0FFEE | harness |
| Hidden pool | **17/20 (85%)**; standard 8/8 · hard 7/8 · very hard 2/4; detection speed 62.6/100; clean run 24.5 s on the grader | Gradescope results page |
| Our pool | 14/14 (`mutants_mine.yaml`); the last survivor, `x0_writable` (observability), fell to `test_x0_hardwired` | `FINDINGS.md` |
| Strategy one | reference model on regs + pc + memory after every instruction: 11/14 → 12/14 with no new stimulus (`beq_offset_bit11_lost`) | `strategies.md` |
| Strategy two | coverage holes → directed tests: 71/84 → 84/84 bins; backward jal took our pool 12/14 → 13/14 (`jal_backward_wrong`) | `strategies.md` |
| Security verdict | **Yes**, encodings outside the contract change state: 0/122 unused opcodes do, but 1000/1045 table-opcode subcodes do (58 disagree with the ISS). Evidence is one random sample per opcode/funct3 outside 0x33 and a full funct3×funct7 sweep of 0x33 | `test_outside_the_table_subcodes` |
| Run time | clean suite 38 s on eustis (limit 180 s; target under 90 s) | eustis run log |

## Security question: can any encoding outside the contract change state?

**Experiment.** `test_outside_the_table` (guide) runs one random word for each of the 122 opcodes
no table row uses and compares state before and after: **0 of 122** change anything but pc + 4.
That covers only half of "outside the table". A word can carry a contract opcode with a funct3 or
funct7 the table does not list. `test_outside_the_table_subcodes` builds every such word for
opcode 0x33 (all 8 funct3 × 128 funct7, minus the 5 listed rows) and one random word for each
unlisted funct3 of 0x13, 0x03, 0x23 and 0x63, 1045 words in all. It runs each with random
registers and memory, and compares the core's state with the no-op rule and with the ISS.

**Result.** 1000 of 1045 change state (by opcode: 0x33 982, 0x13 5, 0x03 6, 0x23 7, 0x63 0). The
decoder (`rv32i_core.sv` lines 90–138) matches on opcode and funct3 only and sends every unlisted
funct3 to its `default` (an add or an addi). Load and store ignore funct3 entirely. For R-type it
reads only `funct7[5]`, which is exactly the bit the lint warning says is the only one used. The
ISS does the same, except that it requires funct7 == 0x20 for sub: for the 58 words with
funct3 = 0 and funct7 bit 5 set but funct7 ≠ 0x20, the core runs **sub** and the ISS runs
**add**. (0x63 shows 0 only because random registers are almost never equal: beq with an unlisted
funct3 is still a beq.)

**Limit.** This is a sample: one word per opcode/funct3 pair outside 0x33, not all 2^25 encodings
each. It shows the claim is false; it does not enumerate every word that breaks it. Our scoreboard
alone would never have shown it, because the ISS shares most of the behavior. The sweep compares
against the spec's no-op rule, which is why it can.

## Residual risk: what a reader should not assume we checked

- **Words the core and ISS treat alike are invisible to the scoreboard.** Only the no-op sweep sees
  them, and it measures rather than fails.
- **Instruction sequences.** Every bin and directed test concerns one instruction. Random programs
  read back a stored word 2 times in 1100 instructions; sequence-dependent bugs are reached by chance.
- **Operand values.** No bin covers carries, overflow or specific operand pairs.
- **The memory map (F15)** is checked against the spec by `test_memory_wrap`, but no pool mutates the
  memories, so the strength of that test is unmeasured.
- **Reset.** Only "pc returns to 0" is checked. Behavior while reset is held, where the core still
  executes the word at pc, and the register file's power-on state (no reset; X on Icarus) are not.
- **Transients inside a cycle** are seen by neither coverage nor the scoreboard, which compare at
  the falling edge after each instruction.
- **The hidden pool** is a sample of 20 bugs. We found 17; the 3 we missed (1 hard, 2 very hard) are
  not yet named. Two probe bugs we wrote show where they likely hide: a beq comparing only bits 15:0
  survives (our random values, which start at 0, 1 or 0xFFFFFFFF, never separate high bits from low),
  and a changed decode of unlisted R-type funct3 survives (our subcode sweep logs but does not fail). 17/20 is evidence about those 20 bugs, not a bound on what else could be wrong.

**What would move this to GO:** decode funct3/funct7 fully and send every unlisted encoding to the
no-op path, then rerun `test_outside_the_table_subcodes` and turn its log into an assertion
(0 of 1045). Or obtain a waiver stating that programs contain only contract encodings.
