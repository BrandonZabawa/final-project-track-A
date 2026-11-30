# Track A project documentation: start here

This folder explains the whole Track A final project (verifying a small RISC-V processor) in plain
language. It's written for someone who has **never opened this repo**: read it in order and you
will know what the project is, how the code fits together, how to run it, where things stand, and
how to add to it.

These docs were written with AI help (Claude) from the repo's actual code and measured runs.

## Read in this order

| # | File | What you get from it | Time |
|---|------|----------------------|------|
| 1 | [01-project-overview.md](01-project-overview.md) | What the assignment asks, what gets graded, where we are now | 5 min |
| 2 | [02-concepts.md](02-concepts.md) | The ideas you need: the processor, verification, coverage, mutation testing | 10 min |
| 3 | [03-architecture.md](03-architecture.md) | **Diagrams** of how every piece connects and how one instruction flows through the test | 10 min |
| 4 | [04-repo-map.md](04-repo-map.md) | Every folder and file: what it is, who wrote it, whether you should touch it | 5 min |
| 5 | [05-code-walkthrough.md](05-code-walkthrough.md) | The important code explained line by line | 15 min |
| 6 | [06-tests.md](06-tests.md) | All 12 tests: what each checks, which bug it catches | 10 min |
| 7 | [07-coverage-and-mutation.md](07-coverage-and-mutation.md) | The coverage model and the bug pools, with our numbers | 10 min |
| 8 | [08-running-it.md](08-running-it.md) | Commands for eustis, Git workflow, and fixes for common errors | 5 min |
| 9 | [09-results-and-findings.md](09-results-and-findings.md) | Every result, the security finding, what we did *not* verify | 5 min |
| 10 | [10-contributing.md](10-contributing.md) | How to add a test or a bug, step by step, and the rules | 10 min |
| 11 | [11-glossary.md](11-glossary.md) | Every term in one place | as needed |

**In a hurry?** Read 01, look at the diagrams in 03, then go straight to 08 and 10.
**Working on the open task?** See [`../TEAMMATE_TASK.md`](../TEAMMATE_TASK.md) after 03 and 10.

## The project in five sentences

1. The course gave us a tiny processor (`rv32i_core.sv`) that runs 12 RISC-V instructions, and asked us to **prove whether it works**.
2. We wrote Python tests (with a library called **cocotb**) that run programs on the simulated processor and, after every instruction, compare it with a **reference model** written in Python.
3. We measured **what our tests exercised** (functional coverage: 84 of 84 bins) and **how good they are at catching bugs** (mutation testing: 8/8 released, 14/14 of our own, 17/20 hidden).
4. We answered the track's security question: the spec says unsupported instructions do nothing, but **1000 of 1045** such encodings that reuse a supported opcode actually change the processor's state.
5. The write-ups (`vplan.md`, `closure.md`, `FINDINGS.md`, `strategies.md`, `REPORT.pdf`, `CONTRIBUTIONS.md`) argue that result with evidence.
