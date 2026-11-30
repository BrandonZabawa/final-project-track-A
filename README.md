# final-project-track-A

**New here? Start with [`docs/README.md`](docs/README.md)**: the full project explained, with diagrams.

V&V final project, Track A (RV32I core). Branch `trackA-RISCV-v1` holds the starting code.

## Layout (matches the course guide; run everything from `code/`)

```
code/
  lib/                  course lib: models/rv32i_model.py (the ISS), craft_mutate/ (the harness)
  capstone/riscv/       <- the track folder (the one you zip for Gradescope)
    Makefile            MODULE = test_smoke,test_final  (the one edited line)
    test_smoke.py       shipped smoke test, unchanged
    test_final.py       the tests printed in the guide (sections 3, 4, 5, 8)
    env/                core_env.py, stimulus.py, coverage.py, from the guide
    probe.py            the guide's ISS-only stimulus probe (+ TODO counters)
    test_yours.py       Brandon's tests (stubs 4 and 5 stay skipped: test_claude.py covers them)
    test_claude.py      partner's half, written by Claude (memory wrap, imm corners, security sweep)
    mutants_mine.yaml   14 bugs, one per feature (written by Claude), each tagged with the test meant to catch it
    lint_waivers.vlt    the guide's two waivers; two warnings left for you to explain
```

The env/test/probe files were typed in from the guide PDF. Compare them with the
official `final-guide-track-a-files.zip` from Webcourses and keep that version if they differ.
The test_yours.py stubs, the TODO comments, and the scaffold files were written with AI
help (comments and setup only); the test bodies and every "Yours" item are still open, and so are all the .md deliverables and REPORT.pdf.

## Run on eustis

```bash
source /opt/course/cocotb-env/bin/activate
cd code
export PYTHONPATH="$PWD/lib"
make -s -C capstone/riscv SIM=icarus
python -m craft_mutate.mutate --tb capstone/riscv --sim icarus \
    --pool capstone/riscv/mutants_released.yaml --dut-dir capstone/riscv
```

## CI

`.github/workflows/track-a.yml` runs the suite, the released pool and lint on every push.
Measured here (Icarus 12.0, cocotb 1.9.2): 5/5 tests pass, released pool 8/8, 4 lint warnings.

## AI assistance log (copy into CONTRIBUTIONS.md)

Claude (AI) did the following; everything else is ours.
- Repo, CI workflow, `lib/` placement, and run instructions.
- Transcribed the guide's starter files (`env/`, `test_final.py`, `probe.py`) from the PDF.
- Scaffolding and TODO comments in `test_yours.py`, `probe.py`, `env/coverage.py`; `lint_waivers.vlt` (guide's two waivers).
- Corrected `test_jal_backward` from our attempt, as a worked example.
- Wrote `mutants_mine.yaml` (14 bugs) and verified each `find` string.
- Extended `CoreEnv.check()` in `env/core_env.py` to compare pc and data memory, not only registers.
- Wrote `STUB_GUIDE.md` (concepts and pseudocode).
- Partner's portion, written by Claude under the team split: `test_claude.py` (test_memory_wrap,
  test_immediate_corners, test_outside_the_table_subcodes), the new coverpoints/crosses in
  `env/coverage.py` (imm bands, memory wrap, beq register cross, one defended ignore bin), and the
  corner counters in `probe.py`.
- Drafted every write-up from our measured runs (team edits them): `vplan.md`, `closure.md`,
  `FINDINGS.md`, `strategies.md`, the track `README.md`, `CONTRIBUTIONS.md`, `REPORT.md`/`REPORT.pdf`;
  `plot_curve.py` and `closure_curve.svg`; the `mem_read` lint waiver.
- test_yours.py: our attempts at test_jal_backward, test_x0_hardwired and test_reset_pc,
  corrected by Claude; test_store_is_checked written by Claude.
- Our own work: those attempts, every eustis run, and review and editing of every write-up.
