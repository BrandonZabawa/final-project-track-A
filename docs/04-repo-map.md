# 4. Repo map: every file, explained

```
final-project-track-A/
├── README.md               repo setup notes + the AI assistance log
├── STUB_GUIDE.md           study aid: concepts and pseudocode for the test stubs
├── TEAMMATE_TASK.md        the open task: two confirmed test gaps
├── docs/                   ← you are here
├── templates/              the course's starter files for the .md deliverables (reference only)
├── .github/workflows/      CI: GitHub runs the suite on every push
└── code/
    ├── lib/                the course's library: DO NOT EDIT
    │   ├── models/rv32i_model.py   reference model (ISS) + instruction helpers (ADDI, SW, ...)
    │   └── craft_mutate/           mutation harness
    └── capstone/riscv/     THE TRACK FOLDER: everything we submit, zipped from here
```

## The track folder: `code/capstone/riscv/`

**Touch?** says whether you should edit a file. "Yes" means it's ours to change; "No" means
it's from the course, and changing it either does nothing (Gradescope ignores it) or breaks the rules.

### The design (from the course)
| File | What it is | Touch? |
|---|---|---|
| `rv32i_core.sv` | the processor under test, the only file that gets mutated | **No** |
| `rv32i_top.sv`, `rv32i_imem.sv`, `rv32i_dmem.sv` | wrapper and the two memories | **No** |
| `SPEC.md` | the spec: the 12 instructions, register model, memory map, reset | **No** (read it!) |
| `program.hex` | the smoke test's program | **No** |
| `mutants_released.yaml` | the 8 practice bugs | **No** |

### Tests (Python; Gradescope runs every `test_*.py` at this level)
| File | What's in it | Written by |
|---|---|---|
| `test_smoke.py` | 1 test: the course's bring-up test | course |
| `test_final.py` | 4 tests from the course guide: first program, 30 random programs, backward loop, 122 unused opcodes | guide (transcribed by Claude) |
| `test_yours.py` | 4 tests: backward jal, x0, reset, stores | Brandon's attempts corrected by Claude; store test by Claude |
| `test_claude.py` | 3 tests: memory wrap, immediate corners, subcode security sweep | Claude (the teammate's share, under the team's fallback agreement) |

### Helpers (`env/`)
| File | What it does | Origin |
|---|---|---|
| `env/__init__.py` | empty; makes `env/` a Python package | guide |
| `env/core_env.py` | `CoreEnv`: loads programs, runs them, compares with the model | guide; `check()` widened to pc + memory by Claude |
| `env/stimulus.py` | random instruction generator (pyvsc) | guide |
| `env/coverage.py` | the coverage model | guide; 3 crosses added by Claude |

### Tools and evidence
| File | What it is |
|---|---|
| `Makefile` | builds and runs the simulation; `MODULE =` lists the test files |
| `probe.py` | runs the random programs on the model alone (no simulator) and counts corners |
| `plot_curve.py` | turns `curve.csv` into `closure_curve.svg` |
| `curve.csv`, `closure_curve.svg` | coverage after each random program, and its chart |
| `coverage.yml` | the final coverage report (must come from a **clean** run) |
| `mutants_mine.yaml` | our 14 bugs |
| `lint_waivers.vlt`, `lint.log` | Verilator lint waivers (with reasons), and the lint output |
| `run_baseline.log` | our first full run on eustis |

### Deliverables (the write-ups)
| File | What it argues |
|---|---|
| `vplan.md` | the plan: 16 features, coverage model, test matrix, risks, what we don't verify |
| `closure.md` | coverage: the number, the curve, why we stopped, the blind spots |
| `FINDINGS.md` | mutation scores, why each survivor survived, residual risk |
| `strategies.md` | our two verification strategies, measured |
| `REPORT.md` → `REPORT.pdf` | the 2-page sign-off report: verdict, dashboard, security answer |
| `CONTRIBUTIONS.md` | who did what, plus the AI assistance table |
| `README.md` | the one command to reproduce our run, the seed, files kept/changed |

## Branches

| Branch | What's on it |
|---|---|
| `trackA-RISCV-v2` | **current work: use this** |
| `main` | older stable version; gets one merge at the end |
| `trackA-RISCV-v1` | old, already merged into main; safe to delete |
| `claude/...` | Claude's working branch; ignore |
