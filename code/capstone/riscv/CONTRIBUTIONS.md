# Contributions — Brandon Zabawa & Leo · Track A (RV32I core)

> This file and the git history are cross-checked against each other, and
> against every member's confidential peer eval. Where the three disagree, the
> conversation happens *before* the Professionalism row is scored — so make
> them agree.

**Members:** Brandon Zabawa · Leo
**Repo:** https://github.com/BrandonZabawa/final-project-track-A (branch `trackA-RISCV-v2`)
**Track:** RV32I core
**Last updated:** November 30, 2026

Drafted by Claude (AI) from the repo history; **every member must read and correct it before signing.**
Per the final-project packet, the M1–M4 sections are dropped.

---

## Whole-project summary

| Member | Principal contributions | Overall share |
|--------|-------------------------|--------------:|
| Brandon Zabawa | Repo and eustis setup; ran every suite, mutation pool and lint on eustis (`run_baseline.log`); `test_jal_backward`, `test_x0_hardwired`, `test_reset_pc` (first attempts, corrected by Claude); reviewed and edited every write-up; Gradescope uploads (17/20 hidden) | **[agree with Leo before submitting]** |
| Leo | **Pending as of November 30, 2026:** the two confirmed test gaps in `TEAMMATE_TASK.md` (gap A: beq on partial-bit values; gap B: subcode sweep against the ISS) and a review of this file. Update this row with what he delivers, or note that he did not reply. | **[agree with Leo before submitting]** |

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
| Brandon Zabawa | eustis environment, SSH/HTTPS access, every measured run | `run_baseline.log`; commits "Add eustis baseline run log", "Add course templates" |
| Leo | **Pending:** review of this file and of `docs/` | his commits on branch `leo-tests`, if any |

## AI assistance

Consistent with the course policy: where an assistant (Claude, Anthropic) was used, and who verified it.

| Where | Used for | Verified by | Where the verification shows |
|-------|----------|-------------|------------------------------|
| repo, `.github/workflows/track-a.yml`, `README.md` (repo root) | repo setup, CI, placing the course `lib/`, run instructions | Brandon Zabawa | suite runs on eustis: `run_baseline.log` |
| `env/core_env.py`, `env/stimulus.py`, `env/coverage.py` (base), `test_final.py`, `probe.py` (base) | transcribed the guide's starter files from the PDF | Brandon Zabawa | same numbers as the guide (1652 instructions, 8/8, 0 of 122) |
| `env/core_env.py` `check()` | extended to compare pc and all 64 memory words | Brandon Zabawa | FINDINGS.md "What I changed" (11/14 → 12/14) |
| `test_yours.py` | stub scaffolding and TODO comments; corrected our attempts at `test_jal_backward`, `test_x0_hardwired`, `test_reset_pc`; wrote `test_store_is_checked` | Brandon Zabawa | all pass; find `jal_backward_wrong`, `x0_writable`, `reset_pc_4` |
| `test_claude.py` (all of it) | wrote `test_memory_wrap`, `test_immediate_corners`, `test_outside_the_table_subcodes` (the teammate's share, under our agreed fallback) | Brandon Zabawa | tests pass on eustis; coverage 84/84 |
| `env/coverage.py` (new crosses), `probe.py` (counters) | wrote the imm-band, memory-wrap and beq-register coverpoints/crosses, one defended ignore bin, and the corner counters | Brandon Zabawa | closure.md; `coverage.yml` |
| `mutants_mine.yaml` | wrote the 14 bugs and checked every `find` string | Brandon Zabawa | FINDINGS.md score table |
| `lint_waivers.vlt` | waivers with reasons; left the `funct7` warning open as a finding | Brandon Zabawa | `lint.log` |
| `plot_curve.py`, `closure_curve.svg` | the convergence chart | Brandon Zabawa | closure.md section 2 |
| `STUB_GUIDE.md` | concepts, diagrams and pseudocode for the stubs | n/a (study aid) | repo root |
| `docs/`, `TEAMMATE_TASK.md` | project documentation with diagrams; the teammate task, including the probe bugs that confirmed two test gaps | Brandon Zabawa | repo root |
| `vplan.md`, `closure.md`, `FINDINGS.md`, `strategies.md`, `README.md`, `CONTRIBUTIONS.md`, `REPORT.pdf` | first drafts from our measured runs | Brandon Zabawa (edited) | git history of each file |

---

## Attestation

- [ ] Every claim above can be traced to the repo history.
- [ ] Every member has read this file and agrees it is accurate.
- [ ] Each member has separately submitted their **confidential individual peer
      eval** outside this repo, by the deadline.
