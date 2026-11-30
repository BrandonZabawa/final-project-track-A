# Teammate task: raise the hidden pool from 17/20

Current Gradescope result: **17/20** (standard 8/8 · hard 7/8 · very hard 2/4), detection speed 62.6,
clean run 24.5 s on the grader (limit 180 s). The goal is to find 1–3 more bugs by closing two gaps
we have **already confirmed** with probe bugs. The probe bugs below survive the current suite, so a
test that catches them is a real improvement.

The analysis below (which gaps exist, the probe bugs, the pointers) was prepared with AI help
(Claude). **The tests are yours to write**, and CONTRIBUTIONS.md will record them under your name.

## Setup (once)

```bash
cd ~/final-project-track-A && git pull && git checkout -b leo-tests
cd code && export PYTHONPATH="$PWD/lib"     # after: source /opt/course/cocotb-env/bin/activate
```
Put your tests in a new file `code/capstone/riscv/test_extra.py`, and add `,test_extra` to the end
of the `MODULE = ...` line in `code/capstone/riscv/Makefile`.

Read first: `STUB_GUIDE.md` Part 0 (how every test is built), then `test_claude.py` (two tests
you will copy from).

---

## Gap A: beq on values that agree only in some bits

**What's wrong:** random registers start at 0, 1 or 0xFFFFFFFF, so two operands never agree in
their low 16 bits while differing in their high bits. A comparator that checks only some bits
survives everything we have.

**Probe bug that survives today** (add it to `mutants_mine.yaml` under `mutants:`):
```yaml
  - id: beq_low_half_only
    desc: "F11: beq compares only bits 15:0"
    find: "beq_taken = branch & (rs1_val == rs2_val);"
    replace: "beq_taken = branch & (rs1_val[15:0] == rs2_val[15:0]);"
```

**Your test, `test_beq_partial_bits`:** a directed program of a few `BEQ`s whose operands are equal
in some bits and different in others. Each branch should be **not taken** on the real core.
- Give the registers values like `0x00010005` and `0x00020005` (same low half, different high half),
  and `0x12340000` and `0x12350000`, and `0x80000000` and `0x00000000` (differ in bit 31 only).
- After each `BEQ`, put an `ADDI` that only runs if the branch was not taken, so a wrong branch
  shows up in a register. `check()` also compares pc after every instruction, so a wrong branch
  fails immediately.
- End with `HALT` and assert `env.halted`.
- Copy the shape of `test_immediate_corners` in `test_claude.py`: one program, `regs=[...]`
  in `env.load`, then `env.run(n)`.
- Optional: also do the case where they're equal in the high half and different in the low half.

**Done when:** it passes on the clean core and `beq_low_half_only` shows `[found]`.

---

## Gap B: the subcode sweep logs, but never fails

**What's wrong:** `test_outside_the_table_subcodes` (in `test_claude.py`) measures how many
unlisted encodings change state, but it never asserts, because the shipped core genuinely differs
from the ISS on 58 words. So a bug that changes how the core decodes *other* unlisted words
survives.

**Probe bugs that survive today** (add both to `mutants_mine.yaml`):
```yaml
  - id: rtype_default_sub
    desc: "F13: unlisted R-type funct3 runs as sub instead of add"
    find: "default: alu_ctrl = ALU_ADD;\n                endcase\n            end\n            OP_ITYPE"
    replace: "default: alu_ctrl = ALU_SUB;\n                endcase\n            end\n            OP_ITYPE"
  - id: itype_default_or
    desc: "F13: unlisted I-type funct3 runs as or instead of add"
    find: "default: alu_ctrl = ALU_ADD;\n                endcase\n            end\n            OP_LOAD"
    replace: "default: alu_ctrl = ALU_OR;\n                endcase\n            end\n            OP_LOAD"
```
(The `\n` inside the quotes matters: `default: alu_ctrl = ALU_ADD;` appears twice in the core, so
the extra lines make each `find` match exactly once.)

**Your change:** make the sweep fail on any core/ISS disagreement **except** the one known class
where the shipped core intentionally differs:
- the known class is: opcode `0x33`, funct3 `0`, funct7 bit 5 set, and funct7 not equal to `0x20`
  (the core runs sub, the ISS runs add);
- write a small helper `known_divergence(word)` that returns True for exactly that class;
- in the loop, build a second list of disagreements that are **not** known divergences;
- after the loop, `assert not unexpected, f"...{unexpected[:4]}"`;
- keep the existing log lines (the report cites them).

You can either edit `test_outside_the_table_subcodes` in place or copy it into `test_extra.py` as
`test_subcodes_match_iss`. Copying is cleaner, but it adds about 7 s on eustis; editing in place
adds nothing.

**Done when:** it passes on the clean core, and `rtype_default_sub` and `itype_default_or` show
`[found]`.

---

## Checking your work (every time)

```bash
make -s -C capstone/riscv SIM=icarus TESTCASE=test_beq_partial_bits           # one test
make -s -C capstone/riscv SIM=icarus                                          # everything must pass
python -m craft_mutate.mutate --tb capstone/riscv --sim icarus \
    --pool capstone/riscv/mutants_mine.yaml --dut-dir capstone/riscv          # expect 17/17
python -m craft_mutate.mutate --tb capstone/riscv --sim icarus \
    --pool capstone/riscv/mutants_released.yaml --dut-dir capstone/riscv      # must stay 8/8
make -s -C capstone/riscv SIM=icarus                                          # run LAST: restores a clean coverage.yml
```
Then zip and upload to Gradescope and see whether the hidden count went up.

**Rules:** every test must pass on the clean core (a failing test fails the whole Gradescope
baseline); keep the full run under 90 s on eustis (it's about 38 s now); never edit the `.sv` files.

## When you're done
Push your branch (`git push -u origin leo-tests`) and tell Brandon. He will merge it, and
FINDINGS.md, REPORT and CONTRIBUTIONS.md will be updated with your new numbers under your name.
