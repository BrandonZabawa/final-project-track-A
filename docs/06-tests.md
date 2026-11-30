# 6. The 12 tests

They run in this order (the order of the Makefile's `MODULE` line, then file order). Feature IDs
(F1–F16) are the rows of `vplan.md`.

| # | Test | File | Features | Kind | What it does | Catches (examples) |
|---|------|------|----------|------|--------------|--------------------|
| 1 | `test_smoke` | test_smoke.py | F1–F12 | directed | runs `program.hex` (every opcode once), compares the final state with the model | all 8 released bugs on its own |
| 2 | `test_first_program` | test_final.py | F1, F6, F9, F10 | directed | 4 instructions: proves the environment works | |
| 3 | `test_random_programs` | test_final.py | F1–F12 | **random** | 30 random programs (seed 0xC0FFEE), 1652 instructions, every one checked; writes `curve.csv` | most ALU, immediate and store bugs |
| 4 | `test_loop_backward` | test_final.py | F11 | directed | a beq loop that jumps **backward**, taken then not taken; prints coverage | `beq_offset_bit11_lost` (with the pc check) |
| 5 | `test_outside_the_table` | test_final.py | F13 | directed sweep | one random word for each of the 122 unused opcodes: must change nothing but pc + 4 | `nop_writes_register` |
| 6 | `test_jal_backward` | test_yours.py | F12 | directed | jal forward, then jal **backward** with a link register; pc checked each step | `jal_backward_wrong` |
| 7 | `test_x0_hardwired` | test_yours.py | F14 | directed | every instruction with an rd writes x0 (with non-zero inputs); reads x0 by the back door after each | `x0_writable` |
| 8 | `test_reset_pc` | test_yours.py | F16 | directed | runs, resets with a second `load()`, checks pc == 0 before anything runs | `reset_pc_4` |
| 9 | `test_store_is_checked` | test_yours.py | F10 | directed | 4 stores, no loads; memory must hold the values | `store_writes_rs1`, `store_never_writes`, `store_offset_wrong` |
| 10 | `test_memory_wrap` | test_claude.py | F15 | directed | stores through 0x100 and −4 must land in words 0 and 63 | (no pool bug: the memories are never mutated) |
| 11 | `test_immediate_corners` | test_claude.py | F6–F10 | directed | addi/andi/ori/lw/sw at immediates −2048, 0, 2047 | closes the immediate-corner coverage gap |
| 12 | `test_outside_the_table_subcodes` | test_claude.py | F13 | **measurement** | 1045 real-opcode words with unlisted funct3/funct7; logs how many change state (1000) and how many disagree with the model (58); exports `coverage.yml` | measures, does not fail (see 05 §5.5) |

## Why each directed test exists

Random programs are good at volume and bad at corners. Every directed test above fills a hole the
random test can't reach, or checks something the scoreboard can't see:

| Hole | Why random misses it | Test that fills it |
|---|---|---|
| backward branches and jumps | `shape_c` only allows forward hops | 4, 6 |
| writes to x0 | they happen, but `check()` skips x0 | 7 |
| reset | random tests never reset mid-run | 8 |
| stores nobody reads back | random programs rarely load a stored word (2 in 1100) | 9 (and the memory compare in `check()`) |
| addresses past word 63 vs. in range | random values make almost every address wrap | 10 |
| immediates at −2048 / 2047 / 0 | 1-in-2048 chance each | 11 |
| words outside the contract | random only generates contract instructions | 5, 12 |

## Timing

Full run: about **38 s on eustis** (24.5 s on Gradescope's machine). The limit is 180 s, and the
course asks us to stay under 90 s. Almost all the time is `test_random_programs` (~27 s) and the
subcode sweep (~7 s).
