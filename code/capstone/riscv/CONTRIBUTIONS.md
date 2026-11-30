# Contributions — <team name> · Track A (RV32I core)

> This file and the git history are cross-checked against each other, and
> against every member's confidential peer eval. Where the three disagree, the
> conversation happens *before* the Professionalism row is scored — so make
> them agree.

**Members:** <your name> · <teammate name>
**Repo:** https://github.com/BrandonZabawa/final-project-track-A (branch `trackA-RISCV-v2`)
**Track:** RV32I core
**Last updated:** <date>

Drafted by Claude (AI) from the repo history; **every member must read and correct it before signing.**
Per the final-project packet, the M1–M4 sections are dropped.

---

## Whole-project summary

| Member | Principal contributions | Overall share |
|--------|-------------------------|--------------:|
| <your name> | Repo and eustis setup; ran every suite, mutation pool and lint on eustis (`run_baseline.log`); `test_jal_backward`, `test_x0_hardwired`, `test_reset_pc` (first attempts, corrected by Claude); reviewed and edited every write-up; Gradescope uploads | <__%> |
| <teammate name> | <what they actually did: e.g. review of closure.md and the security section of REPORT, Gradescope upload check, final zip check> | <__%> |

**The three things this team did that we would each defend in an interview:**

1. Widening the scoreboard from registers to registers + pc + memory, and showing why it mattered on
   this design: a wrong branch target wraps onto the same instruction word (`beq_offset_bit11_lost`).
2. Answering the security question with a measurement, not an assumption: 0 of 122 unused opcodes,
   but 1000 of 1045 table-opcode words with unlisted funct3/funct7, change state.
3. Turning two flat coverage lines into directed tests, and reporting honestly that one of them
   raised the mutation score and the other did not.

## Non-code contributions

| Member | Contribution | Where it shows |
|--------|--------------|----------------|
| <your name> | eustis environment, SSH/HTTPS access, every measured run | `run_baseline.log`; commits "Add eustis baseline run log", "Add course templates" |
| <teammate name> | <review / uploads / checks> | <where> |

## AI assistance

Consistent with the course policy: where an assistant (Claude, Anthropic) was used, and who verified it.

| Where | Used for | Verified by | Where the verification shows |
|-------|----------|-------------|------------------------------|
| repo, `.github/workflows/track-a.yml`, `README.md` (repo root) | repo setup, CI, placing the course `lib/`, run instructions | <your name> | suite runs on eustis: `run_baseline.log` |
| `env/core_env.py`, `env/stimulus.py`, `env/coverage.py` (base), `test_final.py`, `probe.py` (base) | transcribed the guide's starter files from the PDF | <your name> | same numbers as the guide (1652 instructions, 8/8, 0 of 122) |
| `env/core_env.py` `check()` | extended to compare pc and all 64 memory words | <your name> | FINDINGS.md "What I changed" (11/14 → 12/14) |
| `test_yours.py` | stub scaffolding and TODO comments; corrected our attempts at `test_jal_backward`, `test_x0_hardwired`, `test_reset_pc`; wrote `test_store_is_checked` | <your name> | all pass; find `jal_backward_wrong`, `x0_writable`, `reset_pc_4` |
| `test_claude.py` (all of it) | wrote `test_memory_wrap`, `test_immediate_corners`, `test_outside_the_table_subcodes` (the teammate's share, under our agreed fallback) | <your name>, <teammate name> | tests pass on eustis; coverage 84/84 |
| `env/coverage.py` (new crosses), `probe.py` (counters) | wrote the imm-band, memory-wrap and beq-register coverpoints/crosses, one defended ignore bin, and the corner counters | <your name> | closure.md; `coverage.yml` |
| `mutants_mine.yaml` | wrote the 14 bugs and checked every `find` string | <your name> | FINDINGS.md score table |
| `lint_waivers.vlt` | waivers with reasons; left the `funct7` warning open as a finding | <your name> | `lint.log` |
| `plot_curve.py`, `closure_curve.svg` | the convergence chart | <your name> | closure.md section 2 |
| `STUB_GUIDE.md` | concepts, diagrams and pseudocode for the stubs | n/a (study aid) | repo root |
| `vplan.md`, `closure.md`, `FINDINGS.md`, `strategies.md`, `README.md`, `CONTRIBUTIONS.md`, `REPORT.pdf` | first drafts from our measured runs | <your name>, <teammate name> (edited) | git history of each file |

---

## Attestation

- [ ] Every claim above can be traced to the repo history.
- [ ] Every member has read this file and agrees it is accurate.
- [ ] Each member has separately submitted their **confidential individual peer
      eval** outside this repo, by the deadline.
