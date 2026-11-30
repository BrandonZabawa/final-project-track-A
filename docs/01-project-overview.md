# 1. Project overview

## The course and the assignment

- **Course:** EEE 4701 / EEE 5703, Verification and Validation of Digital Systems (Fall 2026).
- **Assignment:** Final Project, *"Sign Off a Design You Did Not Write"*. Teams of 2–3, one
  Gradescope submission, **due Thursday, December 10, 11:59 PM**. Worth 25% of the course grade.
- **Our track: A, the RV32I core.** The course gave every Track A team the same small processor
  and a spec (`SPEC.md`). Our job is not to build the processor: it is to **test it thoroughly and
  then sign off** on whether it is correct, with evidence.

"Sign off" is industry language: before a chip design is manufactured, a verification engineer
signs a report saying *GO* (ship it), *GO with waivers* (ship it, with known issues accepted in
writing) or *NO-GO* (don't ship it), and backs that verdict with numbers.

## What gets graded

| Part | Points | Where it lives in our repo |
|------|-------:|----------------------------|
| Hidden bug pool, autograded on Gradescope | 10 | our tests (`test_*.py`) |
| Plan | 10 | `vplan.md` |
| Environment (self-checking, random, reproducible) | 10 | `env/`, `test_final.py`, `README.md` |
| Coverage closure | 15 | `env/coverage.py`, `closure.md` |
| Survivor analysis | 10 | `FINDINGS.md` |
| Strategy one | 15 | `strategies.md` |
| Strategy two | 15 | `strategies.md` |
| Sign-off report | 10 | `REPORT.pdf` |
| Team | 5 | `CONTRIBUTIONS.md` |

All of these files are in `code/capstone/riscv/`, which is also the folder we zip and upload.

**How the autograder works:** Gradescope takes our Python test files and runs them against the
*trusted* processor (it ignores our copy of the `.sv` files and our Makefile). First it runs them on
the clean processor, where **every test must pass**, or the submission fails. Then it runs them
again on 20 secretly broken versions (the **hidden pool**) and counts how many our tests catch.

**Graduate students (EEE 5703)** also write a separate individual paper (the "Graduate Study"),
uploaded to Webcourses, not Gradescope. It isn't part of this repo.

## Where we are now

| Item | Status |
|------|--------|
| Tests | **12 of 12 pass** on the clean core, 37.6 s on eustis (limit 180 s, target under 90 s) |
| Released bug pool | **8 / 8** found |
| Our own bug pool | **14 / 14** found |
| Hidden bug pool (Gradescope) | **17 / 20** (standard 8/8, hard 7/8, very hard 2/4), which meets full credit |
| Coverage | **84 / 84** bins |
| Lint | 4 warnings: 3 waived with reasons, 1 left open on purpose (it is the security finding) |
| Write-ups | all drafted; names, team name, date and shares still to fill in |
| Open work | `../TEAMMATE_TASK.md`: two confirmed test gaps that could raise 17/20 |

## The work branch

All current work is on the Git branch **`trackA-RISCV-v2`**. `main` holds an older, stable
version and will get everything in one merge at the end. See [08-running-it.md](08-running-it.md).
