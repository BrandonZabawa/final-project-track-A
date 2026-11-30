# Track A: RV32I core, Brandon Zabawa & Leo

Drafted by Claude (AI); edited by the team. See CONTRIBUTIONS.md.

## Reproduce our run

On eustis, from the folder that holds `code/`:

```bash
source /opt/course/cocotb-env/bin/activate
cd code && export PYTHONPATH="$PWD/lib"
make -s -C capstone/riscv SIM=icarus
```

- **Default seed:** `0xC0FFEE`, fixed in `test_final.py`, `test_yours.py` and `test_claude.py`.
  Override it with `SEED=<n> make -s -C capstone/riscv SIM=icarus`.
- **Mutation pools** (same folder and environment):
  ```bash
  python -m craft_mutate.mutate --tb capstone/riscv --sim icarus \
      --pool capstone/riscv/mutants_released.yaml --dut-dir capstone/riscv
  python -m craft_mutate.mutate --tb capstone/riscv --sim icarus \
      --pool capstone/riscv/mutants_mine.yaml --dut-dir capstone/riscv
  ```
- **Lint** (from `capstone/riscv/`):
  ```bash
  verilator --lint-only -Wall --top-module rv32i_top lint_waivers.vlt \
      rv32i_core.sv rv32i_top.sv rv32i_imem.sv rv32i_dmem.sv 2>&1 | tee lint.log
  ```
- **Stimulus probe** (no simulator, from `capstone/riscv/`): `python probe.py`

## Files: kept, changed, or replaced from the guide

| File | Status | What |
|---|---|---|
| `test_smoke.py`, `program.hex`, `*.sv`, `SPEC.md`, `mutants_released.yaml` | kept | shipped, unchanged |
| `Makefile` | changed | `MODULE = test_smoke,test_final,test_yours,test_claude` |
| `test_final.py` | changed | the guide's tests; `curve.csv` also records the three new crosses and the overall figure |
| `env/__init__.py`, `env/stimulus.py` | kept | the guide's versions |
| `env/core_env.py` | changed | `check()` compares pc and all 64 data-memory words, not only registers |
| `env/coverage.py` | changed | added `rv.imm_kind_x_band`, `rv.mem_op_x_wrap`, `rv.beq_taken_x_regs` (one defended ignore bin) |
| `probe.py` | changed | added corner counters: immediate at a range end, address past word 63, lw reads a stored word |
| `test_yours.py` | new | test_jal_backward, test_x0_hardwired, test_reset_pc (ours, corrected by Claude); test_store_is_checked (Claude) |
| `test_claude.py` | new | test_memory_wrap, test_immediate_corners, test_outside_the_table_subcodes (written by Claude) |
| `mutants_mine.yaml` | new | 14 bugs, one per feature |
| `lint_waivers.vlt`, `lint.log` | new | 3 waivers with reasons; `funct7` left open as a finding; the lint output |
| `plot_curve.py`, `closure_curve.svg`, `curve.csv`, `coverage.yml` | new | convergence chart and coverage evidence (`python plot_curve.py` after `make`) |
| `run_baseline.log` | new | our first full run on eustis |
| `vplan.md`, `closure.md`, `FINDINGS.md`, `strategies.md`, `CONTRIBUTIONS.md`, `REPORT.pdf` | new | deliverables |
