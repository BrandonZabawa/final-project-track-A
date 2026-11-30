# 7. Coverage and mutation results

## 7.1 Coverage

**Final: 84 / 84 bins (100%)**, in `coverage.yml`. The random test alone reaches 71/84; the
directed tests close the rest.

![Coverage convergence per cross](../code/capstone/riscv/closure_curve.svg)

How to read the chart: one panel per cross, x = instructions checked, y = % of that cross's bins
hit. Two panels go **flat**:
- `rv.beq_taken_x_dir` stays at 50%: random programs never jump backward. Closed by `test_loop_backward`.
- `rv.imm_kind_x_band` stays at 40–45%: random immediates almost never hit −2048, 2047 or 0. Closed
  by `test_immediate_corners`.

`probe.py` confirms the immediate gap without a simulator: 0 immediates at either end of the range
in 1100 random instructions. Regenerate the chart with `python plot_curve.py` after `make`.

**What coverage can't tell you** (see `closure.md` §5): operand values, instruction sequences,
words outside the contract, and reset. A full bin means something *ran*, not that a wrong result
would be noticed.

## 7.2 Mutation scores

| Pool | Found | How to run |
|---|---|---|
| released | **8 / 8** | `--pool capstone/riscv/mutants_released.yaml` |
| ours | **14 / 14** | `--pool capstone/riscv/mutants_mine.yaml` |
| hidden | **17 / 20** (standard 8/8, hard 7/8, very hard 2/4) | Gradescope only |

Full command (from `code/`, with `PYTHONPATH="$PWD/lib"`):
```bash
python -m craft_mutate.mutate --tb capstone/riscv --sim icarus \
    --pool capstone/riscv/mutants_mine.yaml --dut-dir capstone/riscv
```

## 7.3 Our 14 bugs (`mutants_mine.yaml`)

Each bug is a one-line text change to `rv32i_core.sv`: `find` must match the file **exactly once**,
including spaces.

| Bug | Feature | What it breaks | Caught by |
|---|---|---|---|
| `sub_becomes_add` | F2 | sub adds | random |
| `sub_decode_wrong_bit` | F2 | decodes sub from the wrong funct7 bit | random |
| `imm_i_zero_extended` | F6–F9 | negative immediates become positive | random |
| `andi_becomes_or` | F7 | andi computes OR | random |
| `ori_becomes_xor` | F8 | ori computes XOR | random |
| `load_also_stores` | F9 | lw also writes memory | memory compare |
| `store_writes_rs1` | F10 | sw stores the wrong register | store test, random |
| `store_never_writes` | F10 | sw does nothing | store test, random |
| `store_offset_wrong` | F10 | sw's offset uses the wrong bits | store test, random |
| `beq_offset_bit11_lost` | F11 | beq offset loses bit 11 | backward loop + pc compare |
| `jal_backward_wrong` | F12 | backward jal uses the wrong immediate | `test_jal_backward` |
| `nop_writes_register` | F13 | unsupported words write a register | `test_outside_the_table` |
| `x0_writable` | F14 | x0 can be written | `test_x0_hardwired` |
| `reset_pc_4` | F16 | reset sets pc to 4 | `test_reset_pc` (and every test) |

## 7.4 How the score grew, and what it taught us

| Change | Our pool |
|---|---|
| guide's suite, scoreboard compares registers only | 11 / 14 |
| `check()` also compares pc and memory | 12 / 14 (`beq_offset_bit11_lost`: an **observability** gap) |
| `test_jal_backward` | 13 / 14 (`jal_backward_wrong`: a **reachability** gap) |
| `test_x0_hardwired` | 14 / 14 (`x0_writable`: observability) |

The lesson for this design: both memories ignore the low 2 address bits and wrap mod 64, so many
*wrong* addresses land on the *right* word. Checking registers alone misses those bugs; checking pc
and memory catches them.

## 7.5 The 3 hidden bugs we miss

Gradescope names them only when grades are released. With probe bugs (written to test our
guesses, not in the repo) we confirmed two real gaps where they likely hide:
1. **beq comparing only some bits** (e.g. bits 15:0) survives: our random values (0, 1, 0xFFFFFFFF)
   never agree in some bits while differing in others.
2. **Changed decoding of unlisted instructions** survives: the subcode sweep logs, but never fails.

Two other guesses were tested and are **not** gaps: high immediate bits of beq/jal, and ALU bit
slices. Closing the two real gaps is the open task in `../TEAMMATE_TASK.md`.
