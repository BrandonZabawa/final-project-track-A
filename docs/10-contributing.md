# 10. Contributing: how to add to the project

## 10.1 The rules (break these and the submission fails)

1. **Every test must pass on the clean core.** Gradescope runs the clean core first; if any test
   fails there, the whole submission fails its baseline. A test that *measures* a problem logs it
   instead of asserting (see `test_outside_the_table_subcodes`).
2. **Stay under 90 s on eustis** for the full run (it's about 38 s now; the hard limit is 180 s).
3. **Never edit** the `.sv` files, `SPEC.md`, `mutants_released.yaml` or anything in `code/lib/`.
   Gradescope uses its own trusted copies anyway.
4. **Test files go directly in `code/capstone/riscv/`** and must be named `test_*.py`. A test inside
   a subfolder doesn't run. Helpers can go in `env/`.
5. **Add new test files to the Makefile's `MODULE =` line** (comma-separated, no `.py`), or `make`
   won't run them. Gradescope finds them by name either way.
6. **Run a clean `make` last** before committing or zipping (the mutation harness overwrites `coverage.yml`).
7. **Record who did what** in `CONTRIBUTIONS.md`, including any AI help, accurately.

## 10.2 Add a directed test, step by step

**Step 1: answer five questions on paper.**

| Question | Example (gap A in TEAMMATE_TASK.md) |
|---|---|
| 1. Which feature (F1–F16)? | F11, beq |
| 2. The fewest instructions that exercise it? | a few `BEQ`s, each followed by an `ADDI` that only runs if the branch is not taken |
| 3. Starting values that make a bug **visible**? (zeros hide bugs) | registers that agree in their low 16 bits and differ in their high bits |
| 4. How many instructions run (not counting HALT)? | count them through the program, following every jump |
| 5. What doesn't `check()` already compare? | nothing extra here; for x0 or reset you'd add an assert |

**Step 2: write it,** copying the shape of an existing test:
```python
@cocotb.test()
async def test_my_feature(dut):
    """F?: one line on what this proves."""
    env = CoreEnv(dut)
    env.watch = sample                          # optional: feed coverage
    await env.load([ ... , HALT],               # draw the addresses as comments: 0x00, 0x04, ...
                   regs=[0, ...])               # x1, x2, ... starting values
    await env.run(N, "my_feature")              # N from question 4
    assert env.halted, "did not reach the halt"
    # extra asserts from question 5
```
Imports: `from models.rv32i_model import ...` (whatever helpers you use), `from env.core_env import
HALT, CoreEnv`, `from env.coverage import sample`. If you read a signal right after `load()`, first
`await Timer(1, "ns")` (`from cocotb.triggers import Timer`).

**Step 3: run it alone, then everything:**
```bash
make -s -C capstone/riscv SIM=icarus TESTCASE=test_my_feature
make -s -C capstone/riscv SIM=icarus
```

## 10.3 Prove the test catches something: add a bug

A test that passes on the clean core proves nothing until a bug makes it fail. Add a matching
entry to `mutants_mine.yaml`:
```yaml
  - id: short_name
    desc: "F?: what the bug does"
    find: "an exact line copied from rv32i_core.sv"
    replace: "the same line, broken"
```
- `find` must match **exactly once** (spaces included). If a line appears twice, include the
  following lines too, with `\n` between them (see the `default:` entries in TEAMMATE_TASK.md).
- Run the pool and check that your bug says `[found]`, and that the released pool still says 8/8.

## 10.4 Git workflow

```mermaid
flowchart LR
    A["git pull<br/>(on your branch)"] --> B[write / edit]
    B --> C["make<br/>all pass?"]
    C -- no --> B
    C -- yes --> D["mutation pools<br/>bug found?"]
    D --> E["clean make<br/>(last)"]
    E --> F["git add -A<br/>git commit<br/>git push"]
    F --> G["tell Brandon:<br/>he merges into trackA-RISCV-v2"]
```

If you hit a merge conflict, stop before `git add -A`, run `git status`, and ask; see
[08-running-it.md](08-running-it.md) §8.4.

## 10.5 After you add something, update the write-ups

| You added... | Update |
|---|---|
| a test | `vplan.md` §4 (test matrix row), `README.md` file table, `CONTRIBUTIONS.md` |
| a bug | `FINDINGS.md` score row (ours x/y), `mutants_mine.yaml` comment |
| coverage bins | `vplan.md` §3, `closure.md` §1 and §3 (defend any ignored bin) |
| a new Gradescope result | `FINDINGS.md` hidden row, `REPORT.md` dashboard, then rebuild `REPORT.pdf` |
